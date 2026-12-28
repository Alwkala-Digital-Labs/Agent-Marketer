from __future__ import annotations
import json
import re
import sys
from pathlib import Path

root = Path(sys.argv[1] if len(sys.argv) > 1 else ".").resolve()
errors: list[str] = []
warnings: list[str] = []


def load(name: str) -> dict:
    try:
        return json.loads((root / name).read_text(encoding="utf-8"))
    except Exception as exc:
        errors.append(f"{name}: cannot read valid JSON ({exc})")
        return {}


def lint_motion_sources(src_dir: Path) -> None:
    """Static motion & Arabic typography linter aligned with reels-motion-rules.md."""
    if not src_dir.is_dir():
        return
    forbidden_patterns = (
        (re.compile(r"\bMath\.random\s*\("), "use random('seed') instead of Math.random()"),
        (re.compile(r"\bDate\.now\s*\("), "avoid Date.now() in deterministic Remotion renders"),
        (re.compile(r"\bsetTimeout\s*\("), "avoid setTimeout() in deterministic Remotion renders"),
        (re.compile(r"@keyframes\b"), "forbidden CSS @keyframes in Remotion motion sources"),
        (re.compile(r"\banimate-[a-z0-9-]+"), "forbidden Tailwind animate-* class in Remotion sources"),
        (re.compile(r"\btransition\s*:\s*['\"]"), "forbidden CSS transition property in Remotion sources"),
        (re.compile(r"\banimation\s*:\s*['\"]"), "forbidden CSS animation property in Remotion sources"),
        (re.compile(r"<img\b"), "use <Img> from remotion instead of raw <img>"),
    )
    for ts_file in sorted(src_dir.rglob("*.ts*")):
        rel = ts_file.relative_to(root).as_posix()
        text = ts_file.read_text(encoding="utf-8", errors="replace")
        for pat, msg in forbidden_patterns:
            if pat.search(text):
                errors.append(f"{rel}: {msg}")
        if re.search(r"letterSpacing\s*:\s*(?!0(?:\b|\s|,|}))[-0-9.]+", text):
            warnings.append(f"{rel}: non-zero letterSpacing breaks connected Arabic shaping")
        if "<Sequence" in text and "premountFor" not in text:
            warnings.append(f"{rel}: add premountFor={{fps}} on <Sequence> loading media")
        if "scale:" in text and "interpolate(" in text and "perceptual-scale" not in text:
            warnings.append(f"{rel}: add output: 'perceptual-scale' when interpolating scale")


brand = load("brand.json")
manifest = load("assets.json")
plan = load("timeline.json")
assets = {a.get("id"): a for a in manifest.get("assets", []) if a.get("id")}

if not plan.get("scenes"):
    errors.append("timeline.json: add at least one scene")
if not plan.get("duration_seconds"):
    errors.append("timeline.json: set duration_seconds")
if brand.get("tenant_id", "").startswith("replace-"):
    errors.append("brand.json: replace tenant_id")

for key in ("primary", "secondary", "accent", "text_on_primary", "text_on_secondary"):
    if not brand.get("palette", {}).get(key):
        errors.append(f"brand.json: missing palette.{key}")

typo = brand.get("typography", {})
for key in ("display_font", "body_font"):
    rel = typo.get(key, "")
    if not rel:
        errors.append(f"brand.json: missing typography.{key}")
    elif not (root / "public" / rel).is_file():
        errors.append(f"brand.json: missing font file public/{rel}")

# Reels 9:16 legibility & Meta safe-zone checks
canvas = brand.get("canvas", {})
is_vertical_reels = canvas.get("height", 1920) > canvas.get("width", 1080)
if is_vertical_reels:
    for size_key in ("title_size_px", "kicker_size_px", "caption_size_px"):
        val = typo.get(size_key)
        if val is not None and val < 40:
            errors.append(f"brand.json: typography.{size_key} ({val}px) is below 40px Reels legibility floor")
    style_mode = str(brand.get("visual_guidance", {}).get("style", "")).lower()
    safe = brand.get("visual_guidance", {}).get("safe_area", {})
    w, h = canvas.get("width", 1080), canvas.get("height", 1920)
    if "reels_paid" in style_mode:
        if safe.get("top", 0) * h < 265:
            warnings.append("brand.json: reels_paid safe_area.top is below 270px recommended margin")
        if safe.get("bottom", 0) * h < 665:
            warnings.append("brand.json: reels_paid safe_area.bottom is below 672px recommended margin")
        if safe.get("left", 0) * w < 64 or safe.get("right", 0) * w < 64:
            warnings.append("brand.json: reels_paid safe_area side margin is below 65px")

fps = plan.get("fps", canvas.get("fps", 30))
for i, scene in enumerate(plan.get("scenes", []), 1):
    prefix = f"scene {i} ({scene.get('id', '?')})"
    duration = scene.get("duration_frames")
    if duration is None and scene.get("duration_seconds"):
        duration = round(float(scene["duration_seconds"]) * fps)
    if not isinstance(duration, int) or duration <= 0:
        errors.append(f"{prefix}: duration_frames or duration_seconds must resolve to a positive integer")
        continue
    video = scene.get("video", {})
    if video.get("asset_id") not in assets:
        errors.append(f"{prefix}: unknown video asset_id {video.get('asset_id')}")
    if video.get("playback_rate", 0) <= 0:
        errors.append(f"{prefix}: playback_rate must be positive")
    for ramp in video.get("speed_ramp", []):
        if ramp.get("start_frame", -1) < 0 or ramp.get("end_frame", 0) <= ramp.get("start_frame", 0) or ramp.get("end_frame", 0) > duration or ramp.get("playback_rate", 0) <= 0:
            errors.append(f"{prefix}: invalid speed ramp bounds/rate")
    ordered_ramps = sorted(video.get("speed_ramp", []), key=lambda item: item.get("start_frame", 0))
    for before, after in zip(ordered_ramps, ordered_ramps[1:]):
        if after.get("start_frame", 0) < before.get("end_frame", 0):
            errors.append(f"{prefix}: speed ramps overlap")
    title = scene.get("title", {})
    if title.get("start_frame", -1) < 0 or title.get("enter_frames", 0) <= 0 or title.get("exit_frame", duration) > duration:
        errors.append(f"{prefix}: invalid title timing")
    if i == 1 and title.get("start_frame", 0) > 0:
        warnings.append(f"{prefix}: first-scene hook title starts at frame {title['start_frame']}; recommend 0 for Reels")
    for cue in scene.get("audio_cues", []):
        if cue.get("asset_id") not in assets:
            errors.append(f"{prefix}: unknown audio asset_id {cue.get('asset_id')}")
        if cue.get("start_frame", -1) < 0 or cue.get("start_frame", 0) + cue.get("duration_frames", 0) > duration:
            errors.append(f"{prefix}: audio cue falls outside scene")
    for overlay in scene.get("overlays", []):
        if overlay.get("asset_id") not in assets:
            errors.append(f"{prefix}: unknown overlay asset_id {overlay.get('asset_id')}")
        if overlay.get("start_frame", -1) < 0 or overlay.get("end_frame", 0) <= overlay.get("start_frame", 0) or overlay.get("end_frame", 0) > duration:
            errors.append(f"{prefix}: invalid overlay timing")

scenes = plan.get("scenes", [])
total_frames = sum(
    int(s.get("duration_frames") or round(float(s.get("duration_seconds", 0)) * fps))
    for s in scenes
)
if fps > 0 and plan.get("duration_seconds"):
    # Allow TransitionSeries overlap deductions up to sum of declared transitions
    if abs(total_frames / fps - plan["duration_seconds"]) > max(1 / fps, 1.5):
        errors.append("timeline.json: duration_seconds does not match scene frame total")

for cue in plan.get("audio", []):
    if cue.get("asset_id") not in assets:
        errors.append(f"global audio: unknown asset_id {cue.get('asset_id')}")
    if cue.get("start_frame", -1) < 0 or cue.get("duration_frames", 0) <= 0 or cue.get("start_frame", 0) + cue.get("duration_frames", 0) > total_frames:
        errors.append("global audio: invalid cue timing")
for cue in plan.get("voiceover", {}).get("cues", []):
    if cue.get("asset_id") not in assets:
        errors.append(f"voiceover: unknown audio asset_id {cue.get('asset_id')}")
    if cue.get("start_frame", -1) < 0 or cue.get("duration_frames", 0) <= 0 or cue.get("start_frame", 0) + cue.get("duration_frames", 0) > total_frames:
        errors.append("voiceover: invalid cue timing")

used_assets = {brand.get("logo", {}).get("asset_id"), "display-font", "body-font"}
for scene in scenes:
    used_assets.add(scene.get("video", {}).get("asset_id"))
    used_assets.update(cue.get("asset_id") for cue in scene.get("audio_cues", []))
    used_assets.update(item.get("asset_id") for item in scene.get("overlays", []))
used_assets.update(cue.get("asset_id") for cue in plan.get("audio", []))
if plan.get("voiceover", {}).get("enabled"):
    used_assets.update(cue.get("asset_id") for cue in plan.get("voiceover", {}).get("cues", []))
for asset in manifest.get("assets", []):
    rel = asset.get("path", "")
    if not rel:
        errors.append(f"asset {asset.get('id', '?')}: missing path")
        continue
    path = (root / "public" / rel).resolve()
    if not path.is_relative_to((root / "public").resolve()):
        errors.append(f"asset {asset.get('id', '?')}: path must stay inside public/")
        continue
    if not path.is_file() and (asset.get("required", False) or asset.get("id") in used_assets):
        errors.append(f"asset {asset.get('id', '?')}: missing file public/{rel}")
    if not asset.get("license"):
        errors.append(f"asset {asset.get('id', '?')}: add license/permission note")

lint_motion_sources(root / "src")

if errors:
    print("Project validation failed:")
    print("\n".join(f"- {e}" for e in errors))
    if warnings:
        print("Warnings:")
        print("\n".join(f"! {w}" for w in warnings))
    sys.exit(1)

if warnings:
    print("Warnings:")
    print("\n".join(f"! {w}" for w in warnings))
print(f"Project structure valid: {len(scenes)} scenes, {total_frames} frames at {fps} fps. Asset paths & motion rules checked.")
