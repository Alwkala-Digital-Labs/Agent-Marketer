"""Checkpoint contract: what a run pauses on and resumes from."""
from __future__ import annotations

from datetime import datetime

from pydantic import BaseModel, Field

from agent_marketer.schemas.artifact import ArtifactRef
from agent_marketer.schemas.run import BudgetState, ProviderDecision


class CheckpointRecord(BaseModel):
    run_id: str
    stage_id: str
    summary_redacted: str = Field(
        default="",
        description="Human-readable stage summary, secrets already redacted.",
    )
    artifact_refs: list[ArtifactRef] = Field(default_factory=list)
    approval_required: bool = False
    approved_by: str = ""
    approved_at: datetime | None = None
    decision_trail: list[ProviderDecision] = Field(default_factory=list)
    budget_snapshot: BudgetState = Field(default_factory=BudgetState)

    @property
    def approval_satisfied(self) -> bool:
        """A gated checkpoint completes only with recorded approval."""
        if not self.approval_required:
            return True
        return bool(self.approved_by) and self.approved_at is not None
