"""Versioned, request-local execution evidence. No artifact paths or patient IDs."""
from hashlib import sha256
from io import BytesIO
from pathlib import Path
from typing import TypedDict
import json


class Artifact(TypedDict):
    name: str
    sha256: str


class Execution(TypedDict):
    version: str
    requested: str
    executed: str
    models: dict[str, Artifact]
    evidence: dict


def read_artifact(path, name) -> tuple[BytesIO, Artifact]:
    data = Path(path).read_bytes()
    return BytesIO(data), {"name": name, "sha256": sha256(data).hexdigest()}


def record(requested, executed, models, **evidence) -> Execution:
    result = Execution(version="caregrid-policy-v1", requested=requested, executed=executed,
                       models={k: v.artifact for k, v in models.items() if getattr(v, "artifact", None)},
                       evidence=evidence)
    # Reject NaN/Infinity before persistence and normalize integer dictionary keys.
    return json.loads(json.dumps(result, allow_nan=False))


def version_id(execution):
    identity = [execution[key] for key in ("version", "executed", "models")]
    return "cg1-" + sha256(json.dumps(identity, sort_keys=True).encode()).hexdigest()[:40]
