"""
AllocationService – production-ready serving layer combining DQN inference
and the clinical SafetyLayer.

Framework-free: relies solely on NumPy and standard library.
"""
from __future__ import annotations

import logging
from copy import copy, deepcopy
from dataclasses import asdict, dataclass, field
from datetime import datetime
from math import isfinite
from pathlib import Path
from typing import Any, Dict, List, Optional

import numpy as np

from ml.los import DEFAULT_LOS_DAYS, LOSModelError
from rl.environment.observation import build_observation
from rl.serving.numpy_policy import NumpyQPolicy
from rl.serving.execution import Execution, record
from safety.layer import SafetyConfig, SafetyLayer
from safety.rules import check_hard_constraints
from simulator.hospital.allocation_rules import (
    allocation_for_bed_type,
    decide_bed,
)
from simulator.hospital.state import HospitalState
from simulator.patients.patient import Patient

BED_ACTIONS = ("ICU", "STEP_DOWN", "WARD")
WAIT_ACTION = 3
logger = logging.getLogger(__name__)

DEFAULT_MODEL_PATH = (
    Path(__file__).resolve().parents[2] / "models" / "serving" / "dqn_x6_obs_v2.npz"
)


@dataclass
class SafetyBlock:
    overridden: bool
    rule_triggered: Optional[str] = None
    original_action: int = WAIT_ACTION
    reason: Optional[str] = None

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)


@dataclass
class ServingResult:
    patient_id: str
    proposed_action: int
    final_action: int
    proposed_bed_type: Optional[str]
    final_bed_type: Optional[str]
    recommended_bed_id: Optional[str]
    algorithm: str
    safety: SafetyBlock
    q_values: Optional[List[float]] = None
    los_estimate_days: float | None = None
    status: str = "RECOMMENDED"
    reasons: List[str] = field(default_factory=list)
    los_model_status: str | None = None
    execution: Execution | None = field(default=None, repr=False)

    def to_dict(self) -> Dict[str, Any]:
        public = asdict(self)
        public.pop("execution")
        return public


class AllocationService:
    """Combines NumpyQPolicy with SafetyLayer for live or testbed recommendations."""

    def __init__(
        self,
        model_path: Optional[str | Path] = None,
        safety_config: Optional[SafetyConfig] = None,
        los_predictor: Optional[Any] = None,
    ) -> None:
        self.model_path = Path(model_path) if model_path else DEFAULT_MODEL_PATH
        self.policy: Optional[NumpyQPolicy] = None
        self.fallback_reason: Optional[str] = None

        if self.model_path.exists():
            try:
                self.policy = NumpyQPolicy(self.model_path)
                if (self.policy.n_inputs, self.policy.n_actions) != (17, 4):
                    raise ValueError("Incompatible bed policy")
            except Exception:
                self.policy = None
                self.fallback_reason = "Bed policy incompatible. Rule-based fallback used."
        else:
            self.fallback_reason = "Bed policy unavailable. Rule-based fallback used."

        self.safety_layer = SafetyLayer(safety_config or SafetyConfig())
        self.los_predictor = los_predictor

    def for_request(self) -> AllocationService:
        """Share loaded weights while keeping review counters and audit records local."""
        service = copy(self)
        service.safety_layer = SafetyLayer(deepcopy(self.safety_layer.config))
        return service

    def _get_los_estimate(self, patient: Patient):
        from ml.los.predictor import FallbackLOSPredictor, get_los_predictor

        try:
            predictor = self.los_predictor if self.los_predictor is not None else get_los_predictor()
            if isinstance(predictor, FallbackLOSPredictor):
                return None, None
            estimate = float(predictor.predict(patient))
            if isfinite(estimate) and round(estimate, 2) > 0:
                return round(estimate, 2), predictor
        except LOSModelError:
            pass
        except Exception:
            logger.warning("Allocation LOS prediction unavailable")
        return None, None

    def recommend(
        self,
        patient: Patient,
        state: HospitalState,
        now: Optional[datetime] = None,
        patients_by_id: Optional[Dict[str, Patient]] = None,
    ) -> ServingResult:
        los_days, predictor = self._get_los_estimate(patient)
        effective_now = now or state.current_time

        los_status = ("trained" if getattr(predictor, "artifact", None) else
                      "injected" if predictor is not None else None)
        inputs = dict(acuity=patient.acuity, isolation=patient.isolation_required,
                      ventilator=patient.ventilator_required,
                      wait_hours=max(0, (state.current_time - patient.arrival_time).total_seconds() / 3600)
                      if state.current_time and patient.arrival_time else 0)
        valid_mask = np.array([allocation_for_bed_type(patient, state, tier)[0] is not None
                               for tier in BED_ACTIONS] + [True])
        inputs["mask"] = valid_mask.tolist()
        inputs["violations"] = [check_hard_constraints(patient, state, i) for i in range(4)]

        def rules(reason):
            decision = decide_bed(patient, state)
            bed_id = decision.bed_id if decision else None
            bed_type = state.beds[bed_id].bed_type if bed_id and bed_id in state.beds else None
            action = BED_ACTIONS.index(bed_type) if bed_type in BED_ACTIONS else WAIT_ACTION
            status = "RECOMMENDED" if bed_id else "NO_SUITABLE_BED"
            reasons = [reason]
            return ServingResult(
                patient_id=patient.patient_id,
                proposed_action=action,
                final_action=action,
                proposed_bed_type=bed_type or "WAIT",
                final_bed_type=bed_type or "WAIT",
                recommended_bed_id=bed_id,
                algorithm="rule_based_fallback",
                safety=SafetyBlock(
                    overridden=False,
                    original_action=action,
                    reason="Model fallback active",
                ),
                q_values=None,
                los_estimate_days=los_days,
                los_model_status=los_status or "unavailable",
                execution=record("dqn_safe", "rule_based_fallback", {"los": predictor},
                                 inputs=inputs, los=los_status or "unavailable", reason=reason,
                                 proposed=action, final=action, reviewed=False),
                status=status,
                reasons=reasons,
            )

        if self.policy is None:
            return rules(self.fallback_reason or "Bed policy unavailable. Rule-based fallback used.")

        # 2. Build observation vector
        obs = build_observation(
            patient=patient,
            state=state,
            los_estimate=los_days if los_days is not None else DEFAULT_LOS_DAYS,
            now=effective_now,
            version=2,
            patients_by_id=patients_by_id,
        )

        # 3. Model forward pass & masked action selection
        try:
            q_vals = np.asarray(self.policy.q_values(obs))
            if q_vals.shape != (4,) or not np.isfinite(q_vals).all():
                raise ValueError("Invalid scores")
            proposed_action = int(self.policy.best_action(obs, valid_mask=valid_mask))
            if not 0 <= proposed_action <= WAIT_ACTION:
                raise ValueError("Invalid action")
        except Exception:
            return rules("Bed scoring failed. Rule-based fallback used.")
        proposed_bed_type = (
            BED_ACTIONS[proposed_action] if proposed_action < len(BED_ACTIONS) else "WAIT"
        )

        # 4. SafetyLayer review
        safety_decision = self.safety_layer.review(patient, state, proposed_action)
        final_action = safety_decision.final_action
        final_bed_type = (
            BED_ACTIONS[final_action] if final_action < len(BED_ACTIONS) else "WAIT"
        )

        # 5. Resolve actual bed assignment
        recommended_bed_id: Optional[str] = None
        reasons: List[str] = list(safety_decision.reason_codes)

        if final_action == WAIT_ACTION:
            has_feasible_bed = any(valid_mask[:3])
            status = "WAIT" if has_feasible_bed else "NO_SUITABLE_BED"
            if not has_feasible_bed:
                reasons.append("No clinically compatible and free bed available")
            else:
                reasons.append("Policy or safety layer selected WAIT")
        else:
            alloc, err = allocation_for_bed_type(patient, state, final_bed_type)
            if alloc is not None:
                recommended_bed_id = alloc.bed_id
                status = "RECOMMENDED"
            else:
                status = "NO_SUITABLE_BED"
                if err:
                    reasons.append(err)

        safety_block = SafetyBlock(
            overridden=safety_decision.was_overridden,
            rule_triggered=safety_decision.guardrail_triggered,
            original_action=safety_decision.proposed_action,
            reason="; ".join(safety_decision.reason_codes) if safety_decision.reason_codes else None,
        )

        return ServingResult(
            patient_id=patient.patient_id,
            proposed_action=proposed_action,
            final_action=final_action,
            proposed_bed_type=proposed_bed_type,
            final_bed_type=final_bed_type,
            recommended_bed_id=recommended_bed_id,
            algorithm="dqn_safe",
            safety=safety_block,
            q_values=[round(float(v), 4) for v in q_vals],
            los_estimate_days=los_days,
            los_model_status=los_status or "fallback",
            execution=record("dqn_safe", "dqn_safe", {"bed": self.policy, "los": predictor},
                             inputs=inputs, observation_version=2, features=obs.tolist(),
                             bed="trained" if getattr(self.policy, "artifact", None) else "injected",
                             los=los_status or "fallback", assumed_days=None if los_status else DEFAULT_LOS_DAYS,
                             safety=asdict(self.safety_layer.config), reviewed=True,
                             proposed=proposed_action, final=final_action, disposition=safety_decision.status,
                             reasons=reasons, guardrail=safety_decision.guardrail_triggered),
            status=status,
            reasons=reasons,
        )
