"""Artifact reference contract with workspace containment."""
from __future__ import annotations

from pathlib import Path, PurePosixPath, PureWindowsPath

from pydantic import BaseModel, Field, field_validator


class ArtifactRef(BaseModel):
    """A produced file, referenced by a workspace-relative path only."""

    rel_path: str
    media_type: str = "application/octet-stream"
    sha256: str = ""
    producer_stage: str = ""

    @field_validator("rel_path")
    @classmethod
    def _relative_and_contained(cls, value: str) -> str:
        path = Path(value)
        posix = PurePosixPath(value)
        win = PureWindowsPath(value)
        if (
            value.startswith(("/", "\\"))
            or path.is_absolute()
            or posix.is_absolute()
            or win.is_absolute()
            or ".." in path.parts
            or ".." in posix.parts
            or ".." in win.parts
        ):
            raise ValueError(f"artifact path must stay inside the workspace: {value!r}")
        return value

    def resolve(self, workspace_dir: Path) -> Path:
        """Resolve inside workspace_dir, refusing traversal escapes."""
        root = workspace_dir.resolve()
        target = (root / self.rel_path).resolve()
        if root != target and root not in target.parents:
            raise ValueError(f"artifact path escapes the workspace: {self.rel_path!r}")
        return target


class ArtifactIndex(BaseModel):
    artifacts: list[ArtifactRef] = Field(default_factory=list)
