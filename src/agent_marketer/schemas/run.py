"""Run, budget, and provider-decision contracts.

Budget and decision fields exist from day one so durable runs never
need a schema migration to gain cost control or a decision trail.
"""
from __future__ import annotations

from datetime import datetime, timezone
from enum import Enum

from pydantic import BaseModel, Field


class RunStatus(str, Enum):
    PENDING = "pending"
    RUNNING = "running"
    AWAITING_APPROVAL = "awaiting_approval"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"


class BudgetMode(str, Enum):
    OBSERVE = "observe"
    WARN = "warn"
    CAP = "cap"


class BudgetState(BaseModel):
    currency: str = "USD"
    estimated_cost: float = 0.0
    reserved_cost: float = 0.0
    actual_cost: float = 0.0
    cap_limit: float | None = None
    mode: BudgetMode = BudgetMode.OBSERVE


class ProviderDecision(BaseModel):
    selected_provider: str
    selected_model: str = ""
    score: float | None = None
    alternatives_considered: list[str] = Field(default_factory=list)
    reason: str = ""
    decided_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))


class RunRecord(BaseModel):
    run_id: str
    pipeline_id: str
    status: RunStatus = RunStatus.PENDING
    mode: str = "execute"
    current_stage: str = ""
    budget: BudgetState = Field(default_factory=BudgetState)
    decisions: list[ProviderDecision] = Field(default_factory=list)
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    updated_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
