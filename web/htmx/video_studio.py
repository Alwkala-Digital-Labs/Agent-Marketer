"""Alwkala Video Studio HTMX routes (environment readiness & shot-list validator)."""

from __future__ import annotations

import json
from pathlib import Path

from fastapi import APIRouter, Form, Header
from fastapi.responses import HTMLResponse

from agent_marketer.core.context import WorkspaceContext
from agent_marketer.runtime import MarketingRuntime
from web.htmx.common import ICON_ALERT, ICON_CHART, ICON_DOC, ICON_WALLET, bdi, esc, kpi_card, require_csrf

_SAMPLE_SHOTS_CSV = """id,duration,type,method,assets,description,vo,status
S01,3,gen,Kling,,Close-up product hero shot under studio lighting,اكتشف التجربة الجديدة اليوم,ready
S02,4,edit,FFmpeg,,Dynamic text overlay and brand CTA,ابدأ الآن بخطوات بسيطة,ready"""


def _render_env_cards(env_report: dict) -> str:
    kpis = (
        kpi_card("FFmpeg", "جاهز" if env_report.get("ffmpeg") else "غير متاح", ICON_WALLET)
        + kpi_card("FFprobe", "جاهز" if env_report.get("ffprobe") else "غير متاح", ICON_CHART)
        + kpi_card("Node.js", "جاهز" if env_report.get("node") else "غير متاح", ICON_DOC)
        + kpi_card("الخطوط العربية", len((env_report.get("bundled_assets") or {}).get("fonts") or []), ICON_ALERT)
    )
    pkgs = env_report.get("packages") or {}
    pkg_badges = " ".join(
        f"<span class='qhr-badge {'qhr-ok' if ok else 'qhr-warn'}'>{esc(name)}</span>"
        for name, ok in pkgs.items()
    )
    hints = env_report.get("install_hints") or []
    hints_html = (
        "".join(f"<li style='font-size:12px;color:var(--qhr-muted);'>{bdi(h)}</li>" for h in hints)
        if hints
        else "<li style='font-size:12px;color:var(--qhr-ok);'>جميع المتطلبات الأساسية جاهزة للتشغيل.</li>"
    )
    remotion = env_report.get("remotion") or {}
    rem_badge = (
        f"<span class='qhr-badge qhr-ok'>Remotion {bdi(remotion.get('version', ''))}</span>"
        if remotion.get("available")
        else "<span class='qhr-badge qhr-muted'>Remotion غير مفحوص</span>"
    )
    return (
        f"<div class='qhr-kpi-grid'>{kpis}</div>"
        "<div class='qhr-card' style='margin-block-end:12px;'>"
        "<div class='qhr-toolbar'><strong>الحزم الاختيارية للذكاء الاصطناعي والترجمة</strong>"
        f"<div class='qhr-actions'>{rem_badge}<span class='qhr-badge {'qhr-ok' if env_report.get('ready_for_render') else 'qhr-warn'}'>"
        f"{'جاهز للتصيير' if env_report.get('ready_for_render') else 'يحتاج FFmpeg'}</span></div></div>"
        f"<div style='display:flex;flex-wrap:wrap;gap:6px;margin-block:8px;'>{pkg_badges}</div>"
        f"<ul style='margin:0;padding-inline-start:18px;'>{hints_html}</ul>"
        "</div>"
    )


def register_video_studio_routes(router: APIRouter, workspace: Path) -> None:
    @router.get("/partials/video-studio", response_class=HTMLResponse)
    def partial_video_studio() -> HTMLResponse:
        rt = MarketingRuntime(WorkspaceContext(workspace_dir=workspace, mode="read_only"))
        try:
            env_report = rt.video.check_env()
            env_html = _render_env_cards(env_report)
        except Exception as exc:  # noqa: BLE001
            env_html = f"<div class='qhr-card'><span class='qhr-badge qhr-warn'>خطأ: {esc(exc)}</span></div>"

        return HTMLResponse(
            "<div class='qhr-hero'><div><h1>استوديو الفيديو</h1>"
            "<p>تحضير البريف · القصة المصورة · فحص قائمة اللقطات · <bdi dir='ltr'>FFmpeg / HyperFrames</bdi></p></div></div>"
            f"{env_html}"
            "<div class='qhr-card'>"
            "<div class='qhr-toolbar'><strong>فاحص قائمة اللقطات (<bdi dir='ltr'>Shot List CSV</bdi>)</strong>"
            "<span class='qhr-card-lbl'>تحقق حتمي من المدد، سرعة التعليق الصوتي، وأصول الاستمرارية</span></div>"
            "<form hx-post='/ui/partials/video-studio/check-shots' hx-target='#video-shots-result' hx-indicator='#global-spin'>"
            "<label class='qhr-card-lbl' for='video-csv-text'>محتوى CSV</label>"
            f"<textarea id='video-csv-text' name='csv_text' class='qhr-input' rows='5' style='width:100%;font-family:monospace;direction:ltr;margin-block:6px;'>{esc(_SAMPLE_SHOTS_CSV)}</textarea>"
            "<div class='qhr-actions' style='margin-block:8px;'>"
            "<input class='qhr-input' type='number' step='0.5' name='target' placeholder='المدة المستهدفة (ث)' style='max-width:180px;'>"
            "<input class='qhr-input' type='number' step='0.5' name='wps' value='2.5' placeholder='كلمات/ثانية' style='max-width:150px;'>"
            "<button class='qhr-btn' type='submit' hx-disabled-elt='this'>فحص اللقطات</button>"
            "</div>"
            "</form>"
            "<div id='video-shots-result'></div>"
            "</div>"
            "<div class='qhr-card' style='margin-block-start:12px;'>"
            "<div class='qhr-toolbar'><strong>فاحص خطة المونتاج (<bdi dir='ltr'>plan.json / plan.yaml</bdi>)</strong>"
            "<span class='qhr-card-lbl'>تحقق من مسارات الملفات وحدود المقاطع داخل مساحة العمل قبل التصيير</span></div>"
            "<form hx-post='/ui/partials/video-studio/validate-plan' hx-target='#video-plan-result' hx-indicator='#global-spin' class='qhr-actions'>"
            "<input class='qhr-input' type='text' name='plan_file' placeholder='video/plan.json' style='flex:1;direction:ltr;' required>"
            "<button class='qhr-btn' type='submit' hx-disabled-elt='this'>فحص الخطة</button>"
            "</form>"
            "<div id='video-plan-result'></div>"
            "</div>"
        )

    @router.post("/partials/video-studio/check-shots", response_class=HTMLResponse)
    def partial_video_check_shots(
        csv_text: str = Form(default=""),
        target: str = Form(default=""),
        wps: str = Form(default="2.5"),
        x_csrf_token: str | None = Header(default=None),
    ) -> HTMLResponse:
        require_csrf(x_csrf_token)
        rt = MarketingRuntime(WorkspaceContext(workspace_dir=workspace, mode="read_only"))
        try:
            target_val = float(target) if target.strip() else None
            wps_val = float(wps) if wps.strip() else 2.5
            res = rt.video.validate_shots(csv_text=csv_text, target=target_val, wps=wps_val)
            badge = "<span class='qhr-badge qhr-ok'>سليم</span>" if res["valid"] else "<span class='qhr-badge qhr-warn'>يحتاج مراجعة</span>"
            probs_html = (
                "".join(f"<li>{bdi(p)}</li>" for p in res["problems"])
                if res["problems"]
                else "<li>لا توجد ملاحظات أو أخطاء في قائمة اللقطات.</li>"
            )
            return HTMLResponse(
                "<div class='qhr-card' style='margin-block-start:10px;'>"
                f"<div class='qhr-toolbar'><strong>النتيجة: {res['shot_count']} لقطات · {res['total_duration_sec']} ثانية</strong>{badge}</div>"
                f"<ul style='margin:6px 0 0;padding-inline-start:18px;font-size:12px;'>{probs_html}</ul>"
                f"<details style='margin-block-start:8px;'><summary style='cursor:pointer;font-size:12px;'>عرض JSON</summary>"
                f"<pre>{esc(json.dumps(res, ensure_ascii=False, indent=2))}</pre></details>"
                "</div>"
            )
        except Exception as exc:  # noqa: BLE001
            return HTMLResponse(
                f"<div class='qhr-card' style='margin-block-start:10px;'><span class='qhr-badge qhr-warn'>خطأ: {esc(exc)}</span></div>"
            )

    @router.post("/partials/video-studio/validate-plan", response_class=HTMLResponse)
    def partial_video_validate_plan(
        plan_file: str = Form(default=""),
        x_csrf_token: str | None = Header(default=None),
    ) -> HTMLResponse:
        require_csrf(x_csrf_token)
        rt = MarketingRuntime(WorkspaceContext(workspace_dir=workspace, mode="read_only"))
        try:
            res = rt.video.validate_plan(plan_file.strip())
            badge = "<span class='qhr-badge qhr-ok'>سليم</span>" if res["valid"] else "<span class='qhr-badge qhr-warn'>يحتاج مراجعة</span>"
            issues = res.get("issues") or []
            issues_html = (
                "".join(f"<li>{bdi(issue)}</li>" for issue in issues)
                if issues
                else "<li>خطة المونتاج صالحة وجاهزة للتصيير.</li>"
            )
            return HTMLResponse(
                "<div class='qhr-card' style='margin-block-start:10px;'>"
                f"<div class='qhr-toolbar'><strong>المقاطع: {res['segment_count']}</strong>{badge}</div>"
                f"<ul style='margin:6px 0 0;padding-inline-start:18px;font-size:12px;'>{issues_html}</ul>"
                "</div>"
            )
        except Exception as exc:  # noqa: BLE001
            return HTMLResponse(
                f"<div class='qhr-card' style='margin-block-start:10px;'><span class='qhr-badge qhr-warn'>خطأ: {esc(exc)}</span></div>"
            )
