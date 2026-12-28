#!/usr/bin/env python3
"""Shared tool discovery and YAML/JSON loading helpers for alwkala-video-studio."""
from __future__ import annotations

import importlib
import json
import os
import shutil
import sys
from pathlib import Path

SKILL_ROOT = Path(__file__).resolve().parent.parent


def _bounded_find(root: Path, filename: str, max_depth: int = 3) -> str | None:
    if not root.exists() or not root.is_dir():
        return None
    root_depth = len(root.parts)
    for dirpath, dirnames, filenames in os.walk(root):
        if filename in filenames:
            return str(Path(dirpath) / filename)
        if len(Path(dirpath).parts) - root_depth >= max_depth:
            dirnames[:] = []
    return None


def resolve_tool(tool: str) -> str | None:
    """Resolve an external binary via PATH, skill/bin/, WinGet/Homebrew, or imageio_ffmpeg."""
    if found := shutil.which(tool):
        return found
    exe = f"{tool}.exe" if sys.platform == "win32" else tool
    local_bin = SKILL_ROOT / "bin" / exe
    if local_bin.exists():
        return str(local_bin)
    candidates = [Path.home() / ".hyperframes", Path("/opt/homebrew/bin")]
    if sys.platform == "win32":
        local_app = Path(os.environ.get("LOCALAPPDATA", Path.home() / "AppData" / "Local"))
        candidates = [
            local_app / "Microsoft" / "WinGet" / "Links",
            local_app / "Microsoft" / "WinGet" / "Packages",
            Path("C:/ffmpeg/bin"),
        ] + candidates
    for base in candidates:
        if found := _bounded_find(base, exe, max_depth=3):
            return found
    if tool == "ffmpeg":
        try:
            return importlib.import_module("imageio_ffmpeg").get_ffmpeg_exe()
        except Exception:
            return None
    return None


def load_structured(path: Path) -> dict:
    """Load YAML (.yaml/.yml) or JSON with dual-engine fallback."""
    text = path.read_text(encoding="utf-8")
    if path.suffix.lower() in (".yaml", ".yml"):
        yaml = importlib.import_module("yaml")
        return yaml.safe_load(text) or {}
    return json.loads(text)
