"""Declarative pipeline contract (pipeline_defs/*.yaml)."""
from __future__ import annotations

from enum import Enum

from pydantic import BaseModel, Field, field_validator


class PipelineTier(str, Enum):
    LOCAL_FREE = "local_free"
    OPTIONAL_API = "optional_api"
    EXTERNAL_PROVIDER = "external_provider"


class PipelineMode(str, Enum):
    READ_ONLY = "read_only"
    LOCAL_WRITE = "local_write"
    APPROVAL_GATED = "approval_gated"


class PipelineStage(BaseModel):
    id: str
    handler: str = Field(
        description="Dotted path resolved on MarketingRuntime, e.g. 'seo.audit_url'."
    )
    inputs: list[str] = Field(default_factory=list)
    outputs: list[str] = Field(default_factory=list)
    checkpoint: bool = True
    approval_required: bool = False


class PipelineDef(BaseModel):
    id: str
    version: str = "1.0.0"
    title_en: str
    title_ar: str
    tier: PipelineTier
    mode: PipelineMode = PipelineMode.READ_ONLY
    skill: str = Field(description="Skill slug under .agents/skills/.")
    stages: list[PipelineStage]

    @field_validator("stages")
    @classmethod
    def _stages_non_empty_and_unique(cls, stages: list[PipelineStage]) -> list[PipelineStage]:
        if not stages:
            raise ValueError("pipeline must declare at least one stage")
        ids = [s.id for s in stages]
        if len(ids) != len(set(ids)):
            raise ValueError(f"duplicate stage ids: {ids}")
        return stages
