"""Integration tests for alwkala-video-studio across SkillsRegistry, MarketingRuntime, CLI, HTTP, MCP, and HTMX."""
from __future__ import annotations

import json
import sys
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT / "src") not in sys.path:
    sys.path.insert(0, str(ROOT / "src"))

from agent_marketer import MarketingRuntime, SafetyViolationError, WorkspaceContext, cli  # noqa: E402
from agent_marketer.adapters.http_sidecar import create_sidecar_app  # noqa: E402
from agent_marketer.adapters.mcp_server import build_mcp_dispatcher  # noqa: E402


def test_video_studio_skill_discovery_and_intent(tmp_path: Path) -> None:
    runtime = MarketingRuntime.from_path(tmp_path, skills_dir=ROOT / ".agents" / "skills")
    skills = runtime.skills.list_skills()
    video_skill = next(item for item in skills if item["slug"] == "alwkala-video-studio")
    assert video_skill["safety_tier"] == "local"
    assert "video.validate_shots" in video_skill["runtime_actions"]
    assert "video.remotion_render" in video_skill["runtime_actions"]
    assert len(video_skill["commands"]) >= 5

    rem_skill = next(item for item in skills if item["slug"] == "remotion-brand-video-studio")
    assert "video.remotion_init" in rem_skill["runtime_actions"]

    resolved = runtime.skills.resolve_intent("video brief storyboard shot list")
    assert any(m["slug"] == "alwkala-video-studio" for m in resolved["matches"])
    assert "video.check_env" in resolved["recommended_actions"]

    doctor_report = runtime.doctor(project_root=tmp_path)
    assert doctor_report["video_studio"]["skill_present"] is True


def test_video_studio_service_and_path_containment(tmp_path: Path) -> None:
    runtime = MarketingRuntime.from_path(tmp_path, skills_dir=ROOT / ".agents" / "skills")

    env_report = runtime.video.check_env(with_hyperframes=False)
    assert env_report["read_only"] is True
    assert "ready_for_render" in env_report
    assert "Cairo-Bold.ttf" in env_report["bundled_assets"]["fonts"]

    csv_path = tmp_path / "shots.csv"
    csv_path.write_text("id,duration,type,method,assets,vo\nS01,4,gen,Kling,,مرحبا بكم\n", encoding="utf-8")
    ok_res = runtime.video.validate_shots("shots.csv", target=4.0)
    assert ok_res["valid"] is True
    assert ok_res["shot_count"] == 1

    inline_bad = runtime.video.validate_shots(csv_text="id,duration,type,method,assets,vo\nS01,2,gen,,,واحد اثنان ثلاثة اربعة خمسة ستة سبعة\n")
    assert inline_bad["valid"] is False
    assert any("no method" in p for p in inline_bad["problems"])

    with pytest.raises(SafetyViolationError):
        runtime.video.validate_shots(tmp_path.parent / "outside.csv")

    src_video = tmp_path / "clip.mp4"
    src_video.write_bytes(b"")
    plan_file = tmp_path / "plan.json"
    plan_file.write_text(
        json.dumps({"source": "clip.mp4", "segments": [{"start": 0.0, "end": 2.0, "layout": "full"}]}),
        encoding="utf-8",
    )
    plan_ok = runtime.video.validate_plan("plan.json")
    assert plan_ok["valid"] is True
    assert plan_ok["segment_count"] == 1
    assert plan_ok["issues"] == []

    bad_seg_plan = tmp_path / "bad_seg.json"
    bad_seg_plan.write_text(
        json.dumps({"source": "clip.mp4", "segments": [{"start": 0.0, "end": 0.2, "layout": "unknown"}]}),
        encoding="utf-8",
    )
    plan_bad = runtime.video.validate_plan("bad_seg.json")
    assert plan_bad["valid"] is False
    assert len(plan_bad["issues"]) >= 2

    escaped_plan = tmp_path / "bad_plan.json"
    escaped_plan.write_text(json.dumps({"source": "../outside.mp4", "segments": []}), encoding="utf-8")
    with pytest.raises(SafetyViolationError):
        runtime.video.validate_plan("bad_plan.json")

    dry_render = runtime.video.render_plan("plan.json", "out/final.mp4", dry_run=True)
    assert dry_render["dry_run"] is True
    assert dry_render["rendered"] is False
    assert dry_render["valid"] is True

    with pytest.raises(SafetyViolationError):
        runtime.video.render_plan("plan.json", "../escape.mp4", dry_run=True)

    # Ensure video_engine.die() (SystemExit) is converted to RuntimeError rather than crashing hosts.
    video_engine = runtime.video._load_script("video_engine")
    with pytest.MonkeyPatch.context() as mp:
        mp.setattr(video_engine, "probe", lambda _p: video_engine.die("simulated ffprobe failure"))
        env_utils = runtime.video._load_script("env_utils")
        mp.setattr(env_utils, "resolve_tool", lambda _t: "ffprobe")
        with pytest.raises(RuntimeError, match="simulated ffprobe failure"):
            runtime.video.probe_media("clip.mp4")


def test_video_studio_cli_http_mcp_and_htmx(tmp_path: Path, capsys: pytest.CaptureFixture[str], monkeypatch: pytest.MonkeyPatch) -> None:
    csv_path = tmp_path / "shots.csv"
    csv_path.write_text("id,duration,type,method,assets,vo\nS01,3,gen,Veo,,أهلا بكم\n", encoding="utf-8")

    rc = cli.main(["--workspace", str(tmp_path), "video", "check-shots", "shots.csv"])
    assert rc == 0
    cli_out = json.loads(capsys.readouterr().out)
    assert cli_out["ok"] is True
    assert cli_out["data"]["valid"] is True

    ctx = WorkspaceContext(workspace_dir=tmp_path, skills_dir=ROOT / ".agents" / "skills")
    app = create_sidecar_app(ctx, api_token="video-token")
    client = TestClient(app)
    headers = {"Authorization": "Bearer video-token"}

    assert client.get("/v1/video/env", headers=headers).json()["ok"] is True
    shots_resp = client.post("/v1/video/check-shots", headers=headers, json={"csv_file": "shots.csv"})
    assert shots_resp.status_code == 200
    assert shots_resp.json()["data"]["valid"] is True

    mcp_tools = build_mcp_dispatcher(ctx)
    assert mcp_tools["video_check_env"]()["ok"] is True
    assert mcp_tools["video_validate_shots"](csv_file="shots.csv")["data"]["valid"] is True
    assert "video_probe_media" in mcp_tools

    (tmp_path / "clip.mp4").write_bytes(b"")
    (tmp_path / "plan.json").write_text(
        json.dumps({"source": "clip.mp4", "segments": [{"start": 0.0, "end": 2.0, "layout": "full"}]}),
        encoding="utf-8",
    )
    render_resp = client.post(
        "/v1/video/render",
        headers=headers,
        json={"plan_file": "plan.json", "output_file": "out.mp4", "dry_run": True},
    )
    assert render_resp.status_code == 200
    assert render_resp.json()["data"]["dry_run"] is True
    assert mcp_tools["video_validate_plan"](plan_file="plan.json")["data"]["valid"] is True

    rc_render = cli.main(["--workspace", str(tmp_path), "video", "render", "plan.json", "-o", "out.mp4", "--dry-run"])
    assert rc_render == 0
    render_cli_out = json.loads(capsys.readouterr().out)
    assert render_cli_out["ok"] is True
    assert render_cli_out["data"]["valid"] is True

    monkeypatch.delenv("AGENT_MARKETER_UI_TOKEN", raising=False)
    from web.app import app as web_app
    from web.htmx.common import UI_CSRF_TOKEN

    ui_client = TestClient(web_app)
    ui_get = ui_client.get("/ui/partials/video-studio")
    assert ui_get.status_code == 200
    assert "استوديو الفيديو" in ui_get.text

    bad_post = ui_client.post("/ui/partials/video-studio/check-shots", data={"csv_text": "id,duration,type\nS01,3,edit\n"})
    assert bad_post.status_code == 403

    ok_post = ui_client.post(
        "/ui/partials/video-studio/check-shots",
        headers={"X-CSRF-Token": UI_CSRF_TOKEN},
        data={"csv_text": "id,duration,type,method,assets,vo\nS01,3,edit,,,مرحبا\n"},
    )
    assert ok_post.status_code == 200
    assert "سليم" in ok_post.text

    bad_plan_post = ui_client.post("/ui/partials/video-studio/validate-plan", data={"plan_file": "plan.json"})
    assert bad_plan_post.status_code == 403

    ok_plan_post = ui_client.post(
        "/ui/partials/video-studio/validate-plan",
        headers={"X-CSRF-Token": UI_CSRF_TOKEN},
        data={"plan_file": "../outside.json"},
    )
    assert ok_plan_post.status_code == 200
    assert "خطأ" in ok_plan_post.text


def test_remotion_bridge_configure_validate_and_dry_run_render(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    import shutil

    # Create a lightweight tenant project copy without linking 1.75GB node_modules
    proj_dir = tmp_path / "remotion_proj"
    shutil.copytree(ROOT / "templates" / "remotion-brand-video-boilerplate", proj_dir)

    ctx = WorkspaceContext(workspace_dir=tmp_path, skills_dir=ROOT / ".agents" / "skills")
    runtime = MarketingRuntime(ctx)

    # Fresh template intentionally fails validation until brand/assets/fonts are populated
    initial_val = runtime.video.remotion_validate_project(proj_dir)
    assert initial_val["valid"] is False
    assert len(initial_val["errors"]) >= 1

    # Populate required placeholders inside workspace via remotion_configure_project
    (proj_dir / "public" / "assets" / "fonts").mkdir(parents=True, exist_ok=True)
    (proj_dir / "public" / "assets" / "video").mkdir(parents=True, exist_ok=True)
    (proj_dir / "public" / "assets" / "brand").mkdir(parents=True, exist_ok=True)
    (proj_dir / "public" / "assets" / "audio").mkdir(parents=True, exist_ok=True)
    (proj_dir / "public" / "assets" / "images").mkdir(parents=True, exist_ok=True)
    (proj_dir / "public" / "assets" / "graphics").mkdir(parents=True, exist_ok=True)
    for rel in (
        "assets/fonts/display.woff2",
        "assets/fonts/body.woff2",
        "assets/video/hero.mp4",
        "assets/brand/logo.png",
        "assets/images/product.jpg",
        "assets/graphics/title-decoration.png",
        "assets/audio/music.mp3",
        "assets/audio/cut.wav",
    ):
        (proj_dir / "public" / rel).write_bytes(b"DATA")

    cfg_res = runtime.video.remotion_configure_project(
        proj_dir,
        brand={"tenant_id": "acme-demo", "brand_name": "Acme Demo"},
    )
    assert "brand.json" in cfg_res["updated_files"]
    assert cfg_res["validation"]["valid"] is True

    dry = runtime.video.remotion_render_project(proj_dir, output_file="out/demo.mp4", dry_run=True)
    assert dry["dry_run"] is True
    assert dry["rendered"] is False
    assert dry["valid"] is True
    assert "BrandVideo" in dry["command"]

    with pytest.raises(SafetyViolationError):
        runtime.video.remotion_render_project(proj_dir, output_file="../../escape.mp4", dry_run=True)

    # HTTP Sidecar & MCP & CLI parity
    app = create_sidecar_app(ctx, api_token="rem-tok")
    client = TestClient(app)
    headers = {"Authorization": "Bearer rem-tok"}
    http_val = client.post("/v1/video/remotion/validate", headers=headers, json={"project_dir": str(proj_dir)})
    assert http_val.status_code == 200
    assert http_val.json()["data"]["valid"] is True

    http_ren = client.post("/v1/video/remotion/render", headers=headers, json={"project_dir": str(proj_dir), "dry_run": True})
    assert http_ren.status_code == 200
    assert http_ren.json()["data"]["dry_run"] is True

    mcp_tools = build_mcp_dispatcher(ctx)
    assert mcp_tools["video_remotion_validate"](project_dir=str(proj_dir))["data"]["valid"] is True
    assert mcp_tools["video_remotion_render"](project_dir=str(proj_dir), dry_run=True)["data"]["dry_run"] is True

    rc = cli.main(["--workspace", str(tmp_path), "video", "remotion", "validate", str(proj_dir)])
    assert rc == 0
    assert json.loads(capsys.readouterr().out)["data"]["valid"] is True

    # Captions converter (leading space required by @remotion/captions)
    words_file = tmp_path / "words.json"
    words_file.write_text(
        json.dumps({"words": [{"w": "أهلاً", "start": 0.0, "end": 0.4}, {"w": "بكم", "start": 0.45, "end": 0.9}]}, ensure_ascii=False),
        encoding="utf-8",
    )
    caps = runtime.video.build_remotion_captions(words_file, output_file="captions.json")
    assert caps["count"] == 2
    assert caps["captions"][0]["text"] == "أهلاً"
    assert caps["captions"][1]["text"] == " بكم"
    assert (tmp_path / "captions.json").is_file()

    # Stills dry-run with safe-zone guide
    stills = runtime.video.remotion_render_stills(proj_dir, frames=[0, 30], show_safe_zone=True, dry_run=True)
    assert stills["dry_run"] is True
    assert len(stills["commands"]) == 2
    assert "--frame=30" in stills["commands"][1]
    assert "--props" in stills["commands"][0]

    # Static motion linter catches forbidden CSS/Math.random in Remotion src
    bad_tsx = proj_dir / "src" / "BadMotion.tsx"
    bad_tsx.write_text("export const Bad = () => { const r = Math.random(); return <img src='x' />; };\n", encoding="utf-8")
    lint_fail = runtime.video.remotion_validate_project(proj_dir)
    assert lint_fail["valid"] is False
    assert any("Math.random" in e for e in lint_fail["errors"])
    assert any("<Img>" in e for e in lint_fail["errors"])
    bad_tsx.unlink()

    # HTTP & MCP stills / captions parity
    http_stills = client.post("/v1/video/remotion/stills", headers=headers, json={"project_dir": str(proj_dir), "frames": [0], "dry_run": True})
    assert http_stills.status_code == 200
    assert http_stills.json()["data"]["dry_run"] is True
    http_caps = client.post("/v1/video/remotion/captions", headers=headers, json={"words_file": "words.json"})
    assert http_caps.status_code == 200
    assert http_caps.json()["data"]["count"] == 2
    assert mcp_tools["video_remotion_stills"](project_dir=str(proj_dir), frames=[0], dry_run=True)["data"]["dry_run"] is True
    assert mcp_tools["video_remotion_captions"](words_file="words.json")["data"]["count"] == 2
