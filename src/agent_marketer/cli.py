"""Unified CLI entrypoint (`agent-marketer`) bridging skills, runtime, HTTP, and MCP."""
from __future__ import annotations

import argparse
import json
import subprocess
from pathlib import Path
from typing import Any

from agent_marketer.core.context import WorkspaceContext
from agent_marketer.core.doctor import INSTALL_PROFILES, init_env_file, install_profile
from agent_marketer.runtime import MarketingRuntime


def _ctx_from_args(args: argparse.Namespace) -> WorkspaceContext:
    return WorkspaceContext(
        workspace_dir=Path(args.workspace),
        mode=getattr(args, "mode_safety", "read_only"),
        allow_local_urls=bool(getattr(args, "allow_local_urls", False)),
    )


def _emit_output(runtime: MarketingRuntime, data: Any, *, fmt: str = "json", ok: bool = True, error: dict[str, Any] | None = None) -> None:
    envelope = runtime.envelope(data, ok=ok, error=error)
    if fmt == "table" and ok:
        try:
            from rich.console import Console
            from rich.table import Table

            console = Console()
            if isinstance(data, list) and data and isinstance(data[0], dict):
                table = Table(show_header=True)
                keys = list(data[0].keys())[:6]
                for key in keys:
                    table.add_column(str(key))
                for row in data:
                    table.add_row(*[str(row.get(k, "")) for k in keys])
                console.print(table)
                return
            if isinstance(data, dict):
                table = Table(show_header=True)
                table.add_column("Field")
                table.add_column("Value")
                for key, val in data.items():
                    rendered = json.dumps(val, ensure_ascii=False) if isinstance(val, (dict, list)) else str(val)
                    table.add_row(str(key), rendered[:120])
                console.print(table)
                return
        except ImportError:
            pass
    print(json.dumps(envelope, ensure_ascii=False, indent=2))


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="agent-marketer", description="Agent-Marketer Runtime & Skills CLI")
    parser.add_argument("--version", action="version", version=f"%(prog)s {MarketingRuntime.VERSION}")
    parser.add_argument("--workspace", default="./data", help="Isolated workspace directory (default: ./data)")
    parser.add_argument("--format", dest="output_format", choices=("json", "table"), default="json", help="Output format")
    sub = parser.add_subparsers(dest="group", required=True)

    # skills
    skills_p = sub.add_parser("skills", help="Discover, inspect, or resolve .agents/skills")
    skills_sub = skills_p.add_subparsers(dest="action", required=True)
    skills_sub.add_parser("list", help="List available workspace skills")
    inspect_p = skills_sub.add_parser("inspect", help="Inspect a skill or load a reference file")
    inspect_p.add_argument("slug", help="Skill directory name")
    inspect_p.add_argument("--ref", help="Optional relative markdown path inside skill")
    inspect_p.add_argument("--compact", action="store_true", help="Return progressive-disclosure metadata pack without full body")
    refs_p = skills_sub.add_parser("refs", help="List available reference files for a skill")
    refs_p.add_argument("slug", help="Skill directory name")
    resolve_p = skills_sub.add_parser("resolve", help="Match intent text to skills and runtime actions")
    resolve_p.add_argument("query", help="Free-text intent query")

    # seo
    seo_p = sub.add_parser("seo", help="Run technical SEO preflight checks")
    seo_sub = seo_p.add_subparsers(dest="action", required=True)
    audit_p = seo_sub.add_parser("audit", help="Audit a URL or workspace HTML file")
    target_grp = audit_p.add_mutually_exclusive_group(required=True)
    target_grp.add_argument("--url", help="Public URL to audit")
    target_grp.add_argument("--file", help="HTML file inside workspace")
    audit_p.add_argument("--allow-local-urls", action="store_true")

    # serve
    serve_p = sub.add_parser("serve", help="Start Headless HTTP Sidecar or MCP Server")
    serve_p.add_argument("--mode", choices=["http", "mcp"], default="http")
    serve_p.add_argument("--host", default="127.0.0.1")
    serve_p.add_argument("--port", type=int, default=8765)
    serve_p.add_argument("--api-token", default=None)
    serve_p.add_argument("--allow-local-urls", action="store_true")

    # doctor & onboard
    sub.add_parser("doctor", help="Check Python, optional extras, .env, DB, and skills readiness")
    onboard_p = sub.add_parser("onboard", help="Interactive/guided first-run setup and capability tour")
    onboard_p.add_argument("--profile", choices=sorted(INSTALL_PROFILES.keys()), default="web")
    onboard_p.add_argument("--install", action="store_true", help="Install the selected pyproject.toml extras profile")
    onboard_p.add_argument("--init-env", action="store_true", help="Create .env from .env.example if missing")
    onboard_p.add_argument("--project-root", default=".", help="Repository root containing pyproject.toml / .env.example")

    # export-openapi
    openapi_p = sub.add_parser("export-openapi", help="Export OpenAPI JSON schema for any host client")
    openapi_p.add_argument("--out", default="openapi.json")

    # sync
    sync_p = sub.add_parser("sync", help="Safely sync code and skills from a local repo or GitHub URL without overwriting data/ or .env")
    sync_p.add_argument("--source", default="https://github.com/Alwkala-Digital-Labs/Agent-Marketer", help="Local path or GitHub URL of upstream Agent-Marketer")
    sync_p.add_argument("--target", default=".", help="Path to target workspace/archive repository (default: current directory)")
    sync_p.add_argument("--branch", default="main", help="Git branch to clone when --source is a URL (default: main)")
    sync_p.add_argument("--dry-run", action="store_true", help="Preview files to sync without writing changes")

    # prospects
    prospects_p = sub.add_parser("prospects", help="Query workspace B2B prospects from SQLite WAL")
    prospects_sub = prospects_p.add_subparsers(dest="action", required=True)
    pq_p = prospects_sub.add_parser("query", help="Query prospect records")
    pq_p.add_argument("--status", help="Filter by status")
    pq_p.add_argument("--country", help="Filter by country")
    pq_p.add_argument("--limit", type=int, default=100, help="Max records (1-500)")

    # reports
    reports_p = sub.add_parser("reports", help="Render QAHERA-PRINT-001 executive HTML reports")
    reports_sub = reports_p.add_subparsers(dest="action", required=True)
    rr_p = reports_sub.add_parser("render", help="Render a QAHERA A4 HTML report")
    rr_p.add_argument("--title", required=True, help="Report title")
    rr_p.add_argument("--subtitle", default="", help="Report subtitle")
    rr_p.add_argument("--lang", choices=("en", "ar"), default="en", help="Document language")
    rr_p.add_argument("--summary", default="", help="Executive summary")
    rr_p.add_argument("--out", help="Output filename inside workspace reports/")

    # audit
    audit_p = sub.add_parser("audit", help="Inspect redacted local runtime audit logs")
    audit_sub = audit_p.add_subparsers(dest="action", required=True)
    at_p = audit_sub.add_parser("tail", help="Show recent redacted audit events")
    at_p.add_argument("--limit", type=int, default=50, help="Number of recent events")
    audit_sub.add_parser("summary", help="Show aggregated runtime lifecycle summary")

    # meta
    meta_p = sub.add_parser("meta", help="Read-only Meta Marketing API diagnostics backed by TokenVault")
    meta_sub = meta_p.add_subparsers(dest="action", required=True)
    meta_sub.add_parser("status", help="List stored Meta ad accounts and expiry status")
    mp_p = meta_sub.add_parser("probe", help="Probe a Meta ad account status, currency, and spend_cap")
    mp_p.add_argument("--account", required=True, help="Meta ad account ID (act_... or numeric)")
    mi_p = meta_sub.add_parser("insights", help="Fetch read-only campaign/ad insights for an account")
    mi_p.add_argument("--account", required=True, help="Meta ad account ID (act_... or numeric)")
    mi_p.add_argument("--range", dest="date_preset", default="last_7d", help="Meta date_preset (default: last_7d)")
    mi_p.add_argument("--level", default="campaign", choices=("account", "campaign", "adset", "ad"), help="Insights level")
    ms_p = meta_sub.add_parser("sweep", help="Run a portfolio-wide health and fatigue sweep across TokenVault")
    ms_p.add_argument("--range", dest="date_preset", default="last_7d", help="Meta date_preset (default: last_7d)")
    mperm_p = meta_sub.add_parser("permissions", help="Inspect granted Graph API permissions for an account token")
    mperm_p.add_argument("--account", required=True, help="Meta ad account ID (act_... or numeric)")
    mpc_p = meta_sub.add_parser("publish-campaign", help="Create a PAUSED Meta Ads campaign from a JSON plan")
    mpc_p.add_argument("--plan", required=True, help="Path to campaign plan JSON file")
    mpc_p.add_argument("--dry-run", action="store_true", help="Validate and preview payloads without Graph API writes")
    mpc_p.add_argument("--yes", action="store_true", help="Confirm execution of state-changing Graph API writes")
    mpp_p = meta_sub.add_parser("publish-post", help="Publish or schedule an organic FB/IG post")
    mpp_p.add_argument("--account", required=True, help="Meta ad account ID (act_... or numeric)")
    mpp_p.add_argument("--kind", required=True, choices=("fb_photo", "fb_video", "fb_story", "ig_image", "ig_reel", "ig_story"))
    mpp_p.add_argument("--media", required=True, help="Local file path (FB) or public HTTPS URL (IG)")
    mpp_p.add_argument("--page-id", help="Facebook Page ID (for fb_* kinds)")
    mpp_p.add_argument("--ig-user-id", help="Instagram Business Account ID (for ig_* kinds)")
    mpp_p.add_argument("--caption", default="", help="Post caption or description")
    mpp_p.add_argument("--schedule", dest="scheduled_at", help="Optional ISO-8601 UTC/offset schedule time (10m..30d)")
    mpp_p.add_argument("--dry-run", action="store_true", help="Validate and preview without publishing")
    mpp_p.add_argument("--yes", action="store_true", help="Confirm execution of organic publish/schedule")
    mbp_p = meta_sub.add_parser("batch-publish", help="Publish or schedule a batch of organic posts from JSON")
    mbp_p.add_argument("--file", required=True, help="Path to batch JSON file")
    mbp_p.add_argument("--public-media-base-url", help="Optional public HTTPS base URL for IG local media")
    mbp_p.add_argument("--dry-run", action="store_true", help="Validate and preview without publishing")
    mbp_p.add_argument("--yes", action="store_true", help="Confirm execution of batch publish/schedule")
    mw_p = meta_sub.add_parser("watchdog", help="Evaluate spend-cap runway, CTR, and creative fatigue")
    mw_p.add_argument("--account", required=True, help="Meta ad account ID (act_... or numeric)")
    mw_p.add_argument("--range", dest="date_preset", default="last_3d", help="Meta date_preset (default: last_3d)")
    mw_p.add_argument("--max-cpa", type=float, help="Optional max cost-per-result threshold")
    mw_p.add_argument("--min-ctr", type=float, default=1.0, help="Minimum CTR%% threshold (default: 1.0)")
    mw_p.add_argument("--max-frequency", type=float, default=4.0, help="Maximum Frequency threshold (default: 4.0)")
    mr_p = meta_sub.add_parser("rules", help="Manage Meta Automated Rules (adrules_library)")
    mr_sub = mr_p.add_subparsers(dest="rules_action", required=True)
    mrl_p = mr_sub.add_parser("list", help="List Meta Automated Rules for an account")
    mrl_p.add_argument("--account", required=True, help="Meta ad account ID")
    mrs_p = mr_sub.add_parser("create-schedule", help="Create paired UNPAUSE/PAUSE schedule rules")
    mrs_p.add_argument("--account", required=True, help="Meta ad account ID")
    mrs_p.add_argument("--entities", required=True, help="Comma-separated campaign/adset/ad IDs")
    mrs_p.add_argument("--entity-type", default="CAMPAIGN", choices=("CAMPAIGN", "ADSET", "AD"))
    mrs_p.add_argument("--start", required=True, help="Daily resume time HH:MM")
    mrs_p.add_argument("--pause", required=True, help="Daily pause time HH:MM")
    mrs_p.add_argument("--days", default="0,1,2,3,4,5,6", help="Comma-separated days 0(Sun)..6(Sat)")
    mrs_p.add_argument("--prefix", default="AutoSchedule", help="Rule name prefix")
    mrs_p.add_argument("--dry-run", action="store_true", help="Preview rules without API writes")
    mrs_p.add_argument("--yes", action="store_true", help="Confirm creation of Meta Automated Rules")

    # google
    google_p = sub.add_parser("google", help="Read-only Google Ads GAQL diagnostics & Editor CSV backed by TokenVault")
    google_sub = google_p.add_subparsers(dest="action", required=True)
    google_sub.add_parser("status", help="List stored Google Ads accounts and expiry status")
    gp_p = google_sub.add_parser("probe", help="Probe a Google Ads customer currency and timezone")
    gp_p.add_argument("--account", required=True, help="Google Ads customer ID (e.g. 123-456-7890)")
    gc_p = google_sub.add_parser("campaigns", help="Fetch read-only Google Ads campaign metrics")
    gc_p.add_argument("--account", required=True, help="Google Ads customer ID")
    gc_p.add_argument("--range", dest="date_preset", default="last_7d", help="Date preset (default: last_7d)")
    gb_p = google_sub.add_parser("build", help="Generate a Google Ads Editor CSV campaign from a free-form brief via AI Engine")
    gb_p.add_argument("--brief", required=True, help="Free-form campaign description")
    gb_p.add_argument("--url", default="https://alwkala.com", help="Landing page Final URL")
    gb_p.add_argument("--out", default="", help="Optional output CSV path")

    # ai
    ai_p = sub.add_parser("ai", help="Core AI Engine diagnostics and provider health")
    ai_sub = ai_p.add_subparsers(dest="action", required=True)
    ai_sub.add_parser("health", help="Show configured AI providers and circuit-breaker state")

    # video
    video_p = sub.add_parser("video", help="Alwkala Video Studio preflight, shot-list, and edit-plan tools")
    video_sub = video_p.add_subparsers(dest="action", required=True)
    venv_p = video_sub.add_parser("env", help="Check ffmpeg, ffprobe, Node.js, Remotion, HyperFrames, and bundled fonts")
    venv_p.add_argument("--with-hyperframes", action="store_true", help="Also check HyperFrames availability via npx")
    venv_p.add_argument("--with-remotion", action="store_true", help="Also check shared Remotion runtime and versions")
    vshots_p = video_sub.add_parser("check-shots", help="Validate a workspace shot-list CSV")
    vshots_p.add_argument("csv_file", help="Workspace-relative or workspace-contained shot-list CSV")
    vshots_p.add_argument("--target", type=float, default=None, help="Target total video duration (seconds)")
    vshots_p.add_argument("--max-clip", type=float, default=None, help="Maximum generated clip length (seconds)")
    vshots_p.add_argument("--handles", type=float, default=1.0, help="Trimming handles in seconds")
    vshots_p.add_argument("--wps", type=float, default=2.5, help="Maximum voice-over words per second")
    vshots_p.add_argument("--bible", default=None, help="Optional continuity bible markdown file")
    vplan_p = video_sub.add_parser("validate-plan", help="Validate a workspace video edit plan (JSON/YAML)")
    vplan_p.add_argument("plan_file", help="Workspace-relative or workspace-contained plan file")
    vprobe_p = video_sub.add_parser("probe", help="Probe a workspace media file with ffprobe")
    vprobe_p.add_argument("media_file", help="Workspace-relative or workspace-contained media file")
    vrender_p = video_sub.add_parser("render", help="Validate and render a workspace video edit plan into an .mp4")
    vrender_p.add_argument("plan_file", help="Workspace-relative or workspace-contained plan file")
    vrender_p.add_argument("-o", "--out", required=True, help="Output .mp4 path inside workspace")
    vrender_p.add_argument("--lufs", type=float, default=None, help="Optional target loudness (LUFS)")
    vrender_p.add_argument("--dry-run", action="store_true", help="Validate plan without invoking ffmpeg")
    vsf_p = video_sub.add_parser("styleframes", help="Gate 2: Render 4 Styleframes for visual approval")
    vsf_p.add_argument("--project-dir", required=True, help="Project directory containing project.json")
    vrm_p = video_sub.add_parser("render-motion", help="Gate 4: Render Alpha Motion Graphics + 3-layer audio")
    vrm_p.add_argument("--project-dir", required=True, help="Project directory containing project.json")
    vrm_p.add_argument("-o", "--out", required=True, help="Output .mp4 path")
    vrem_p = video_sub.add_parser("remotion", help="Manage multi-tenant Remotion projects using the shared runtime")
    vrem_sub = vrem_p.add_subparsers(dest="remotion_action", required=True)
    vrem_check = vrem_sub.add_parser("check", help="Check shared Remotion runtime readiness and pinned versions")
    vrem_check.add_argument("--toolchain-root", default=None, help="Optional override for shared Remotion toolchain path")
    vrem_init = vrem_sub.add_parser("init", help="Scaffold a tenant-isolated Remotion project")
    vrem_init.add_argument("--client", required=True, help="Client slug")
    vrem_init.add_argument("--campaign", required=True, help="Campaign slug")
    vrem_init.add_argument("--output-root", default=None, help="Optional workspace-relative output root")
    vrem_init.add_argument("--toolchain-root", default=None, help="Optional override for shared Remotion toolchain path")
    vrem_val = vrem_sub.add_parser("validate", help="Validate a Remotion project directory")
    vrem_val.add_argument("project_dir", help="Workspace-relative or workspace-contained Remotion project directory")
    vrem_cfg = vrem_sub.add_parser("configure", help="Merge brand/assets/timeline JSON files into a Remotion project")
    vrem_cfg.add_argument("project_dir", help="Workspace-relative or workspace-contained Remotion project directory")
    vrem_cfg.add_argument("--brand-json", default=None, help="Path to brand JSON patch file")
    vrem_cfg.add_argument("--assets-json", default=None, help="Path to assets JSON file")
    vrem_cfg.add_argument("--timeline-json", default=None, help="Path to timeline JSON patch file")
    vrem_ren = vrem_sub.add_parser("render", help="Validate and render a Remotion project into an .mp4")
    vrem_ren.add_argument("project_dir", help="Workspace-relative or workspace-contained Remotion project directory")
    vrem_ren.add_argument("-o", "--out", default="out/final.mp4", help="Output .mp4 path relative to project or inside workspace")
    vrem_ren.add_argument("--composition", default="BrandVideo", help="Composition ID (default: BrandVideo)")
    vrem_ren.add_argument("--concurrency", type=int, default=None, help="Remotion render concurrency (auto-tuned if omitted)")
    vrem_ren.add_argument("--gl", default=None, help="Optional GL renderer backend (e.g. angle, swangle)")
    vrem_ren.add_argument("--frames", dest="frames_range", default=None, help="Optional frame range (e.g. 0-60) for pilot previews")
    vrem_ren.add_argument("--scale", type=float, default=None, help="Optional scale factor (e.g. 0.5 for fast preview)")
    vrem_ren.add_argument("--dry-run", action="store_true", help="Validate and preview render command without rendering")
    vrem_stills = vrem_sub.add_parser("stills", help="Render individual QA still frames via `remotion still`")
    vrem_stills.add_argument("project_dir", help="Workspace-relative or workspace-contained Remotion project directory")
    vrem_stills.add_argument("--frames", default="0", help="Comma-separated frame numbers (e.g. 0,15,45)")
    vrem_stills.add_argument("--composition", default="BrandVideo", help="Composition ID")
    vrem_stills.add_argument("--out-dir", default="out/stills", help="Output directory for PNG stills")
    vrem_stills.add_argument("--show-safe-zone", action="store_true", help="Overlay Meta Reels safe-zone guide")
    vrem_stills.add_argument("--dry-run", action="store_true", help="Preview still commands without executing")
    vrem_cap = vrem_sub.add_parser("captions", help="Convert transcribe words JSON into Remotion Caption[] JSON")
    vrem_cap.add_argument("words_file", help="Workspace-contained words.json from video_engine transcribe")
    vrem_cap.add_argument("-o", "--out", default=None, help="Optional output captions JSON path inside workspace")

    # audio
    audio_p = sub.add_parser("audio", help="Native Audio & Voice-Over Studio (multi-provider VO, SFX & LUFS)")
    audio_sub = audio_p.add_subparsers(dest="action", required=True)
    audio_sub.add_parser("providers", help="List available Voice and Video providers")
    ap_sfx = audio_sub.add_parser("sfx", help="Synthesize a broadcast SFX asset (whoosh, pop, ding, riser)")
    ap_sfx.add_argument("--kind", required=True, choices=("whoosh", "pop", "ding", "riser"))
    ap_sfx.add_argument("-o", "--out", required=True, help="Output .wav path")
    ap_vo = audio_sub.add_parser("synthesize", help="Synthesize mastered voiceover audio")
    ap_vo.add_argument("--text", required=True, help="Voiceover script text")
    ap_vo.add_argument("-o", "--out", required=True, help="Output .wav path inside workspace")
    ap_vo.add_argument("--dialect", default="ar-EG")
    ap_vo.add_argument("--provider", default="auto")
    ap_vo.add_argument("--voice", default="")
    ap_vo.add_argument("--persona", default="Puck")
    ap_vo.add_argument("--delivery", default="reels")
    ap_vo.add_argument("--mastering", default="broadcast", choices=("broadcast", "punchy", "raw"))
    ap_vo.add_argument("--rate", default="+0%")
    ap_vo.add_argument("--pitch", default="+0Hz")
    ap_mix = audio_sub.add_parser("master", help="Mix VO + ducked BGM + optional SFX into master audio")
    ap_mix.add_argument("--vo", required=True, help="Voiceover WAV/MP3 path inside workspace")
    ap_mix.add_argument("-o", "--out", required=True, help="Output master .wav path inside workspace")
    ap_mix.add_argument("--duration", type=float, default=None, help="Duration seconds (auto-measured if omitted)")
    ap_mix.add_argument("--bgm", default=None, help="Optional background music track inside workspace")
    ap_mix.add_argument("--lufs", type=float, default=-14.0, help="Target integrated loudness (LUFS)")

    args = parser.parse_args(argv)
    runtime = MarketingRuntime(_ctx_from_args(args))
    fmt = args.output_format

    try:
        if args.group == "doctor":
            _emit_output(runtime, runtime.doctor(), fmt=fmt)
            return 0

        if args.group == "onboard":
            root = Path(args.project_root).resolve()
            summary: dict[str, object] = {
                "capabilities": [
                    "Market Research & Competitor Teardowns (market-research)",
                    "Google Ads, Meta Ads & OpenAI Ads Planning (google-ads-performance, meta-ads-performance, openai-ads-performance)",
                    "Technical SEO & Schema JSON-LD Preflight (tidyfactor-seo)",
                    "Conversion Landing Page Architecture (landing-page-architect)",
                    "B2B Prospecting Pipeline & CRM Export (prospect-pipeline, prospect-list-builder)",
                    "QAHERA-PRINT-001 Bilingual A4 Executive Reports (tidyfactor-marketing)",
                    "AI Video Design, Storyboard, Shot-List & FFmpeg Assembly (alwkala-video-studio)",
                    "Embeddable Runtime SDK, HTTP/OpenAPI Sidecar & MCP Server",
                ],
                "doctor": runtime.doctor(project_root=root),
            }
            if args.init_env:
                summary["env_init"] = init_env_file(root)
            if args.install:
                res = install_profile(args.profile, root)
                summary["install"] = res
                _emit_output(runtime, summary, fmt=fmt, ok=res["returncode"] == 0)
                return int(res["returncode"])
            summary["next_steps"] = [
                f"Run: agent-marketer onboard --init-env --install --profile {args.profile}",
                "Or inspect skills: agent-marketer skills list",
            ]
            _emit_output(runtime, summary, fmt=fmt)
            return 0

        if args.group == "skills":
            if args.action == "list":
                _emit_output(runtime, runtime.skills.list_skills(), fmt=fmt)
            elif args.action == "refs":
                _emit_output(runtime, {"slug": args.slug, "references": runtime.skills.list_references(args.slug)}, fmt=fmt)
            elif args.action == "inspect":
                if args.ref:
                    out: Any = {"slug": args.slug, "ref": args.ref, "content": runtime.skills.load_reference(args.slug, args.ref)}
                elif args.compact:
                    out = runtime.skills.get_context_pack(args.slug, include_content=False)
                else:
                    out = runtime.skills.get_skill(args.slug)
                _emit_output(runtime, out, fmt=fmt)
            elif args.action == "resolve":
                _emit_output(runtime, runtime.skills.resolve_intent(args.query), fmt=fmt)
            return 0

        if args.group == "seo" and args.action == "audit":
            if bool(args.url) == bool(args.file):
                raise ValueError("Supply exactly one of --url or --file")
            res = runtime.seo.audit_url(args.url) if args.url else runtime.seo.audit_file(args.file)
            _emit_output(runtime, res, fmt=fmt)
            return 0

        if args.group == "prospects" and args.action == "query":
            if not 1 <= args.limit <= 500:
                raise ValueError("--limit must be between 1 and 500")
            rows = runtime.prospects.query(status=args.status, country=args.country, limit=args.limit)
            _emit_output(runtime, {"items": rows, "count": len(rows)}, fmt=fmt)
            return 0

        if args.group == "reports" and args.action == "render":
            res = runtime.reports.render_qahera_html(
                title=args.title,
                subtitle=args.subtitle,
                lang=args.lang,
                summary=args.summary,
                output_filename=args.out,
            )
            _emit_output(runtime, {"output_path": res["output_path"], "lang": res["lang"], "dir": res["dir"]}, fmt=fmt)
            return 0

        if args.group == "audit":
            if args.action == "tail":
                items = runtime.audit_tail(limit=args.limit)
                _emit_output(runtime, {"items": items, "count": len(items)}, fmt=fmt)
            elif args.action == "summary":
                _emit_output(runtime, runtime.audit_summary(), fmt=fmt)
            return 0

        if args.group == "serve":
            if args.mode == "http":
                from agent_marketer.adapters.http_sidecar import serve_http

                serve_http(runtime.context, host=args.host, port=args.port, api_token=args.api_token)
            else:
                from agent_marketer.adapters.mcp_server import serve_mcp_stdio

                serve_mcp_stdio(runtime.context)
            return 0

        if args.group == "export-openapi":
            from agent_marketer.adapters.http_sidecar import create_sidecar_app

            app = create_sidecar_app(runtime.context)
            Path(args.out).write_text(json.dumps(app.openapi(), indent=2), encoding="utf-8")
            _emit_output(runtime, {"written": str(Path(args.out).resolve())}, fmt=fmt)
            return 0

        if args.group == "sync":
            result = runtime.sync(args.source, Path(args.target), dry_run=args.dry_run, branch=args.branch)
            _emit_output(runtime, result, fmt=fmt)
            return 0

        if args.group == "meta":
            from agent_marketer.integrations.meta_client import MetaGraphClient
            from agent_marketer.integrations.meta_token_vault import TokenVault

            vault = TokenVault(db_path=Path(args.workspace) / "meta_tokens.db")
            client = MetaGraphClient(vault=vault)
            if args.action == "status":
                _emit_output(runtime, {"accounts": vault.list_status(platform="meta")}, fmt=fmt)
            elif args.action == "probe":
                _emit_output(runtime, client.probe(args.account), fmt=fmt)
            elif args.action == "insights":
                rows = client.insights(args.account, date_preset=args.date_preset, level=args.level)
                _emit_output(runtime, {"account_id": args.account, "date_preset": args.date_preset, "items": rows, "count": len(rows)}, fmt=fmt)
            elif args.action == "sweep":
                rows = client.sweep_portfolio(date_preset=args.date_preset)
                _emit_output(runtime, {"date_preset": args.date_preset, "accounts": rows, "count": len(rows)}, fmt=fmt)
            elif args.action == "permissions":
                perms = client.get_permissions(args.account)
                _emit_output(runtime, {"account_id": args.account, "permissions": perms}, fmt=fmt)
            elif args.action == "watchdog":
                health = client.evaluate_account_health(
                    args.account,
                    date_preset=args.date_preset,
                    max_cpa=args.max_cpa,
                    min_ctr=args.min_ctr,
                    max_frequency=args.max_frequency,
                )
                _emit_output(runtime, health, fmt=fmt)
            elif args.action == "rules" and args.rules_action == "list":
                rules = client.list_ad_rules(args.account)
                _emit_output(runtime, {"account_id": args.account, "rules": rules, "count": len(rules)}, fmt=fmt)
            elif args.action in ("publish-campaign", "publish-post", "batch-publish", "rules"):
                from agent_marketer.modules.meta_publisher import MetaPublisherService

                exec_runtime = runtime
                if not args.dry_run:
                    exec_runtime = MarketingRuntime(
                        WorkspaceContext(
                            workspace_dir=Path(args.workspace).resolve(),
                            mode="approval_gated",
                            approval_hook=lambda _act: bool(args.yes),
                        )
                    )
                publisher = MetaPublisherService(client=client, safety=exec_runtime.safety)
                if args.action == "publish-campaign":
                    plan_data = json.loads(Path(args.plan).read_text(encoding="utf-8"))
                    out = publisher.publish_campaign_plan(plan_data, dry_run=bool(args.dry_run))
                    _emit_output(exec_runtime, out, fmt=fmt)
                elif args.action == "batch-publish":
                    batch_data = json.loads(Path(args.file).read_text(encoding="utf-8"))
                    out = publisher.publish_content_batch(
                        batch_data,
                        public_media_base_url=args.public_media_base_url or vault.get_setting("PUBLIC_MEDIA_BASE_URL") or None,
                        dry_run=bool(args.dry_run),
                    )
                    _emit_output(exec_runtime, out, fmt=fmt)
                elif args.action == "rules":
                    days_list = [int(d.strip()) for d in args.days.split(",") if d.strip()]
                    ent_ids = [e.strip() for e in args.entities.split(",") if e.strip()]
                    out = publisher.apply_schedule_rules(
                        args.account,
                        entity_ids=ent_ids,
                        start_time=args.start,
                        pause_time=args.pause,
                        entity_type=args.entity_type,
                        days=days_list,
                        rule_prefix=args.prefix,
                        dry_run=bool(args.dry_run),
                    )
                    _emit_output(exec_runtime, out, fmt=fmt)
                else:
                    spec = {
                        "account_id": args.account,
                        "kind": args.kind,
                        "media": args.media,
                        "page_id": args.page_id,
                        "ig_user_id": args.ig_user_id,
                        "caption": args.caption,
                        "scheduled_at": args.scheduled_at,
                    }
                    out = publisher.publish_organic_post(spec, dry_run=bool(args.dry_run))
                    _emit_output(exec_runtime, out, fmt=fmt)
            return 0

        if args.group == "google":
            from agent_marketer.integrations.google_ads_client import GoogleAdsClient
            from agent_marketer.integrations.meta_token_vault import TokenVault

            vault = TokenVault(db_path=Path(args.workspace) / "meta_tokens.db")
            client = GoogleAdsClient(vault=vault)
            if args.action == "status":
                _emit_output(runtime, {"accounts": vault.list_status(platform="google_ads")}, fmt=fmt)
            elif args.action == "probe":
                _emit_output(runtime, client.probe_account(args.account), fmt=fmt)
            elif args.action == "campaigns":
                rows = client.get_campaigns(args.account, date_preset=args.date_preset)
                _emit_output(runtime, {"account_id": args.account, "date_preset": args.date_preset, "items": rows, "count": len(rows)}, fmt=fmt)
            elif args.action == "build":
                from agent_marketer.modules.google_ads_builder import compile_editor_csv, generate_campaign_plan_with_ai

                resp, plan, issues = generate_campaign_plan_with_ai(runtime.ai, brief=args.brief, final_url=args.url)
                csv_text = compile_editor_csv(plan)
                if args.out:
                    Path(args.out).write_text(csv_text, encoding="utf-8-sig")
                _emit_output(
                    runtime,
                    {"provider": resp.provider, "model": resp.model, "title": plan.title, "issues": [i.model_dump() for i in issues], "out": args.out or None},
                    fmt=fmt,
                )
            return 0

        if args.group == "ai":
            if args.action == "health":
                from dataclasses import asdict

                _emit_output(runtime, {"providers": [asdict(h) for h in runtime.ai.router.health()]}, fmt=fmt)
            return 0

        if args.group == "video":
            if args.action == "env":
                _emit_output(
                    runtime,
                    runtime.video.check_env(
                        with_hyperframes=bool(args.with_hyperframes),
                        with_remotion=bool(args.with_remotion),
                    ),
                    fmt=fmt,
                )
            elif args.action == "check-shots":
                _emit_output(
                    runtime,
                    runtime.video.validate_shots(
                        args.csv_file,
                        target=args.target,
                        max_clip=args.max_clip,
                        handles=args.handles,
                        wps=args.wps,
                        bible=args.bible,
                    ),
                    fmt=fmt,
                )
            elif args.action == "validate-plan":
                _emit_output(runtime, runtime.video.validate_plan(args.plan_file), fmt=fmt)
            elif args.action == "probe":
                _emit_output(runtime, runtime.video.probe_media(args.media_file), fmt=fmt)
            elif args.action == "render":
                _emit_output(
                    runtime,
                    runtime.video.render_plan(
                        args.plan_file,
                        args.out,
                        lufs=args.lufs,
                        dry_run=bool(args.dry_run),
                    ),
                    fmt=fmt,
                )
            elif args.action == "styleframes":
                pdir = runtime.safety.validate_workspace_path(args.project_dir)
                _emit_output(runtime, runtime.video.render_styleframes(pdir), fmt=fmt)
            elif args.action == "render-motion":
                pdir = runtime.safety.validate_workspace_path(args.project_dir)
                outp = runtime.safety.validate_workspace_path(args.out)
                _emit_output(runtime, runtime.video.render_motion_video(pdir, outp), fmt=fmt)
            elif args.action == "remotion":
                if args.remotion_action == "check":
                    _emit_output(runtime, runtime.video.check_remotion(args.toolchain_root), fmt=fmt)
                elif args.remotion_action == "init":
                    _emit_output(
                        runtime,
                        runtime.video.remotion_init_project(
                            args.client,
                            args.campaign,
                            output_root=args.output_root,
                            toolchain_root=args.toolchain_root,
                        ),
                        fmt=fmt,
                    )
                elif args.remotion_action == "validate":
                    _emit_output(runtime, runtime.video.remotion_validate_project(args.project_dir), fmt=fmt)
                elif args.remotion_action == "configure":
                    b_patch = json.loads(Path(args.brand_json).read_text(encoding="utf-8")) if args.brand_json else None
                    a_patch = json.loads(Path(args.assets_json).read_text(encoding="utf-8")) if args.assets_json else None
                    t_patch = json.loads(Path(args.timeline_json).read_text(encoding="utf-8")) if args.timeline_json else None
                    _emit_output(
                        runtime,
                        runtime.video.remotion_configure_project(
                            args.project_dir,
                            brand=b_patch,
                            assets=a_patch,
                            timeline=t_patch,
                        ),
                        fmt=fmt,
                    )
                elif args.remotion_action == "render":
                    _emit_output(
                        runtime,
                        runtime.video.remotion_render_project(
                            args.project_dir,
                            output_file=args.out,
                            composition_id=args.composition,
                            concurrency=args.concurrency,
                            gl=args.gl,
                            frames_range=args.frames_range,
                            scale=args.scale,
                            dry_run=bool(args.dry_run),
                        ),
                        fmt=fmt,
                    )
                elif args.remotion_action == "stills":
                    frame_list = [int(x.strip()) for x in str(args.frames).split(",") if x.strip()]
                    _emit_output(
                        runtime,
                        runtime.video.remotion_render_stills(
                            args.project_dir,
                            frames=frame_list,
                            composition_id=args.composition,
                            output_dir=args.out_dir,
                            show_safe_zone=bool(args.show_safe_zone),
                            dry_run=bool(args.dry_run),
                        ),
                        fmt=fmt,
                    )
                elif args.remotion_action == "captions":
                    _emit_output(
                        runtime,
                        runtime.video.build_remotion_captions(args.words_file, output_file=args.out),
                        fmt=fmt,
                    )
            return 0

        if args.group == "audio":
            from agent_marketer.modules.av_providers import VideoProviderRouter, VoiceProviderRouter

            if args.action == "providers":
                _emit_output(
                    runtime,
                    {"voice_providers": VoiceProviderRouter().list_providers(), "video_providers": VideoProviderRouter().list_providers()},
                    fmt=fmt,
                )
            elif args.action == "sfx":
                outp = runtime.safety.validate_workspace_path(args.out)
                _emit_output(runtime, {"sfx_path": str(runtime.audio.synthesize_sfx(args.kind, outp))}, fmt=fmt)
            elif args.action == "synthesize":
                outp = runtime.safety.validate_workspace_path(args.out)
                res = runtime.audio.synthesize_vo(
                    args.text,
                    outp,
                    dialect=args.dialect,
                    voice=args.voice,
                    provider=args.provider,
                    mastering=args.mastering,
                    rate=args.rate,
                    pitch=args.pitch,
                    persona=args.persona,
                    delivery_style=args.delivery,
                )
                _emit_output(runtime, res, fmt=fmt)
            elif args.action == "master":
                vo_p = runtime.safety.validate_workspace_path(args.vo)
                outp = runtime.safety.validate_workspace_path(args.out)
                bgm_p = runtime.safety.validate_workspace_path(args.bgm) if args.bgm else None
                res = runtime.audio.master_three_layer_audio(
                    vo_wav=vo_p,
                    out_audio=outp,
                    duration_sec=args.duration,
                    bgm_path=bgm_p,
                    target_lufs=args.lufs,
                )
                _emit_output(runtime, res, fmt=fmt)
            return 0

        return 1
    except (ValueError, FileNotFoundError, PermissionError, RuntimeError, subprocess.CalledProcessError) as exc:
        _emit_output(
            runtime,
            None,
            fmt="json",
            ok=False,
            error={"type": type(exc).__name__, "message": str(exc)},
        )
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
