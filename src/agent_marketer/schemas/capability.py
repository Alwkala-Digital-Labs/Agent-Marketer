"""Capability manifest contract.

Every callable runtime operation is described by a versioned manifest
so hosts, pipelines, and the dashboard can reason about effects,
permissions, and provider needs before anything executes.
"""
from __future__ import annotations

from enum import Enum

from pydantic import BaseModel, Field


class EffectTier(str, Enum):
    READ = "read"
    LOCAL_WRITE = "local_write"
    EXTERNAL_WRITE = "external_write"


class CapabilityManifest(BaseModel):
    """Versioned description of one callable runtime operation."""

    name: str = Field(description="Dotted handler path, e.g. 'seo.audit_url'.")
    version: str = "1.0.0"
    description: str = ""
    effects: EffectTier = EffectTier.READ
    permissions: list[str] = Field(default_factory=list)
    provider_needs: list[str] = Field(
        default_factory=list,
        description="External providers or keys required; empty means local.",
    )
    limits: dict[str, float] = Field(default_factory=dict)
    host_compatibility: list[str] = Field(default_factory=list)
    requires_approval: bool = False
