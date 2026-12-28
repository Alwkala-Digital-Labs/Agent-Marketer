"""Native Stage-Gated Motion Video Studio (OpenMontage replacement inside Agent-Marketer)."""

from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path
from typing import Any

import yaml  # type: ignore[import-untyped]

from agent_marketer.core.context import WorkspaceContext
from agent_marketer.core.safety import SafetyManager
from agent_marketer.modules.audio_studio import AudioStudioService, _resolve_ffmpeg
from agent_marketer.modules.av_providers import VideoProviderRouter


class VideoStudioService:
    """4-Gate Stage-Gated Motion Graphics & Video Assembly Engine (Brand & Provider Agnostic)."""

    def __init__(
        self,
        context: WorkspaceContext,
        safety: SafetyManager,
        audio: AudioStudioService | None = None,
        video_router: VideoProviderRouter | None = None,
        playbooks_path: Path | None = None,
    ) -> None:
        self.context = context
        self.workspace_dir = Path(context.workspace_dir)
        self.safety = safety
        self.audio = audio or AudioStudioService(safety=safety)
        self.video_router = video_router or VideoProviderRouter()
        self.root_dir = Path(__file__).resolve().parents[3]
        self.skill_dir = self.root_dir / ".agents" / "skills" / "alwkala-video-studio"
        self.remotion_template_dir = self.root_dir / "templates" / "remotion-brand-video-boilerplate"
        self.remotion_toolchain_dir = Path(
            os.getenv("REMOTION_RUNTIME_ROOT") or (self.root_dir / "toolchains" / "remotion")
        )
        self.playbooks_path = playbooks_path or (self.root_dir / "config" / "video_playbooks.yaml")
        self._script_cache: dict[str, Any] = {}

    def check_env(self, *, with_hyperframes: bool = False, with_remotion: bool = False) -> dict[str, Any]:
        """Run read-only environment readiness check for video & audio tooling."""
        script = self.skill_dir / "scripts" / "check_env.py"
        cmd = [sys.executable, str(script)]
        if with_hyperframes:
            cmd.append("--with-hyperframes")
        if with_remotion:
            cmd.append("--with-remotion")
        res = subprocess.run(cmd, capture_output=True, text=True, check=True)
        data = json.loads(res.stdout)
        return {"read_only": True, **data}

    def check_remotion(self, toolchain_root: str | Path | None = None) -> dict[str, Any]:
        """Check shared Remotion runtime readiness and pinned package versions."""
        env_mod = self._load_script("check_env")
        node_path = shutil.which("node")
        if toolchain_root is None and not os.getenv("REMOTION_RUNTIME_ROOT"):
            return {"read_only": True, **dict(env_mod.check_remotion(node_path))}
        target_root = Path(toolchain_root) if toolchain_root is not None else self.remotion_toolchain_dir
        runtime = target_root.resolve() / "node_modules"
        cli = runtime / "@remotion" / "cli" / "remotion-cli.js"
        if not node_path:
            return {"read_only": True, "available": False, "mode": None, "reason": "Node.js >= 22 not found"}
        if not cli.is_file():
            return {
                "read_only": True,
                "available": False,
                "mode": None,
                "reason": f"Shared runtime missing at {runtime}",
            }
        res = subprocess.run([node_path, str(cli), "versions"], cwd=runtime.parent, capture_output=True, text=True, timeout=20)
        import re

        match = re.search(r"On version: ([^\r\n]+)", res.stdout)
        checked = "All packages have the correct version." in res.stdout
        if res.returncode == 0 and match and checked:
            return {
                "read_only": True,
                "available": True,
                "mode": "shared-workspace-runtime",
                "version": match.group(1),
                "path": str(runtime),
            }
        reason = (res.stderr or res.stdout).strip()[-1000:] or f"version check exited {res.returncode}"
        return {"read_only": True, "available": False, "mode": "shared-workspace-runtime", "reason": reason, "path": str(runtime)}

    def _deep_merge(self, base: dict[str, Any], patch: dict[str, Any]) -> dict[str, Any]:
        merged = dict(base)
        for k, v in patch.items():
            if isinstance(v, dict) and isinstance(merged.get(k), dict):
                merged[k] = self._deep_merge(merged[k], v)
            else:
                merged[k] = v
        return merged

    def remotion_init_project(
        self,
        client: str,
        campaign: str,
        *,
        output_root: str | Path | None = None,
        toolchain_root: str | Path | None = None,
        brand: dict[str, Any] | None = None,
        assets: dict[str, Any] | None = None,
        timeline: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        """Scaffold a tenant-isolated Remotion project linked to the shared runtime."""
        creator = self.remotion_template_dir / "scripts" / "create_project.py"
        if not creator.is_file():
            raise FileNotFoundError(f"Remotion template creator not found: {creator}")
        out_root = (
            self.safety.validate_workspace_path(output_root)
            if output_root is not None
            else self.safety.validate_workspace_path("reports/video-projects")
        )
        tc_root = Path(toolchain_root).resolve() if toolchain_root is not None else self.remotion_toolchain_dir.resolve()
        cmd = [
            sys.executable,
            str(creator),
            "--client",
            str(client),
            "--campaign",
            str(campaign),
            "--output",
            str(out_root),
            "--toolchain-root",
            str(tc_root),
        ]
        res = subprocess.run(cmd, capture_output=True, text=True)
        if res.returncode != 0:
            raise RuntimeError((res.stderr or res.stdout).strip() or "remotion_init_project failed")
        import re

        slug = lambda s: re.sub(r"[^a-z0-9-]+", "-", s.strip().lower()).strip("-")  # noqa: E731
        project_dir = out_root / slug(client) / slug(campaign)
        configured = None
        if any(x is not None for x in (brand, assets, timeline)):
            configured = self.remotion_configure_project(project_dir, brand=brand, assets=assets, timeline=timeline)
        return {
            "created": True,
            "project_dir": str(project_dir),
            "toolchain_root": str(tc_root),
            "stdout": res.stdout.strip(),
            "configured": configured,
        }

    def remotion_configure_project(
        self,
        project_dir: str | Path,
        *,
        brand: dict[str, Any] | None = None,
        assets: dict[str, Any] | None = None,
        timeline: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        """Update brand.json, assets.json, and/or timeline.json in a workspace-contained Remotion project."""
        pdir = self.safety.validate_workspace_path(project_dir)
        if not pdir.is_dir():
            raise FileNotFoundError(f"Remotion project directory not found: {pdir}")
        updated: list[str] = []
        for filename, patch in (("brand.json", brand), ("assets.json", assets), ("timeline.json", timeline)):
            if patch is None:
                continue
            target = pdir / filename
            existing: dict[str, Any] = {}
            if target.is_file():
                existing = json.loads(target.read_text(encoding="utf-8"))
            merged = patch if filename == "assets.json" and "assets" in patch else self._deep_merge(existing, patch)
            target.write_text(json.dumps(merged, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
            updated.append(filename)
        validation = self.remotion_validate_project(pdir)
        return {"project_dir": str(pdir), "updated_files": updated, "validation": validation}

    def remotion_validate_project(self, project_dir: str | Path) -> dict[str, Any]:
        """Run templates/remotion-brand-video-boilerplate/scripts/validate_project.py inside workspace."""
        pdir = self.safety.validate_workspace_path(project_dir)
        validator = pdir / "scripts" / "validate_project.py"
        if not validator.is_file():
            validator = self.remotion_template_dir / "scripts" / "validate_project.py"
        if not validator.is_file():
            raise FileNotFoundError(f"Remotion validator not found: {validator}")
        res = subprocess.run([sys.executable, str(validator), str(pdir)], capture_output=True, text=True)
        lines = [ln.strip() for ln in (res.stdout + "\n" + res.stderr).splitlines() if ln.strip()]
        errors = [ln.lstrip("- ").strip() for ln in lines if ln.startswith("-")]
        if res.returncode != 0 and not errors:
            errors = lines or ["validate_project failed"]
        return {
            "valid": res.returncode == 0,
            "project_dir": str(pdir),
            "output": (res.stdout or res.stderr).strip(),
            "errors": errors,
        }

    def build_remotion_captions(
        self,
        words_file: str | Path | None = None,
        *,
        words: list[dict[str, Any]] | None = None,
        output_file: str | Path | None = None,
    ) -> dict[str, Any]:
        """Convert video_engine.py transcribe words JSON ({w,start,end}) into Remotion Caption[] format."""
        if words is None:
            if words_file is None:
                raise ValueError("Supply either words_file or words list.")
            wf = self.safety.validate_workspace_path(words_file)
            raw = json.loads(wf.read_text(encoding="utf-8"))
            words_list = raw.get("words", raw) if isinstance(raw, dict) else raw
        else:
            words_list = words

        captions: list[dict[str, Any]] = []
        for idx, item in enumerate(words_list):
            txt = str(item.get("w") or item.get("text") or "").strip()
            if not txt:
                continue
            start_ms = int(round(float(item.get("start_ms", item.get("startMs", float(item.get("start", 0.0)) * 1000.0)))))
            end_ms = int(round(float(item.get("end_ms", item.get("endMs", float(item.get("end", 0.0)) * 1000.0)))))
            if end_ms <= start_ms:
                end_ms = start_ms + 120
            # Leading space is required by @remotion/captions createTikTokStyleCaptions.
            captions.append(
                {
                    "text": txt if idx == 0 else f" {txt}",
                    "startMs": start_ms,
                    "endMs": end_ms,
                    "timestampMs": start_ms,
                    "confidence": item.get("confidence"),
                }
            )

        out_path_str: str | None = None
        if output_file is not None:
            outp = self.safety.validate_workspace_path(output_file)
            outp.parent.mkdir(parents=True, exist_ok=True)
            outp.write_text(json.dumps(captions, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
            out_path_str = str(outp)
        return {"count": len(captions), "captions": captions, "output_file": out_path_str}

    def remotion_render_stills(
        self,
        project_dir: str | Path,
        *,
        frames: list[int] | None = None,
        composition_id: str = "BrandVideo",
        output_dir: str = "out/stills",
        show_safe_zone: bool = False,
        dry_run: bool = False,
    ) -> dict[str, Any]:
        """Render individual QA still frames (e.g. frame 0 & mid-motion) via `remotion still`."""
        pdir = self.safety.validate_workspace_path(project_dir)
        out_dir = Path(output_dir) if Path(output_dir).is_absolute() else (pdir / output_dir)
        out_dir = self.safety.validate_workspace_path(out_dir)
        target_frames = [max(0, int(f)) for f in (frames if frames else [0])]
        node_path = shutil.which("node") or "node"
        cli_js = pdir / "node_modules" / "@remotion" / "cli" / "remotion-cli.js"
        commands: list[list[str]] = []
        outputs: list[str] = []
        for fnum in target_frames:
            still_path = out_dir / f"frame_{fnum:04d}.png"
            outputs.append(str(still_path))
            cmd = [
                node_path,
                str(cli_js),
                "still",
                "src/index.ts",
                composition_id,
                str(still_path),
                f"--frame={fnum}",
            ]
            if show_safe_zone:
                cmd.extend(["--props", json.dumps({"showSafeZone": True})])
            commands.append(cmd)

        if dry_run:
            return {
                "dry_run": True,
                "rendered": False,
                "project_dir": str(pdir),
                "frames": target_frames,
                "outputs": outputs,
                "commands": commands,
            }
        if not cli_js.is_file():
            raise RuntimeError(f"Remotion CLI not found at {cli_js}. Link shared toolchain first.")
        self.safety.require_approval({"action": "video_remotion_stills", "project_dir": str(pdir), "frames": target_frames})
        out_dir.mkdir(parents=True, exist_ok=True)
        for cmd in commands:
            res = subprocess.run(cmd, cwd=pdir, capture_output=True, text=True)
            if res.returncode != 0:
                raise RuntimeError((res.stderr or res.stdout).strip()[-2000:] or "remotion still failed")
        return {"dry_run": False, "rendered": True, "project_dir": str(pdir), "frames": target_frames, "outputs": outputs}

    def remotion_render_project(
        self,
        project_dir: str | Path,
        *,
        output_file: str = "out/final.mp4",
        composition_id: str = "BrandVideo",
        concurrency: int | None = None,
        gl: str | None = None,
        frames_range: str | None = None,
        scale: float | None = None,
        dry_run: bool = False,
    ) -> dict[str, Any]:
        """Validate and optionally render a Remotion tenant project with tuning flags and approval gating."""
        pdir = self.safety.validate_workspace_path(project_dir)
        out_path = Path(output_file) if Path(output_file).is_absolute() else (pdir / output_file)
        out_path = self.safety.validate_workspace_path(out_path)
        validation = self.remotion_validate_project(pdir)
        node_path = shutil.which("node") or "node"
        cli_js = pdir / "node_modules" / "@remotion" / "cli" / "remotion-cli.js"
        eff_concurrency = max(1, int(concurrency)) if concurrency is not None else max(1, min(4, (os.cpu_count() or 2) // 2))
        cmd = [
            node_path,
            str(cli_js),
            "render",
            "src/index.ts",
            composition_id,
            str(out_path),
            f"--concurrency={eff_concurrency}",
        ]
        if gl:
            cmd.append(f"--gl={gl}")
        if frames_range:
            cmd.append(f"--frames={frames_range}")
        if scale is not None:
            cmd.append(f"--scale={scale}")
        if dry_run:
            return {
                "dry_run": True,
                "rendered": False,
                "valid": validation["valid"],
                "project_dir": str(pdir),
                "output_file": str(out_path),
                "composition_id": composition_id,
                "command": cmd,
                "validation": validation,
            }
        if not validation["valid"]:
            raise RuntimeError(f"Remotion project validation failed: {'; '.join(validation['errors'])}")
        if not cli_js.is_file():
            raise RuntimeError(f"Remotion CLI not found at {cli_js}. Link shared toolchain first.")
        self.safety.require_approval(
            {"action": "video_remotion_render", "project_dir": str(pdir), "output_file": str(out_path)}
        )
        out_path.parent.mkdir(parents=True, exist_ok=True)
        res = subprocess.run(cmd, cwd=pdir, capture_output=True, text=True)
        if res.returncode != 0:
            raise RuntimeError((res.stderr or res.stdout).strip()[-2000:] or "remotion render failed")
        return {
            "dry_run": False,
            "rendered": True,
            "valid": True,
            "project_dir": str(pdir),
            "output_file": str(out_path),
            "size_bytes": out_path.stat().st_size if out_path.is_file() else 0,
        }

    def validate_shots(
        self,
        csv_file: str | Path | None = None,
        *,
        csv_text: str | None = None,
        target: float | None = None,
        max_clip: float | None = None,
        handles: float = 1.0,
        wps: float = 2.5,
        bible: str | Path | None = None,
    ) -> dict[str, Any]:
        """Validate a shot-list CSV against alwkala-video-studio rules."""
        script = self.skill_dir / "scripts" / "check_shots.py"
        tmp_file: Path | None = None
        try:
            if csv_text is not None:
                with tempfile.NamedTemporaryFile("w", suffix=".csv", delete=False, encoding="utf-8") as tf:
                    tf.write(csv_text)
                    tmp_file = Path(tf.name)
                target_csv = tmp_file
            elif csv_file is not None:
                target_csv = self.safety.validate_workspace_path(csv_file)
            else:
                raise ValueError("Either csv_file or csv_text must be provided.")

            cmd = [sys.executable, str(script), str(target_csv), "--handles", str(handles), "--wps", str(wps)]
            if target is not None:
                cmd.extend(["--target", str(target)])
            if max_clip is not None:
                cmd.extend(["--max-clip", str(max_clip)])
            if bible is not None:
                cmd.extend(["--bible", str(self.safety.validate_workspace_path(bible))])
            res = subprocess.run(cmd, capture_output=True, text=True)
            lines = [ln.strip() for ln in (res.stdout + "\n" + res.stderr).splitlines() if ln.strip()]
            problems = [ln.lstrip("-• ").strip() for ln in lines if ln.startswith(("-", "•")) or "no method" in ln or "ERROR" in ln.upper()]
            if res.returncode != 0 and not problems:
                problems = lines or ["validate_shots failed"]
            import csv as _csv
            with target_csv.open("r", encoding="utf-8") as fh:
                rows = list(_csv.DictReader(fh))
                shot_count = len(rows)
                total_duration_sec = round(sum(float(r.get("duration") or 0.0) for r in rows), 2)
            return {
                "valid": res.returncode == 0,
                "shot_count": shot_count,
                "total_duration_sec": total_duration_sec,
                "problems": problems,
            }
        finally:
            if tmp_file and tmp_file.exists():
                tmp_file.unlink(missing_ok=True)

    def _load_script(self, name: str) -> Any:
        if name in self._script_cache:
            return self._script_cache[name]
        import importlib.util

        scripts_dir = self.skill_dir / "scripts"
        if str(scripts_dir) not in sys.path:
            sys.path.insert(0, str(scripts_dir))
        path = scripts_dir / f"{name}.py"
        spec = importlib.util.spec_from_file_location(f"alwkala_vs_{name}", path)
        if spec is None or spec.loader is None:
            raise FileNotFoundError(f"Script not found: {path}")
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        self._script_cache[name] = mod
        return mod

    def validate_plan(self, plan_file: str | Path) -> dict[str, Any]:
        """Validate a video_engine.py edit plan JSON/YAML with workspace path containment and rule checks."""
        p = self.safety.validate_workspace_path(plan_file)
        data = yaml.safe_load(p.read_text(encoding="utf-8")) or {}
        if not isinstance(data, dict):
            return {"valid": False, "plan_file": str(p), "segment_count": 0, "issues": ["Plan root must be an object/mapping"]}

        def _check_ref(val: Any) -> None:
            if not val:
                return
            ref = Path(str(val))
            candidate = ref if ref.is_absolute() else (p.parent / ref)
            self.safety.validate_workspace_path(candidate)

        for key in ("source", "brand", "words", "faces", "matte"):
            _check_ref(data.get(key))
        segments = data.get("segments") or []
        for seg in segments:
            if isinstance(seg, dict):
                for field in ("broll", "top", "background", "matte"):
                    _check_ref(seg.get(field))

        ve = self._load_script("video_engine")
        issues = list(ve.validate_plan(data, p.parent))
        return {"valid": len(issues) == 0, "plan_file": str(p), "segment_count": len(segments), "issues": issues}

    def probe_media(self, media_file: str | Path) -> dict[str, Any]:
        """Probe a workspace media file via video_engine.py (converting SystemExit to RuntimeError)."""
        p = self.safety.validate_workspace_path(media_file)
        ve = self._load_script("video_engine")
        try:
            return dict(ve.probe(p))
        except SystemExit as exc:
            raise RuntimeError(str(exc) or "probe_media failed") from exc

    def render_plan(
        self,
        plan_file: str | Path,
        out: str | Path,
        *,
        lufs: float | None = None,
        dry_run: bool = False,
    ) -> dict[str, Any]:
        """Validate and optionally render a workspace video edit plan."""
        info = self.validate_plan(plan_file)
        out_path = self.safety.validate_workspace_path(out)
        if dry_run:
            return {"dry_run": True, "rendered": False, "valid": True, "out": str(out_path), **info}
        self.safety.require_approval({"action": "video_render_plan", "plan": str(plan_file), "out": str(out_path)})
        script = self.skill_dir / "scripts" / "video_engine.py"
        cmd = [sys.executable, str(script), "render", str(info["plan_file"]), "-o", str(out_path)]
        if lufs is not None:
            cmd.extend(["--lufs", str(lufs)])
        res = subprocess.run(cmd, capture_output=True, text=True)
        if res.returncode != 0:
            raise RuntimeError(res.stderr.strip() or res.stdout.strip() or "render_plan failed")
        return {"dry_run": False, "rendered": True, "valid": True, "out": str(out_path)}

    def list_production_options(self) -> dict[str, Any]:
        """Return all available video, voice, and mastering paths so the user can choose."""
        return {
            "video_providers": self.video_router.list_providers(),
            "voice_providers": self.audio.voice_router.list_providers(),
            "mastering_presets": list(self.audio.MASTERING_PRESETS.keys()),
            "playbooks": list(self.list_playbooks().keys()),
        }

    def build_flow_workflow_spec(self, project_dir: Path) -> dict[str, Any]:
        """Generate an Asset-First Google Flow workflow spec (Project + Ingredients + Approved Shots)."""
        project_dir = self.safety.validate_workspace_path(project_dir)
        project = json.loads((project_dir / "project.json").read_text(encoding="utf-8"))
        brand = project.get("brand", {})
        ingredients: list[str] = []
        if brand.get("logo_path"):
            ingredients.append(str(brand["logo_path"]))
        shots: list[dict[str, Any]] = []
        for idx, b in enumerate(project.get("beats", []), start=1):
            media = str(b.get("media", ""))
            if media and media not in ingredients:
                ingredients.append(media)
            shots.append(
                {
                    "shot_index": idx,
                    "mode": "Frames" if media else "Ingredients",
                    "reference_media": media,
                    "duration_sec": round(float(b.get("end", 4.0)) - float(b.get("start", 0.0)), 2),
                    "camera_motion": b.get("camera_motion", "slow_macro_push_in" if idx % 2 else "smooth_parallax"),
                    "negative_constraints": ["no_text", "no_floating_logo", "clean_top_bottom_safe_zone"],
                }
            )
        spec = {
            "project_name": project.get("project_name", "untitled_flow_project"),
            "aspect_ratio": "9:16" if project["dimensions"]["height"] > project["dimensions"]["width"] else "16:9",
            "ingredients": ingredients,
            "shots": shots,
            "gate_policy": "upload_ingredients_first -> user_approve_gate_a -> pilot_shot_only -> user_approve_gate_b",
        }
        (project_dir / "flow_workflow_spec.json").write_text(json.dumps(spec, ensure_ascii=False, indent=2), encoding="utf-8")
        return spec

    def list_playbooks(self) -> dict[str, Any]:
        if not self.playbooks_path.is_file():
            return {}
        data = yaml.safe_load(self.playbooks_path.read_text(encoding="utf-8")) or {}
        return dict(data.get("playbooks", {}))

    def create_project_brief(self, spec: dict[str, Any], project_dir: Path) -> dict[str, Any]:
        """Gate 1: Validate playbook, script word budget, and persist project.json."""
        project_dir = self.safety.validate_workspace_path(project_dir)
        project_dir.mkdir(parents=True, exist_ok=True)
        playbooks = self.list_playbooks()
        pb_name = str(spec.get("playbook", "social_reels_energetic"))
        pb = playbooks.get(pb_name) or {
            "aspect_ratio": "9:16",
            "width": 1080,
            "height": 1920,
            "fps": 30,
            "target_lufs": -14.0,
            "safe_margins": {"top": 210, "bottom": 310, "side": 64},
        }

        duration_sec = int(spec.get("duration_sec", 15))
        script_in = spec.get("script") or {}
        script = self.audio.build_script_spec(
            hook=str(script_in.get("hook", "")),
            body=str(script_in.get("body", "")),
            cta=str(script_in.get("cta", "")),
            duration_sec=duration_sec,
            dialect=str(spec.get("dialect", "ar-EG")),
        )

        brand_data: dict[str, Any] = {}
        if spec.get("brand_file"):
            bf = Path(spec["brand_file"])
            if bf.is_file():
                brand_data = json.loads(bf.read_text(encoding="utf-8"))
        brand_data.update(dict(spec.get("brand", {})))

        project = {
            "project_name": str(spec.get("project_name", "untitled_video")),
            "brand": brand_data,
            "playbook": pb_name,
            "dimensions": {"width": int(pb["width"]), "height": int(pb["height"]), "fps": int(pb.get("fps", 30))},
            "safe_margins": dict(pb.get("safe_margins", {})),
            "typography_scale": dict(pb.get("typography_scale", {})),
            "target_lufs": float(pb.get("target_lufs", -14.0)),
            "duration_sec": duration_sec,
            "video_provider": str(spec.get("video_provider", "local_footage")),
            "voice_provider": str(spec.get("voice_provider", "auto")),
            "voice_name": str(spec.get("voice_name", "")),
            "voice_options": dict(spec.get("voice_options", {})),
            "bgm_path": spec.get("bgm_path"),
            "script": script,
            "beats": list(spec.get("beats", [])),
            "sfx_events": list(spec.get("sfx_events", [])),
            "gate_status": {"gate_1_brief": "approved", "gate_2_styleframes": "pending", "gate_3_audio": "pending", "gate_4_render": "pending"},
        }
        (project_dir / "project.json").write_text(json.dumps(project, ensure_ascii=False, indent=2), encoding="utf-8")
        return project

    def craft_check(self, project: dict[str, Any]) -> dict[str, Any]:
        """Automated pre-render craft audit (safe zones, type floor, Frame 0 hook, dead stretches)."""
        w = int(project["dimensions"]["width"])
        h = int(project["dimensions"]["height"])
        margins = project.get("safe_margins", {})
        t_scale = project.get("typography_scale", {})
        beats = project.get("beats", [])
        warnings: list[str] = []

        min_floor = max(28, int(round(min(w, h) * 0.026)))
        for key in ("h1_px", "h2_px", "ribbon_px", "callout_px", "cta_px"):
            val = int(t_scale.get(key, min_floor))
            if val < min_floor:
                warnings.append(f"text_below_floor:{key}={val}<{min_floor}")

        if h > w:
            if int(margins.get("top", 0)) < 70 or int(margins.get("bottom", 0)) < 100:
                warnings.append("outside_safe_zone:vertical_margins_too_tight")

        if not beats or float(beats[0].get("start", 0.0)) > 0.05:
            warnings.append("first_frame_empty:beat_0_must_start_at_0")

        for idx, b in enumerate(beats):
            dur = float(b.get("end", 0)) - float(b.get("start", 0))
            if dur > 4.5 and not b.get("zoom"):
                warnings.append(f"dead_stretch:beat_{idx}_duration_{dur:.1f}s")

        return {"ok": len(warnings) == 0, "warnings": warnings, "min_floor_px": min_floor}

    def _build_motion_html(self, project: dict[str, Any], out_html: Path) -> Path:
        """Generate a self-contained, transparent-background kinetic Motion Graphics HTML stage."""
        w = int(project["dimensions"]["width"])
        h = int(project["dimensions"]["height"])
        margins = project.get("safe_margins", {})
        top_m = int(margins.get("top", 76))
        bot_m = int(margins.get("bottom", 115))
        side_m = int(margins.get("side", 64))

        t_scale = project.get("typography_scale", {})
        logo_w = int(round(w * float(t_scale.get("logo_width_pct", 0.39))))
        h1_px = int(t_scale.get("h1_px", max(74, round(w * 0.10))))
        h2_px = int(t_scale.get("h2_px", max(58, round(w * 0.078))))
        ribbon_px = int(t_scale.get("ribbon_px", max(32, round(w * 0.041))))
        callout_px = int(t_scale.get("callout_px", max(28, round(w * 0.035))))
        cta_px = int(t_scale.get("cta_px", max(28, round(w * 0.033))))

        brand = project.get("brand", {})
        primary = str(brand.get("primary_color", "#1E293B"))
        accent = str(brand.get("accent_color", "#FBBF24"))
        ink = str(brand.get("ink_color", "#F8FAFC"))
        secondary_dark = str(brand.get("secondary_color", "#0F172A"))
        locale = str(brand.get("locale", "ar"))
        direction = "rtl" if locale.startswith("ar") else "ltr"
        logo_path = brand.get("logo_path")
        show_header_logo = bool(t_scale.get("show_header_logo", brand.get("show_header_logo", True)))
        show_footer_overlay = bool(t_scale.get("show_footer_overlay", brand.get("show_footer_overlay", True)))
        logo_uri = Path(logo_path).resolve().as_uri() if (show_header_logo and logo_path and Path(logo_path).is_file()) else ""

        font_dir = self.root_dir / ".agents" / "skills" / "alwkala-video-studio" / "assets" / "fonts"
        display_font = (font_dir / "tmanya-display.otf").as_uri() if (font_dir / "tmanya-display.otf").is_file() else ""
        body_font = (font_dir / "Cairo-Black.ttf").as_uri() if (font_dir / "Cairo-Black.ttf").is_file() else ""

        beats = project.get("beats", [])
        beats_json = json.dumps(beats, ensure_ascii=False)
        logo_html = f"<div class='logo-slot'><img class='brand-logo' src='{logo_uri}' alt='logo'/></div>" if logo_uri else ""

        html = f"""<!DOCTYPE html>
<html lang="{locale}" dir="{direction}">
<head><meta charset="utf-8"><style>
@font-face {{ font-family:'Disp'; src:url('{display_font}'); }}
@font-face {{ font-family:'BodyB'; src:url('{body_font}'); }}
* {{ box-sizing:border-box; margin:0; padding:0; }}
body {{ width:{w}px; height:{h}px; background:transparent; overflow:hidden; font-family:'BodyB',system-ui,sans-serif; position:relative; }}
.vignette-top {{
  position:absolute; top:0; left:0; right:0; height:{round(h * 0.40)}px;
  background:linear-gradient(180deg, rgba(15,23,42,0.72) 0%, rgba(15,23,42,0.34) 55%, rgba(15,23,42,0) 100%);
  pointer-events:none;
}}
.vignette-bot {{
  position:absolute; bottom:0; left:0; right:0; height:{round(h * 0.18)}px;
  background:linear-gradient(0deg, rgba(15,23,42,0.62) 0%, rgba(15,23,42,0) 100%);
  pointer-events:none;
}}
.safe {{
  position:absolute; top:{top_m}px; bottom:{bot_m}px; left:{side_m}px; right:{side_m}px;
  display:flex; flex-direction:column; justify-content:space-between; align-items:center; pointer-events:none;
}}
.header-stack {{ display:flex; flex-direction:column; align-items:center; gap:18px; width:100%; text-align:center; }}
.logo-slot {{ height:{round(h * 0.105)}px; display:flex; align-items:center; justify-content:center; width:100%; }}
.brand-logo {{ width:{logo_w}px; max-height:{round(h * 0.10)}px; object-fit:contain; filter:drop-shadow(0 0 3px rgba(255,255,255,0.85)) drop-shadow(0 6px 18px rgba(0,0,0,0.45)); }}
.headline-wrap {{ position:relative; display:flex; flex-direction:column; align-items:center; gap:12px; width:100%; padding:0 12px; }}
.lt-title {{
  font-family:'Disp','BodyB',sans-serif; font-size:{h1_px}px; color:#FFFFFF; line-height:1.02;
  text-shadow:0 8px 24px rgba(0,0,0,0.52), 0 2px 6px rgba(0,0,0,0.45);
  will-change:transform,opacity; max-width:96%;
}}
.lt-title .h2 {{ display:block; font-size:{h2_px}px; line-height:1.08; color:#FFFFFF; }}
.lt-title .hl {{ color:{accent}; }}
.lt-title .hl-green {{ color:#A3E635; }}
.lt-title .hl-3d {{
  display:inline-block; background:{primary}; color:#FFFFFF; padding:4px 34px 10px; border-radius:26px;
  border:5px solid #FFFFFF; box-shadow:0 12px 0 {secondary_dark}, 0 18px 28px rgba(0,0,0,0.45);
  transform:rotate(-2deg); margin-bottom:6px;
}}
.lt-title .hl-splash {{
  display:inline-block; background:{accent}; color:{primary}; padding:2px 44px 8px;
  border-radius:18px 36px 20px 32px; transform:rotate(-1.5deg);
  text-shadow:none; box-shadow:0 10px 24px rgba(0,0,0,0.38);
}}
.burst-row {{ display:flex; align-items:center; justify-content:center; gap:14px; width:100%; }}
.burst-svg {{ width:54px; height:54px; flex-shrink:0; }}
.brush-line {{ width:420px; height:22px; flex-shrink:0; will-change:transform,opacity; }}
.sub-ribbon {{
  background:{accent}; color:{secondary_dark}; font-family:'BodyB',sans-serif; font-size:{ribbon_px}px;
  padding:8px 36px; border-radius:12px; transform:rotate(-2deg);
  box-shadow:0 10px 24px rgba(0,0,0,0.42); line-height:1.15;
}}
.callout-box {{
  position:absolute; top:{round(h * 0.42)}px; left:{side_m + 18}px;
  display:flex; flex-direction:column; align-items:flex-start; gap:6px;
  color:#FFFFFF; font-family:'BodyB',sans-serif; font-size:{callout_px}px; line-height:1.15;
  text-shadow:0 4px 14px rgba(0,0,0,0.65); will-change:transform,opacity;
}}
.footer-pill {{
  background:{primary}; color:{ink}; border:2px solid {accent};
  font-family:'BodyB',sans-serif; font-size:{cta_px}px; padding:12px 40px; border-radius:999px;
  box-shadow:0 10px 26px rgba(0,0,0,0.48); will-change:transform,opacity;
}}
.footer-pill.ribbon-red {{
  background:{primary}; color:#FFFFFF; border:none; border-radius:14px; transform:rotate(-2deg);
  padding:14px 44px; box-shadow:0 12px 26px rgba(0,0,0,0.5);
}}
</style></head>
<body>
  <div class="vignette-top"></div>
  <div class="vignette-bot"></div>
  <div class="safe">
    <div class="header-stack">
      {logo_html}
      <div class="headline-wrap" id="hw">
        <div class="burst-row">
          <svg class="burst-svg" id="burst-r" viewBox="0 0 60 60" fill="none">
            <path d="M46 18 L18 8 M48 32 L14 30 M44 46 L20 52" stroke="{accent}" stroke-width="5" stroke-linecap="round"/>
          </svg>
          <div class="lt-title" id="lt-title"></div>
          <svg class="burst-svg" id="burst-l" viewBox="0 0 60 60" fill="none">
            <path d="M14 18 L42 8 M12 32 L46 30 M16 46 L40 52" stroke="{accent}" stroke-width="5" stroke-linecap="round"/>
          </svg>
        </div>
        <svg class="brush-line" id="brush" viewBox="0 0 420 18" fill="none">
          <path d="M10 13 C130 2, 290 2, 410 11" stroke="{accent}" stroke-width="9" stroke-linecap="round"/>
        </svg>
        <div class="sub-ribbon" id="sub-ribbon"></div>
      </div>
    </div>
    <div class="callout-box" id="callout">
      <span id="callout-txt"></span>
      <svg width="74" height="44" viewBox="0 0 74 44" fill="none">
        <path d="M14 4 C10 24, 34 34, 64 32 M54 24 L66 32 L54 40" stroke="#FFFFFF" stroke-width="4" stroke-linecap="round" stroke-linejoin="round"/>
      </svg>
    </div>
    <div class="footer-pill" id="fpill"></div>
  </div>
  <script>
    const BEATS = {beats_json};
    const easeOut = t => 1 - Math.pow(1 - Math.max(0, Math.min(1, t)), 3);
    const hw = document.getElementById('hw');
    const ltTitle = document.getElementById('lt-title');
    const subRibbon = document.getElementById('sub-ribbon');
    const brush = document.getElementById('brush');
    const burstL = document.getElementById('burst-l');
    const burstR = document.getElementById('burst-r');
    const callout = document.getElementById('callout');
    const calloutTxt = document.getElementById('callout-txt');
    const fpill = document.getElementById('fpill');
    const logoEl = document.querySelector('.brand-logo');
    function seek(sec) {{
      let active = BEATS[0] || {{ start: 0, end: 15, badge: '', title_html: '', title: '', subtitle: '' }};
      let idx = 0;
      for (let i = 0; i < BEATS.length; i++) {{
        const b = BEATS[i];
        if (sec >= (b.start || 0) && sec < (b.end || 999)) {{ active = b; idx = i; break; }}
      }}
      const localT = Math.max(0, sec - (active.start || 0));
      const instantZero = (idx === 0 && active.frame_zero_hook !== false);
      const pIn = instantZero ? 1 : easeOut(localT / 0.40);
      const rem = Math.max(0, (active.end || 15) - sec);
      const pOut = rem < 0.20 ? Math.max(0, rem / 0.20) : 1;
      const alpha = pIn * pOut;

      if (logoEl) {{
        logoEl.style.display = active.show_logo === false ? 'none' : 'block';
      }}
      if (active.title_html) {{ ltTitle.innerHTML = active.title_html; }}
      else {{ ltTitle.textContent = active.title || ''; }}
      hw.style.opacity = alpha;
      hw.style.transform = `translateY(${{(1 - pIn) * 28}}px) scale(${{0.96 + 0.04 * pIn}})`;

      const showBursts = active.burst_rays === true ? 'block' : 'none';
      burstL.style.display = showBursts;
      burstR.style.display = showBursts;

      const showBrush = active.show_brush !== false;
      brush.style.display = showBrush ? 'block' : 'none';
      brush.style.opacity = alpha;
      brush.style.transform = `scaleX(${{0.4 + 0.6 * pIn}})`;

      subRibbon.textContent = active.subtitle || '';
      subRibbon.style.display = active.subtitle ? 'inline-block' : 'none';

      calloutTxt.textContent = active.callout || '';
      callout.style.opacity = active.callout ? alpha : 0;

      const showFooter = {str(show_footer_overlay).lower()} && Boolean(active.badge);
      fpill.textContent = showFooter ? active.badge : '';
      fpill.className = active.badge_style === 'ribbon-red' ? 'footer-pill ribbon-red' : 'footer-pill';
      fpill.style.display = showFooter ? 'inline-block' : 'none';
      fpill.style.opacity = showFooter ? alpha : 0;
      fpill.style.transform = (active.badge_style === 'ribbon-red' ? 'rotate(-2deg) ' : '') + `translateY(${{(1 - pIn) * 18}}px)`;
    }}
    window.__seekMotion = seek;
    seek(0.8);
  </script>
</body></html>"""
        out_html.write_text(html, encoding="utf-8")
        return out_html

    @staticmethod
    def _media_scale_filter(w: int, h: int, fit: str = "cover", pad_hex: str = "#1E293B") -> str:
        if fit == "contain":
            color = pad_hex.lstrip("#")
            return f"scale={w}:{h}:force_original_aspect_ratio=decrease,pad={w}:{h}:(ow-iw)/2:(oh-ih)/2:color=#{color},setsar=1"
        return f"scale={w}:{h}:force_original_aspect_ratio=increase,crop={w}:{h},setsar=1"

    def _run_playwright_js(self, js_body: str) -> None:
        pw_mod = (self.root_dir / "tools" / "playwright" / "node_modules" / "playwright").as_posix()
        full = (
            f"const {{ chromium }} = require('{pw_mod}');"
            f"(async () => {{ {js_body} }})().catch(e => {{ console.error(e); process.exit(1); }});"
        )
        subprocess.run(["node", "-e", full], check=True)

    def render_styleframes(self, project_dir: Path, timestamps: list[float] | None = None) -> dict[str, Any]:
        """Gate 2: Render 4 Styleframes combining live footage keyframes + Motion Graphics."""
        project_dir = self.safety.validate_workspace_path(project_dir)
        project = json.loads((project_dir / "project.json").read_text(encoding="utf-8"))
        sf_dir = project_dir / "styleframes"
        sf_dir.mkdir(parents=True, exist_ok=True)
        ffmpeg = _resolve_ffmpeg()
        w, h = project["dimensions"]["width"], project["dimensions"]["height"]

        motion_html = self._build_motion_html(project, project_dir / "motion.html")
        beats = project.get("beats", [])
        times = timestamps or [round((b.get("start", 0) + b.get("end", 4)) / 2, 2) for b in beats[:4]]
        if not times:
            times = [0.8, 4.0, 8.0, 12.5]

        # Render alpha motion overlays at each timestamp
        ov_paths = [sf_dir / f"ov_{i}.png" for i in range(len(times))]
        steps_js = "".join(
            f"await p.evaluate(t => window.__seekMotion(t), {t});"
            f"await p.screenshot({{ path: '{ov_paths[i].as_posix()}', omitBackground: true }});"
            for i, t in enumerate(times)
        )
        self._run_playwright_js(
            f"const b = await chromium.launch({{ channel: 'chrome' }}).catch(() => chromium.launch({{ channel: 'msedge' }}));"
            f"const p = await b.newPage({{ viewport: {{ width: {w}, height: {h} }} }});"
            f"await p.goto('{motion_html.as_uri()}', {{ waitUntil: 'load' }});"
            f"{steps_js} await b.close();"
        )

        # Extract background frames from beats and composite overlays
        out_frames: list[str] = []
        for i, t in enumerate(times):
            beat = beats[min(i, len(beats) - 1)] if beats else {}
            src = beat.get("media")
            bg_img = sf_dir / f"bg_{i}.jpg"
            sf_out = sf_dir / f"styleframe_{i + 1:02d}.jpg"
            if src and Path(src).is_file():
                p_src = Path(src)
                fit_mode = str(beat.get("fit") or ("contain" if p_src.suffix.lower() in (".jpg", ".jpeg", ".png", ".webp") else "cover"))
                pad_hex = str(project.get("brand", {}).get("primary_color", "#1E293B"))
                vf = self._media_scale_filter(w, h, fit=fit_mode, pad_hex=pad_hex)
                if p_src.suffix.lower() in (".jpg", ".jpeg", ".png", ".webp"):
                    subprocess.run([ffmpeg, "-y", "-i", str(p_src), "-vf", vf, "-frames:v", "1", str(bg_img)], check=True, capture_output=True)
                else:
                    clip_offset = float(beat.get("clip_start", 0.0)) + max(0.2, (t - float(beat.get("start", 0.0))))
                    subprocess.run([ffmpeg, "-y", "-ss", str(clip_offset), "-i", str(p_src), "-vf", vf, "-frames:v", "1", str(bg_img)], check=True, capture_output=True)
                subprocess.run(
                    [ffmpeg, "-y", "-i", str(bg_img), "-i", str(ov_paths[i]), "-filter_complex", "[0:v][1:v]overlay=0:0", "-frames:v", "1", str(sf_out)],
                    check=True, capture_output=True,
                )
            else:
                pad_hex = str(project.get("brand", {}).get("primary_color", "#1E293B")).lstrip("#")
                subprocess.run([ffmpeg, "-y", "-f", "lavfi", "-i", f"color=c=#{pad_hex}:s={w}x{h}:d=1", "-i", str(ov_paths[i]), "-filter_complex", "[0:v][1:v]overlay=0:0", "-frames:v", "1", str(sf_out)], check=True, capture_output=True)
            out_frames.append(str(sf_out))

        sheet = sf_dir / "styleframes_sheet.jpg"
        subprocess.run(
            [ffmpeg, "-y", "-i", str(sf_dir / "styleframe_%02d.jpg"), "-vf", f"scale=360:-1,tile={len(out_frames)}x1", "-frames:v", "1", str(sheet)],
            check=True, capture_output=True,
        )
        phone_sheet = sf_dir / "phone_sheet_360.jpg"
        subprocess.run(
            [ffmpeg, "-y", "-i", str(sf_dir / "styleframe_%02d.jpg"), "-vf", "scale=360:-1,tile=2x2:padding=8:color=white", "-frames:v", "1", str(phone_sheet)],
            check=True, capture_output=True,
        )
        craft = self.craft_check(project)
        project["gate_status"]["gate_2_styleframes"] = "ready_for_review"
        (project_dir / "project.json").write_text(json.dumps(project, ensure_ascii=False, indent=2), encoding="utf-8")
        return {"styleframes": out_frames, "sheet": str(sheet), "phone_sheet": str(phone_sheet), "craft_check": craft}

    def build_audio_master(self, project_dir: Path) -> dict[str, Any]:
        """Gate 3: Generate VO + SFX + ducked BGM master at target LUFS."""
        project_dir = self.safety.validate_workspace_path(project_dir)
        project = json.loads((project_dir / "project.json").read_text(encoding="utf-8"))
        aud_dir = project_dir / "audio"
        aud_dir.mkdir(parents=True, exist_ok=True)

        vo_opts = project.get("voice_options", {})
        vo_wav = aud_dir / "vo_clean.wav"
        vo_info = self.audio.synthesize_vo(
            project["script"]["full_text"],
            vo_wav,
            dialect=project["script"].get("dialect", "ar-EG"),
            voice=project.get("voice_name", ""),
            provider=project.get("voice_provider", "auto"),
            mastering=str(vo_opts.get("mastering", "broadcast")),
            rate=str(vo_opts.get("rate", "+0%")),
            pitch=str(vo_opts.get("pitch", "+0Hz")),
            persona=str(vo_opts.get("persona", "Puck")),
            delivery_style=str(vo_opts.get("delivery_style", "reels")),
        )
        master_wav = aud_dir / "master_audio.wav"
        raw_lufs = project.get("target_lufs")
        mix_info = self.audio.master_three_layer_audio(
            vo_wav=vo_wav,
            out_audio=master_wav,
            duration_sec=float(project["duration_sec"]),
            bgm_path=Path(project["bgm_path"]) if project.get("bgm_path") else None,
            sfx_events=project.get("sfx_events", []),
            target_lufs=float(raw_lufs) if raw_lufs is not None else None,
        )
        project["gate_status"]["gate_3_audio"] = "ready"
        (project_dir / "project.json").write_text(json.dumps(project, ensure_ascii=False, indent=2), encoding="utf-8")
        return {"voice": vo_info, "mix": mix_info}

    def render_motion_video(self, project_dir: Path, out_mp4: Path, *, motion_fps: int = 15) -> dict[str, Any]:
        """Gate 4: Render alpha RGBA Motion Graphics, composite over video beats, and mux 3-layer audio."""
        project_dir = self.safety.validate_workspace_path(project_dir)
        project = json.loads((project_dir / "project.json").read_text(encoding="utf-8"))
        out_mp4 = self.safety.validate_workspace_path(out_mp4)
        out_mp4.parent.mkdir(parents=True, exist_ok=True)
        ffmpeg = _resolve_ffmpeg()
        w, h = project["dimensions"]["width"], project["dimensions"]["height"]
        dur = float(project["duration_sec"])

        motion_html = self._build_motion_html(project, project_dir / "motion.html")
        alpha_dir = project_dir / "alpha_frames"
        alpha_dir.mkdir(parents=True, exist_ok=True)
        total_frames = int(dur * motion_fps)

        self._run_playwright_js(
            f"const b = await chromium.launch({{ channel: 'chrome' }}).catch(() => chromium.launch({{ channel: 'msedge' }}));"
            f"const p = await b.newPage({{ viewport: {{ width: {w}, height: {h} }} }});"
            f"await p.goto('{motion_html.as_uri()}', {{ waitUntil: 'load' }});"
            f"for (let i = 0; i < {total_frames}; i++) {{"
            f"  await p.evaluate(sec => window.__seekMotion(sec), i / {motion_fps});"
            f"  await p.screenshot({{ path: '{alpha_dir.as_posix()}/a_' + String(i).padStart(4, '0') + '.png', omitBackground: true }});"
            f"}}"
            f"await b.close();"
        )

        # Build silent base video track from beats
        beats_dir = project_dir / "video_beats"
        beats_dir.mkdir(parents=True, exist_ok=True)
        beat_parts: list[Path] = []
        for idx, b in enumerate(project.get("beats", [])):
            b_dur = float(b["end"]) - float(b["start"])
            part = beats_dir / f"b_{idx:02d}.mp4"
            src = Path(b["media"])
            fit_mode = str(b.get("fit") or ("contain" if src.suffix.lower() in (".jpg", ".jpeg", ".png", ".webp") else "cover"))
            pad_hex = str(project.get("brand", {}).get("primary_color", "#1E293B"))
            vf = f"{self._media_scale_filter(w, h, fit=fit_mode, pad_hex=pad_hex)},fps=30,format=yuv420p"
            if src.suffix.lower() in (".jpg", ".jpeg", ".png", ".webp"):
                z_pair = b.get("zoom") or ([1.0, 1.06] if idx % 2 == 0 else [1.06, 1.0])
                z0, z1 = float(z_pair[0]), float(z_pair[1])
                n_frames = max(1, int(round(b_dur * 30)))
                base_2x = self._media_scale_filter(w * 2, h * 2, fit=fit_mode, pad_hex=pad_hex)
                zp = (
                    f"{base_2x},"
                    f"zoompan=z='({z0}+({z1}-{z0})*on/{max(1, n_frames - 1)})':"
                    f"x='(iw-iw/zoom)*0.5':y='(ih-ih/zoom)*0.5':d={n_frames}:s={w}x{h}:fps=30,"
                    f"setsar=1,format=yuv420p"
                )
                subprocess.run(
                    [ffmpeg, "-y", "-i", str(src), "-vf", zp, "-t", str(b_dur), "-an", "-c:v", "libx264", "-preset", "fast", "-crf", "18", str(part)],
                    check=True, capture_output=True,
                )
            else:
                cstart = float(b.get("clip_start", 0.0))
                subprocess.run(
                    [ffmpeg, "-y", "-ss", str(cstart), "-t", str(b_dur), "-i", str(src), "-vf", vf, "-an", "-c:v", "libx264", "-preset", "fast", "-crf", "18", str(part)],
                    check=True, capture_output=True,
                )
            beat_parts.append(part)

        master_audio = project_dir / "audio" / "master_audio.wav"
        inputs: list[str] = []
        concat_labels: list[str] = []
        for i, p in enumerate(beat_parts):
            inputs.extend(["-i", str(p)])
            concat_labels.append(f"[{i}:v]")
        alpha_idx = len(beat_parts)
        audio_idx = alpha_idx + 1
        inputs.extend(["-framerate", str(motion_fps), "-i", str(alpha_dir / "a_%04d.png"), "-i", str(master_audio)])

        fc = (
            f"{''.join(concat_labels)}concat=n={len(beat_parts)}:v=1:a=0[bg];"
            f"[{alpha_idx}:v]fps=30[mg];"
            f"[bg][mg]overlay=0:0:shortest=1[vout]"
        )
        subprocess.run(
            [
                ffmpeg, "-y", *inputs,
                "-filter_complex", fc,
                "-map", "[vout]", "-map", f"{audio_idx}:a",
                "-c:v", "libx264", "-preset", "fast", "-crf", "19", "-pix_fmt", "yuv420p",
                "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart",
                str(out_mp4),
            ],
            check=True, capture_output=True,
        )

        qa_sheet = out_mp4.with_name(out_mp4.stem + "_qa_sheet.jpg")
        subprocess.run(
            [
                ffmpeg, "-y", "-i", str(out_mp4),
                "-vf", "select='eq(n,30)+eq(n,120)+eq(n,240)+eq(n,380)',scale=360:-1,tile=4x1",
                "-fps_mode", "vfr", "-frames:v", "1", str(qa_sheet),
            ],
            check=True, capture_output=True,
        )
        project["gate_status"]["gate_4_render"] = "completed"
        (project_dir / "project.json").write_text(json.dumps(project, ensure_ascii=False, indent=2), encoding="utf-8")
        return {"video_mp4": str(out_mp4), "qa_sheet": str(qa_sheet), "size_bytes": out_mp4.stat().st_size}
