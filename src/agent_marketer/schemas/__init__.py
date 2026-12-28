"""Versioned contracts for capabilities, pipelines, runs, and artifacts."""
from __future__ import annotations

import json
from pathlib import Path

from pydantic import BaseModel

from agent_marketer.schemas.artifact import ArtifactRef
from agent_marketer.schemas.capability import CapabilityManifest, EffectTier
from agent_marketer.schemas.checkpoint import CheckpointRecord
from agent_marketer.schemas.pipeline import (
    PipelineDef,
    PipelineMode,
    PipelineStage,
    PipelineTier,
)
from agent_marketer.schemas.run import (
    BudgetMode,
    BudgetState,
    ProviderDecision,
    RunRecord,
    RunStatus,
)

__all__ = [
    "ArtifactRef",
    "BudgetMode",
    "BudgetState",
    "CapabilityManifest",
    "CheckpointRecord",
    "EffectTier",
    "PipelineDef",
    "PipelineMode",
    "PipelineStage",
    "PipelineTier",
    "ProviderDecision",
    "RunRecord",
    "RunStatus",
    "export_json_schemas",
]

_MODELS: dict[str, type[BaseModel]] = {
    "capability_manifest": CapabilityManifest,
    "pipeline_def": PipelineDef,
    "run_record": RunRecord,
    "checkpoint_record": CheckpointRecord,
    "artifact_ref": ArtifactRef,
}


def export_json_schemas(out_dir: str | Path) -> list[Path]:
    """Write one JSON Schema file per contract; returns written paths."""
    target = Path(out_dir)
    target.mkdir(parents=True, exist_ok=True)
    written: list[Path] = []
    for name, model in _MODELS.items():
        path = target / f"{name}.schema.json"
        path.write_text(
            json.dumps(model.model_json_schema(), indent=2, ensure_ascii=False) + "\n",
            encoding="utf-8",
        )
        written.append(path)
    return written
