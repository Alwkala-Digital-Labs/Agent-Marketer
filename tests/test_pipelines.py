"""Contract tests for schemas and declarative pipelines.

The binding rule: every handler named in pipeline_defs/*.yaml must
resolve to a real callable on MarketingRuntime. A manifest that names
a non-existent handler fails here, in CI, before it can mislead a user.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import pytest
import yaml

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT / "src") not in sys.path:
    sys.path.insert(0, str(ROOT / "src"))

from agent_marketer import MarketingRuntime  # noqa: E402
from agent_marketer.schemas import (  # noqa: E402
    ArtifactRef,
    CheckpointRecord,
    PipelineDef,
    PipelineTier,
    export_json_schemas,
)

PIPELINE_DIR = ROOT / "pipeline_defs"


def _load_pipelines() -> list[PipelineDef]:
    files = sorted(PIPELINE_DIR.glob("*.yaml"))
    assert files, "pipeline_defs/ must contain at least one pipeline"
    return [PipelineDef.model_validate(yaml.safe_load(f.read_text(encoding="utf-8"))) for f in files]


def _resolve_handler(runtime: MarketingRuntime, handler: str):
    target = runtime
    for part in handler.split("."):
        target = getattr(target, part, None)
        assert target is not None, f"handler {handler!r} does not resolve on MarketingRuntime"
    return target


def test_pipeline_defs_are_valid_and_unique() -> None:
    pipelines = _load_pipelines()
    ids = [p.id for p in pipelines]
    assert len(ids) == len(set(ids)), f"duplicate pipeline ids: {ids}"
    for pipeline in pipelines:
        skill_md = ROOT / ".agents" / "skills" / pipeline.skill / "SKILL.md"
        assert skill_md.is_file(), f"{pipeline.id}: skill {pipeline.skill!r} has no SKILL.md"


def test_every_handler_binds_to_a_real_runtime_callable(tmp_path: Path) -> None:
    runtime = MarketingRuntime.from_path(tmp_path)
    for pipeline in _load_pipelines():
        for stage in pipeline.stages:
            assert callable(_resolve_handler(runtime, stage.handler)), (
                f"{pipeline.id}/{stage.id}: handler {stage.handler!r} is not callable"
            )


def test_local_free_pipelines_need_no_approval_gate() -> None:
    for pipeline in _load_pipelines():
        if pipeline.tier is PipelineTier.LOCAL_FREE:
            assert not any(s.approval_required for s in pipeline.stages), pipeline.id


def test_export_json_schemas(tmp_path: Path) -> None:
    written = export_json_schemas(tmp_path)
    assert written
    for path in written:
        schema = json.loads(path.read_text(encoding="utf-8"))
        assert schema.get("type") == "object", path.name


def test_artifact_ref_refuses_traversal(tmp_path: Path) -> None:
    with pytest.raises(ValueError):
        ArtifactRef(rel_path="../outside.txt")
    with pytest.raises(ValueError):
        ArtifactRef(rel_path="/etc/passwd")
    ok = ArtifactRef(rel_path="reports/dossier.html")
    assert ok.resolve(tmp_path).is_relative_to(tmp_path.resolve())


def test_gated_checkpoint_needs_recorded_approval() -> None:
    checkpoint = CheckpointRecord(run_id="r1", stage_id="launch", approval_required=True)
    assert not checkpoint.approval_satisfied
    from datetime import datetime, timezone

    checkpoint.approved_by = "operator"
    checkpoint.approved_at = datetime.now(timezone.utc)
    assert checkpoint.approval_satisfied
