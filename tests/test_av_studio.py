"""Unit & integration tests for Native AudioStudioService, VideoStudioService, and Provider Routers."""

from __future__ import annotations

import json
from pathlib import Path

from fastapi import FastAPI
from fastapi.testclient import TestClient
from web.htmx.common import UI_CSRF_TOKEN
from web.htmx_routes import create_htmx_router

from agent_marketer.core.context import WorkspaceContext
from agent_marketer.core.safety import SafetyManager
from agent_marketer.modules.audio_studio import AudioStudioService
from agent_marketer.modules.av_providers import ExternalAudioFileProvider, VideoProviderRouter, VoiceProviderRouter
from agent_marketer.modules.video_studio import VideoStudioService


def test_voice_and_video_provider_routers(tmp_path: Path) -> None:
    vr = VoiceProviderRouter()
    names = {p["name"] for p in vr.list_providers()}
    assert {"edge_tts", "gemini_tts", "openai_tts", "external_file"} <= names

    vidr = VideoProviderRouter()
    vnames = {p["name"] for p in vidr.list_providers()}
    assert {"local_footage", "google_flow", "gemini_veo", "custom_http"} <= vnames

    sample_wav = tmp_path / "sample.wav"
    sample_wav.write_bytes(b"RIFFTEST")
    out_wav = tmp_path / "out.wav"
    res = ExternalAudioFileProvider().synthesize("hello", dialect="ar-EG", voice=str(sample_wav), out_path=out_wav)
    assert res.audio_path.is_file()


def test_audio_script_budget_and_sfx_and_3layer_master(tmp_path: Path) -> None:
    ctx = WorkspaceContext(workspace_dir=tmp_path, mode="approval_gated", approval_hook=lambda _a: True)
    audio = AudioStudioService(safety=SafetyManager(ctx))

    spec = audio.build_script_spec(
        hook="عرض جديد ومميز النهارده لعملائنا في كل مكان",
        body="تقدر تطلب الآن من خلال موقعنا الإلكتروني وتستفيد بخصم فوري على كل المنتجات المختارة طوال اليوم بدون أي شروط إضافية",
        cta="اطلب دلوقتي من الرابط",
        duration_sec=15,
        dialect="ar-EG",
    )
    assert spec["budget_ok"] is True
    assert 28 <= spec["word_count"] <= 42

    whoosh = audio.synthesize_sfx("whoosh", tmp_path / "whoosh.wav")
    pop = audio.synthesize_sfx("pop", tmp_path / "pop.wav")
    assert whoosh.is_file() and whoosh.stat().st_size > 1000
    assert pop.is_file() and pop.stat().st_size > 500

    # Use synthesized ding as mock VO input to test full 3-layer sidechaincompress + loudnorm pipeline
    vo_mock = audio.synthesize_sfx("ding", tmp_path / "vo_mock.wav")
    master = audio.master_three_layer_audio(
        vo_wav=vo_mock,
        out_audio=tmp_path / "master.wav",
        duration_sec=3.0,
        sfx_events=[{"kind": "whoosh", "at_sec": 0.2}, {"kind": "pop", "at_sec": 1.2}],
        target_lufs=-14.0,
    )
    assert Path(master["master_audio"]).is_file()
    assert master["sfx_count"] == 2


def test_video_studio_gate1_brief_and_htmx_studio_route(tmp_path: Path, monkeypatch) -> None:
    monkeypatch.setenv("TOKEN_ENCRYPTION_KEY", "test-key")
    ctx = WorkspaceContext(workspace_dir=tmp_path, mode="approval_gated", approval_hook=lambda _a: True)
    safety = SafetyManager(ctx)
    vs = VideoStudioService(ctx, safety)

    proj_dir = tmp_path / "proj_01"
    proj = vs.create_project_brief(
        {
            "project_name": "generic_promo",
            "playbook": "social_reels_energetic",
            "script": {"hook": "عرض حصري", "body": "تفاصيل العرض", "cta": "اطلب الآن"},
            "beats": [{"start": 0, "end": 4, "badge": "عرض", "title": "عنوان", "subtitle": "تفاصيل"}],
        },
        proj_dir,
    )
    assert proj["dimensions"] == {"width": 1080, "height": 1920, "fps": 30}
    assert (proj_dir / "project.json").is_file()

    app = FastAPI()
    app.include_router(create_htmx_router(tmp_path))
    tc = TestClient(app)

    res = tc.get("/ui/partials/studio")
    assert res.status_code == 200
    assert "Google Flow" in res.text

    post_res = tc.post(
        "/ui/actions/studio-brief",
        headers={"X-CSRF-Token": UI_CSRF_TOKEN},
        data={"project_name": "ui_proj_1", "playbook": "b2b_explainer", "hook": "H", "body": "B", "cta": "C"},
    )
    assert post_res.status_code == 200
    assert "b2b_explainer" in post_res.text


def test_gemini_veo_and_custom_http_providers_mocked(tmp_path: Path, monkeypatch) -> None:
    import base64
    from unittest.mock import patch

    import pytest

    from agent_marketer.modules import av_providers

    # GeminiVeoProvider refuses silent text-only fallback when source_media does not exist
    veo = av_providers.GeminiVeoProvider(api_key="test-gem-key", poll_interval_sec=0.0, max_polls=3)
    with pytest.raises(FileNotFoundError, match="Refusing silent text-only fallback"):
        veo.produce_clip("hero shot", duration_sec=5, aspect_ratio="9:16", out_path=tmp_path / "v.mp4", source_media=tmp_path / "missing.jpg")

    fake_mp4 = b"\x00\x00\x00\x18ftypmp42"
    img = tmp_path / "ref.jpg"
    img.write_bytes(b"JPEGBYTES")
    with (
        patch.object(av_providers, "_http_post_json", return_value=(json.dumps({"name": "operations/op-1"}).encode(), {"content-type": "application/json"})),
        patch.object(
            av_providers,
            "_http_get_bytes",
            side_effect=[
                json.dumps({"done": True, "response": {"generateVideoResponse": {"generatedSamples": [{"video": {"uri": "https://example.test/vid.mp4"}}]}}}).encode(),
                fake_mp4,
            ],
        ),
    ):
        res = veo.produce_clip("slow push in", duration_sec=5, aspect_ratio="9:16", out_path=tmp_path / "veo.mp4", source_media=img)
    assert res.provider == "gemini_veo"
    assert res.clip_path.read_bytes() == fake_mp4

    # CustomHttpVideoProvider supports JSON video_base64 and raw video/* responses
    custom = av_providers.CustomHttpVideoProvider(endpoint="https://video.example.test/gen", api_key="tok-123")
    b64_payload = json.dumps({"video_base64": base64.b64encode(fake_mp4).decode()}).encode()
    with patch.object(av_providers, "_http_post_json", return_value=(b64_payload, {"content-type": "application/json"})):
        r1 = custom.produce_clip("product spin", duration_sec=4, aspect_ratio="1:1", out_path=tmp_path / "c1.mp4")
    assert r1.clip_path.read_bytes() == fake_mp4

    with patch.object(av_providers, "_http_post_json", return_value=(fake_mp4, {"content-type": "video/mp4"})):
        r2 = custom.produce_clip("product spin", duration_sec=4, aspect_ratio="1:1", out_path=tmp_path / "c2.mp4")
    assert r2.clip_path.read_bytes() == fake_mp4

    # VoiceProviderRouter respects VOICE_PROVIDER_ORDER
    monkeypatch.setenv("VOICE_PROVIDER_ORDER", "external_file,edge_tts")
    assert VoiceProviderRouter().resolve("auto").name == "external_file"


def test_audio_auto_duration_cleanup_and_structured_script(tmp_path: Path) -> None:
    from types import SimpleNamespace

    from agent_marketer.modules.audio_studio import probe_audio_duration

    class _MockAI:
        def generate_structured(self, **_kwargs):
            return SimpleNamespace(provider="mock", model="m1"), SimpleNamespace(
                hook="هوك قوي جدا يبدأ العرض",
                body="محتوى سريع وواضح يوضح القيمة والميزة التنافسية للعميل بطريقة مباشرة",
                cta="اطلب الآن من الرابط",
            )

    ctx = WorkspaceContext(workspace_dir=tmp_path, mode="approval_gated", approval_hook=lambda _a: True)
    audio = AudioStudioService(safety=SafetyManager(ctx), ai_engine=_MockAI())
    draft = audio.generate_vo_script({"offer": "خصم 20%", "duration_sec": 15, "dialect": "ar-EG"})
    assert draft["hook"] == "هوك قوي جدا يبدأ العرض"
    assert draft["word_count"] > 10

    vo_mock = audio.synthesize_sfx("ding", tmp_path / "vo_auto.wav")
    dur = probe_audio_duration(vo_mock)
    assert 0.5 <= dur <= 1.2

    out_master = tmp_path / "master_auto.wav"
    res = audio.master_three_layer_audio(vo_wav=vo_mock, out_audio=out_master, duration_sec=None)
    assert out_master.is_file()
    assert res["duration_sec"] >= dur
    assert res["bgm_source"] == "synthesized_bed"
    assert not (tmp_path / "_audio_tmp").exists()
