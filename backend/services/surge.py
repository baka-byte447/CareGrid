from dataclasses import asdict
from math import isfinite
from pathlib import Path

from ml.los import DEFAULT_LOS_DAYS
from ml.los.predictor import FallbackLOSPredictor, get_los_predictor
from rl.environment.hospital_env import CareGridHospitalEnv
from rl.marl.multi_agent_env import CareGridMAEnv
from rl.marl.resource_agent import ResourceManagerAgent
from rl.marl.surge_agent import SurgeAgent
from rl.serving.execution import record


class AgentUnavailable(RuntimeError):
    """A required upper agent has no supported fallback."""


class EpisodeLOS:
    """One validated batch. Failed batches use the documented assumption throughout."""
    def __init__(self, predictor, strict):
        self.predictor = predictor
        self.strict = strict
        self.status = "unavailable"

    def predict_many(self, patients):
        try:
            model = self.predictor if self.predictor is not None else get_los_predictor()
            if isinstance(model, FallbackLOSPredictor):
                raise ValueError
            values = (model.predict_many(patients) if hasattr(model, "predict_many")
                      else [model.predict(p) for p in patients])
            values = [float(v) for v in values]
            if len(values) != len(patients) or any(not isfinite(v) or v <= 0 for v in values):
                raise ValueError
            self.predictor = model
            self.status = "trained" if getattr(model, "artifact", None) else "injected"
            return values
        except Exception:
            if self.strict:
                raise RuntimeError("LOS unavailable for strict comparison") from None
            self.predictor = None
            self.status = "fallback"
            return [DEFAULT_LOS_DAYS] * len(patients)


def required_agent(name, operation, *args, **kwargs):
    try:
        return operation(*args, **kwargs)
    except Exception:
        raise AgentUnavailable(f"{name} policy unavailable") from None


def run_adaptive(state, patients, hours, collector, *, models=None, seed=0, predictor=None,
                 diagnostics=None, trace=None, strict=False, isolation_overflow=False):
    if models is None:
        models = Path(__file__).resolve().parents[2] / "models" / "serving"
    surge = required_agent("Surge", SurgeAgent.load, models / "surge_agent.npz")
    resource = required_agent("Resource", ResourceManagerAgent.load, models / "resource_agent.npz")
    predictor = EpisodeLOS(predictor, strict)
    base = CareGridHospitalEnv(max_episode_days=hours / 24, observation_version=2, los_predictor=predictor,
                               isolation_overflow=isolation_overflow)
    env = CareGridMAEnv(base_env=base, safe=True, strict=strict, trace=trace)
    obs, _ = env.reset(seed=seed, options={"initial_state": state, "patients": patients, "on_tick": collector.on_tick})
    interrupts = 0
    while not env.env._done:
        mode = required_agent("Surge", surge.predict, obs)
        env.current_mode = mode
        action = required_agent("Resource", resource.predict, env.get_resource_obs(),
                                valid_mask=env.valid_resource_actions())
        obs, _, terminated, truncated, info = env.step((mode, action))
        interrupts += int(info["macro_interrupt"])
        if terminated or truncated:
            break
    if diagnostics is not None:
        failures = env.counts["bed_fallback"]
        successes = env.counts["reviewed"] - failures
        if failures:
            bed = "mixed" if successes else "lowest_feasible"
        elif successes:
            bed = "trained" if getattr(env.bed_policy, "artifact", None) else "injected"
        else:
            bed = "unused"
        used = {"surge": surge, "resource": resource, "los": predictor.predictor}
        if successes:
            used["bed"] = env.bed_policy
        status = {k: "trained" if getattr(v, "artifact", None) else "injected" for k, v in used.items()}
        status.update(bed=bed, los=predictor.status)
        diagnostics.update(record(
            "adaptive", "adaptive_" + bed, used, status=status, seed=seed, hours=hours,
            assumed_days=DEFAULT_LOS_DAYS if predictor.status == "fallback" and successes else None,
            observation_version=2, clock="simulation", macro_interval=env.macro_interval,
            reserve_ratio=env.icu_reserve_ratio, isolation_overflow=base.isolation_overflow,
            deterioration=True, safety=asdict(env.reviewer.config), counts=dict(env.counts),
            decision_sha256=env.sequence.hexdigest(),
            interventions=dict(base.engine.resource_interventions),
        ))
    return env.env.engine, interrupts
