#!/usr/bin/env python3
"""Pre-flight environment checker & zero-friction installer for alwkala-video-studio."""
from __future__ import annotations

import argparse
import importlib
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from env_utils import SKILL_ROOT, resolve_tool

WORKSPACE_ROOT = SKILL_ROOT.parents[2]


def has_module(name: str) -> bool:
    try:
        importlib.import_module(name)
        return True
    except Exception:
        return False


def check_hyperframes(node_path: str | None) -> dict:
    if not node_path:
        return {"available": False, "mode": None, "reason": "Node.js >= 22 not found"}
    npx_cmd = shutil.which("npx")
    if not npx_cmd:
        return {"available": False, "mode": None, "reason": "npx not found"}
    try:
        r = subprocess.run([npx_cmd, "--no-install", "hyperframes", "--version"],
                           capture_output=True, text=True, timeout=4)
        if r.returncode == 0:
            return {"available": True, "mode": "cached", "version": r.stdout.strip()}
    except Exception:
        pass
    return {"available": True, "mode": "on-demand (npx --yes hyperframes)", "version": None}


def check_remotion(node_path: str | None) -> dict:
    if not node_path:
        return {"available": False, "mode": None, "reason": "Node.js >= 22 not found"}
    runtime = WORKSPACE_ROOT / "toolchains" / "remotion" / "node_modules"
    cli = runtime / "@remotion" / "cli" / "remotion-cli.js"
    if not cli.is_file():
        return {"available": False, "mode": None, "reason": "Shared runtime missing at toolchains/remotion/node_modules"}
    try:
        result = subprocess.run([node_path, str(cli), "versions"], cwd=runtime.parent,
                                capture_output=True, text=True, timeout=20)
        match = re.search(r"On version: ([^\r\n]+)", result.stdout)
        checked = "All packages have the correct version." in result.stdout
        if result.returncode == 0 and match and checked:
            return {"available": True, "mode": "shared-workspace-runtime", "version": match.group(1),
                    "path": str(runtime)}
        reason = (result.stderr or result.stdout).strip()[-1000:] or f"version check exited {result.returncode}"
        return {"available": False, "mode": "shared-workspace-runtime", "reason": reason,
                "path": str(runtime)}
    except Exception as exc:
        return {"available": False, "mode": "shared-workspace-runtime", "reason": str(exc),
                "path": str(runtime)}


def install_packages(full: bool = False) -> list[str]:
    pkgs = ["imageio-ffmpeg"]
    if full:
        pkgs += ["faster-whisper", "mediapipe", "edge-tts"]
    subprocess.check_call([sys.executable, "-m", "pip", "install", *pkgs])
    return pkgs


def main() -> int:
    ap = argparse.ArgumentParser(description="Check or install local production tools.")
    ap.add_argument("--with-remotion", action="store_true", help="Check the shared Remotion runtime and package versions")
    ap.add_argument("--with-hyperframes", action="store_true", help="Check HyperFrames availability via npx")
    ap.add_argument("--install", action="store_true", help="Install imageio-ffmpeg for zero-admin ffmpeg")
    ap.add_argument("--full", action="store_true", help="With --install, also install faster-whisper, mediapipe, edge-tts")
    args = ap.parse_args()

    installed_now = install_packages(full=args.full) if args.install else []
    node_path = shutil.which("node")
    ffmpeg_path = resolve_tool("ffmpeg")
    ffprobe_path = resolve_tool("ffprobe")

    report = {
        "python": sys.version.split()[0],
        "node": node_path,
        "ffmpeg": ffmpeg_path,
        "ffprobe": ffprobe_path,
        "ready_for_render": bool(ffmpeg_path),
        "packages": {
            "pyyaml": has_module("yaml"),
            "numpy": has_module("numpy"),
            "Pillow": has_module("PIL"),
            "imageio_ffmpeg": has_module("imageio_ffmpeg"),
            "faster_whisper": has_module("faster_whisper"),
            "mediapipe": has_module("mediapipe"),
            "edge_tts": has_module("edge_tts"),
        },
        "bundled_assets": {
            "fonts": sorted(p.name for p in (SKILL_ROOT / "assets" / "fonts").glob("*") if p.is_file()),
        },
        "install_hints": [],
    }
    if args.with_remotion:
        report["remotion"] = check_remotion(node_path)
    if args.with_hyperframes:
        report["hyperframes"] = check_hyperframes(node_path)
    if installed_now:
        report["installed_now"] = installed_now
    if not ffmpeg_path:
        report["install_hints"].append("Run: python scripts/check_env.py --install (or winget install Gyan.FFmpeg)")
    missing_pkgs = [k for k, v in report["packages"].items() if not v]
    if missing_pkgs:
        report["install_hints"].append(f"Optional packages: pip install {' '.join(missing_pkgs)}")
    print(json.dumps(report, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
