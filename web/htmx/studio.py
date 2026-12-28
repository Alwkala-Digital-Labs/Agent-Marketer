"""HTMX Native Audio & Motion Video Studio routes (Track 4: OpenMontage + VO Engine)."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from fastapi import APIRouter, Form, Header
from fastapi.responses import HTMLResponse

from agent_marketer.core.context import WorkspaceContext
from agent_marketer.core.safety import SafetyManager
from agent_marketer.modules.audio_studio import AudioStudioService
from agent_marketer.modules.av_providers import VideoProviderRouter, VoiceProviderRouter
from agent_marketer.modules.video_studio import VideoStudioService
from web.htmx.common import ICON_CHART, ICON_DOC, esc, require_csrf, select_options


def _render_studio_box(title: str, payload: dict[str, Any], ok: bool = True) -> str:
    tone = "qhr-ok" if ok else "qhr-bad"
    pretty = json.dumps(payload, ensure_ascii=False, indent=2)
    return (
        f"<div class='qhr-card' style='margin-top:10px;'>"
        f"<div class='qhr-toolbar'><strong>{esc(title)}</strong><span class='qhr-badge {tone}'>{'ناجح' if ok else 'خطأ'}</span></div>"
        f"<pre dir='ltr' style='margin-top:8px;padding:10px;border-radius:8px;background:var(--qhr-surface-2,#0f172a);color:#e2e8f0;overflow:auto;max-height:240px;font-size:11.5px;'>{esc(pretty)}</pre>"
        f"</div>"
    )


def register_studio_routes(router: APIRouter, workspace: Path) -> None:
    @router.get("/partials/studio", response_class=HTMLResponse)
    def partial_studio() -> HTMLResponse:
        ctx = WorkspaceContext(workspace_dir=workspace.resolve(), mode="read_only")
        safety = SafetyManager(ctx)
        vs = VideoStudioService(ctx, safety)
        playbooks = vs.list_playbooks()
        pb_opts = tuple((k, str(v.get("label", k))) for k, v in playbooks.items()) or (("social_reels_energetic", "Social Reels (9:16)"),)
        voice_opts = tuple((p["name"], f"{p['name']} ({'متاح' if p['available'] else 'غير مهيأ'})") for p in VoiceProviderRouter().list_providers())
        video_opts = tuple((p["name"], f"{p['name']} ({'متاح' if p['available'] else 'يتطلب ربط'})") for p in VideoProviderRouter().list_providers())

        return HTMLResponse(
            "<div class='qhr-hero'><div><h1>الاستوديو</h1><p>إنتاج الصوت والموشن جرافيكس عبر 4 بوابات اعتماد</p></div>"
            "<span class='qhr-badge qhr-ok'>متعدد المزودين</span></div>"
            "<div class='qhr-dash-grid'>"
            "<div class='qhr-card'>"
            f"<div class='qhr-toolbar'><strong>بوابة 1: الفكرة والسكربت</strong>{ICON_DOC}</div>"
            "<form hx-post='/ui/actions/studio-brief' hx-target='#studio-brief-result' hx-indicator='#global-spin' style='display:grid;gap:8px;margin-top:8px;'>"
            "<label>اسم المشروع<input class='qhr-input' name='project_name' placeholder='promo_campaign_01' dir='ltr' required></label>"
            f"<label>القالب<select class='qhr-input' name='playbook'>{select_options(pb_opts, pb_opts[0][0])}</select></label>"
            "<div style='display:grid;grid-template-columns:1fr 1fr;gap:8px;'>"
            f"<label>مزود الصوت<select class='qhr-input' name='voice_provider'>{select_options(voice_opts, 'auto')}</select></label>"
            f"<label>مزود الفيديو<select class='qhr-input' name='video_provider'>{select_options(video_opts, 'local_footage')}</select></label>"
            "</div>"
            "<label>السكربت (Hook / Body / CTA)<textarea class='qhr-input' name='hook' rows='2' placeholder='الهوك...'></textarea></label>"
            "<textarea class='qhr-input' name='body' rows='2' placeholder='المحتوى...'></textarea>"
            "<input class='qhr-input' name='cta' placeholder='الدعوة للإجراء (CTA)...'>"
            "<div class='qhr-actions'>"
            "<button class='qhr-btn qhr-btn-ok' type='submit'>حفظ</button>"
            "</div></form><div id='studio-brief-result'></div></div>"
            "<div class='qhr-card'>"
            f"<div class='qhr-toolbar'><strong>المزودون المتاحون</strong>{ICON_CHART}</div>"
            "<p style='margin-top:8px;'>يدعم النظام التبديل بين <bdi dir='ltr'>Local Footage</bdi> و<bdi dir='ltr'>Google Flow</bdi> و<bdi dir='ltr'>Gemini Veo/TTS</bdi> و<bdi dir='ltr'>OpenAI</bdi> و<bdi dir='ltr'>edge-tts</bdi> مع مونتاج صوتي <bdi dir='ltr'>-14 LUFS</bdi> وموشن <bdi dir='ltr'>RGBA</bdi>.</p>"
            "</div></div>"
        )

    @router.post("/actions/studio-brief", response_class=HTMLResponse)
    def action_studio_brief(
        project_name: str = Form(...),
        playbook: str = Form(default="social_reels_energetic"),
        voice_provider: str = Form(default="auto"),
        video_provider: str = Form(default="local_footage"),
        hook: str = Form(default=""),
        body: str = Form(default=""),
        cta: str = Form(default=""),
        x_csrf_token: str | None = Header(default=None),
    ) -> HTMLResponse:
        require_csrf(x_csrf_token)
        try:
            ctx = WorkspaceContext(workspace_dir=workspace.resolve(), mode="approval_gated", approval_hook=lambda _a: True)
            safety = SafetyManager(ctx)
            audio = AudioStudioService(safety=safety)
            vs = VideoStudioService(ctx, safety, audio=audio)
            proj_dir = safety.validate_workspace_path(f"studio_projects/{project_name.strip()}")
            out = vs.create_project_brief(
                {
                    "project_name": project_name.strip(),
                    "playbook": playbook,
                    "voice_provider": voice_provider,
                    "video_provider": video_provider,
                    "script": {"hook": hook, "body": body, "cta": cta},
                },
                proj_dir,
            )
            return HTMLResponse(_render_studio_box("تم حفظ المشروع (بوابة 1)", out, ok=True))
        except Exception as exc:
            return HTMLResponse(_render_studio_box("خطأ في المشروع", {"error": str(exc)}, ok=False), status_code=400)
