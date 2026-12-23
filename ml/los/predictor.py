
import json
import re
import logging
import warnings
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path
from threading import Lock
from typing import Any, Dict, Iterable, List, Optional

import joblib
import numpy as np
import sklearn
from sklearn.exceptions import InconsistentVersionWarning
from sklearn.utils.validation import check_is_fitted

from ml.los import DEFAULT_LOS_DAYS, LOSModelError
from ml.los.features import FEATURES, LOS_MAX_DAYS, LOS_MIN_DAYS, to_frame

DEFAULT_MODEL = Path(__file__).parent / "models" / "los_rf_v1.joblib"
logger = logging.getLogger(__name__)
_load_lock = Lock()


class LOSPredictor:
    def __init__(self, pipeline, metadata: Optional[Dict] = None):
        self._pipeline = pipeline
        self.metadata = metadata or {}

    @classmethod
    def load(cls, path: Optional[Path] = None) -> "LOSPredictor":
        path = Path(path) if path else DEFAULT_MODEL
        if not path.is_file():
            raise FileNotFoundError(
                f"LOS model not found at {path}. Restore the bundled artifact or "
                "train a local model with python -m ml.los.train"
            )
        try:
            meta_path = path.with_suffix(".metadata.json")
            metadata = json.loads(meta_path.read_text(encoding="utf-8")) if meta_path.exists() else {}
            if not isinstance(metadata, dict) or metadata.get("features", FEATURES) != FEATURES:
                raise ValueError("metadata does not match the LOS feature schema")
            if not isinstance(metadata.get("model_name", "los_rf"), str):
                raise ValueError("metadata model_name must be a string")
            if metadata.get("sklearn_version", sklearn.__version__) != sklearn.__version__:
                raise ValueError(
                    f"metadata requires scikit-learn {metadata['sklearn_version']}; "
                    f"installed version is {sklearn.__version__}"
                )
            # Load only trusted artifacts. Joblib uses pickle.
            with warnings.catch_warnings():
                warnings.simplefilter("error", InconsistentVersionWarning)
                from rl.serving.execution import read_artifact
                content, identity = read_artifact(path, "los_rf")
                pipeline = joblib.load(content)
            check_is_fitted(pipeline)
            if list(pipeline.feature_names_in_) != FEATURES:
                raise ValueError("trained model does not match the LOS feature schema")
            params = pipeline.get_params()
            if any(params.get(f"rf__{name}") != value
                   for name, value in metadata.get("hyperparameters", {}).items()):
                raise ValueError("trained model does not match the metadata hyperparameters")
            predictor = cls(pipeline, metadata)
            predictor.artifact = identity
            predictor.predict({
                "age_group": "36-50",
                "specialty": "General",
                "acuity": 3,
                "isolation_required": False,
                "ventilator_required": False,
            })
        except Exception as exc:
            raise LOSModelError(f"Unable to load LOS model at {path}: {exc}") from exc
        return predictor

    @property
    def model_name(self) -> str:
        return self.metadata.get("model_name", "los_rf")

    def predict_many(self, patients: Iterable[Any]) -> List[float]:
        patients = list(patients)
        if not patients:
            return []
        raw = self._pipeline.predict(to_frame(patients))
        if not np.isfinite(raw).all():
            raise ValueError("trained model returned a non-finite LOS estimate")
        return [round(float(v), 2) for v in np.clip(raw, LOS_MIN_DAYS, LOS_MAX_DAYS)]

    def predict(self, patient: Any) -> float:
        return self.predict_many([patient])[0]


@dataclass(frozen=True)
class LOSModelStatus:
    status: str
    model_name: str | None = None
    reason: str | None = None


@lru_cache(maxsize=1)
def _load_serving_model(path: Path) -> tuple[LOSPredictor | None, LOSModelStatus]:
    try:
        predictor = LOSPredictor.load(path)
    except FileNotFoundError:
        reason = "artifact_missing"
        logger.warning("LOS fallback active: %s", reason)
    except LOSModelError as exc:
        reason = "artifact_invalid_or_incompatible"
        version = re.search(r"metadata requires scikit-learn [0-9.]{1,20}", str(exc.__cause__))
        logger.warning("LOS fallback active: %s", version.group() if version else reason)
    else:
        return predictor, LOSModelStatus("trained", model_name=predictor.model_name)
    return None, LOSModelStatus("fallback", reason=reason)


def get_los_model_status() -> LOSModelStatus:
    with _load_lock:
        return _load_serving_model(DEFAULT_MODEL)[1]


def get_los_predictor() -> LOSPredictor:
    with _load_lock:
        predictor, status = _load_serving_model(DEFAULT_MODEL)
    if predictor is None:
        raise LOSModelError(f"Trained LOS model unavailable ({status.reason})")
    return predictor


class FallbackLOSPredictor:
    """Fixed LOS feature for simulations that can continue in degraded mode."""

    def predict(self, patient: Any) -> float:
        return DEFAULT_LOS_DAYS

    def predict_many(self, patients: Iterable[Any]) -> List[float]:
        return [DEFAULT_LOS_DAYS for _ in patients]
