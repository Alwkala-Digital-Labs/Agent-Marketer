"""Generic MCP Server & tool/resource dispatcher for Agent-Marketer."""
from __future__ import annotations

import json
from typing import Any, Callable

from agent_marketer.core.context import WorkspaceContext
from agent_marketer.runtime import MarketingRuntime


def build_mcp_dispatcher(context: WorkspaceContext) -> dict[str, Callable[..., Any]]:
    """Builds typed tool callables backed by MarketingRuntime for MCP or JSON-RPC."""
    runtime = MarketingRuntime(context)

    def skills_list() -> dict[str, Any]:
        """List available Agent-Marketer skills with concise descriptions and supported domains."""
        return runtime.envelope(runtime.skills.list_skills())

    def skills_resolve(query: str, slug: str | None = None, ref: str | None = None) -> dict[str, Any]:
        """Resolve a marketing request to relevant skills, inspect one skill by slug, or load its relative reference file.

        Use query for intent matching, slug to inspect a skill, and slug plus ref to load a file within that skill.
        References are constrained to the selected skill directory.
        """
        if slug and ref:
            return runtime.envelope({"slug": slug, "ref": ref, "content": runtime.skills.load_reference(slug, ref)})
        if slug:
            return runtime.envelope(runtime.skills.get_skill(slug))
        return runtime.envelope(runtime.skills.resolve_intent(query))

    def seo_audit_landing_page(url: str | None = None, html: str | None = None, file: str | None = None) -> dict[str, Any]:
        """Run a read-only technical SEO preflight on exactly one public URL, HTML string, or workspace-relative file.

        Local and private network URLs are blocked unless the host explicitly enables them. File paths must remain
        inside the configured workspace. The result includes findings and source details, not remediation changes.
        """
        supplied = sum(value is not None for value in (url, html, file))
        if supplied != 1:
            raise ValueError("Supply exactly one of url, html, or file")
        if html is not None:
            return runtime.envelope(runtime.seo.audit_html_text(html))
        if file is not None:
            return runtime.envelope(runtime.seo.audit_file(file))
        if url is not None:
            return runtime.envelope(runtime.seo.audit_url(url))
        raise ValueError("Supply one of url, html, or file")

    def prospects_query(status: str | None = None, country: str | None = None, limit: int = 100) -> dict[str, Any]:
        """Read prospect records from the local workspace database; this tool never discovers or exports records."""
        if not 1 <= limit <= 500:
            raise ValueError("limit must be between 1 and 500")
        rows = runtime.prospects.query(status=status, country=country, limit=limit)
        return runtime.envelope({"items": rows, "count": len(rows)})

    def safety_validate_command(command: str) -> dict[str, Any]:
        """Check a proposed shell command against Agent-Marketer's safety patterns; this is advisory, not a sandbox."""
        return runtime.envelope(runtime.safety.validate_command(command))

    def reports_render_qahera(
        title: str,
        subtitle: str = "",
        lang: str = "en",
        summary: str = "",
        output_filename: str | None = None,
    ) -> dict[str, Any]:
        """Render a bilingual QAHERA A4 report into the configured workspace reports directory.

        Rendering writes a local artifact. It does not publish, email, or transmit the report.
        """
        if lang not in {"en", "ar"}:
            raise ValueError("lang must be 'en' or 'ar'")
        return runtime.envelope(
            runtime.reports.render_qahera_html(
                title=title,
                subtitle=subtitle,
                lang=lang,
                summary=summary,
                output_filename=output_filename,
            )
        )

    def skills_references(slug: str) -> dict[str, Any]:
        """List relative reference markdown paths for a skill without loading their contents."""
        return runtime.envelope({"slug": slug, "references": runtime.skills.list_references(slug)})

    def audit_summary() -> dict[str, Any]:
        """Read aggregated, redacted runtime lifecycle summary from the local workspace audit log."""
        return runtime.envelope(runtime.audit_summary())

    def video_check_env(with_hyperframes: bool = False, with_remotion: bool = False) -> dict[str, Any]:
        """Check local video studio readiness (ffmpeg, ffprobe, Node.js, Remotion, bundled Arabic fonts, and Python packages)."""
        return runtime.envelope(runtime.video.check_env(with_hyperframes=with_hyperframes, with_remotion=with_remotion))

    def video_validate_shots(
        csv_file: str | None = None,
        csv_text: str | None = None,
        target: float | None = None,
        max_clip: float | None = None,
        handles: float = 1.0,
        wps: float = 2.5,
        bible: str | None = None,
    ) -> dict[str, Any]:
        """Validate a shot-list CSV (workspace path or inline csv_text) against duration, WPM, and continuity rules."""
        supplied = sum(v is not None for v in (csv_file, csv_text))
        if supplied != 1:
            raise ValueError("Supply exactly one of csv_file or csv_text")
        return runtime.envelope(
            runtime.video.validate_shots(
                csv_file,
                csv_text=csv_text,
                target=target,
                max_clip=max_clip,
                handles=handles,
                wps=wps,
                bible=bible,
            )
        )

    def video_validate_plan(plan_file: str) -> dict[str, Any]:
        """Validate a workspace video edit plan (JSON/YAML) without invoking ffmpeg."""
        return runtime.envelope(runtime.video.validate_plan(plan_file))

    def video_probe_media(media_file: str) -> dict[str, Any]:
        """Probe a workspace media file (video/audio) using ffprobe."""
        return runtime.envelope(runtime.video.probe_media(media_file))

    def video_remotion_init(
        client: str,
        campaign: str,
        output_root: str | None = None,
        brand: dict[str, Any] | None = None,
        assets: dict[str, Any] | None = None,
        timeline: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        """Scaffold a tenant-isolated Remotion project linked to the shared workspace runtime."""
        return runtime.envelope(
            runtime.video.remotion_init_project(
                client,
                campaign,
                output_root=output_root,
                brand=brand,
                assets=assets,
                timeline=timeline,
            )
        )

    def video_remotion_validate(project_dir: str) -> dict[str, Any]:
        """Validate a workspace Remotion project (brand.json, assets.json, timeline.json)."""
        return runtime.envelope(runtime.video.remotion_validate_project(project_dir))

    def video_remotion_configure(
        project_dir: str,
        brand: dict[str, Any] | None = None,
        assets: dict[str, Any] | None = None,
        timeline: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        """Update brand.json, assets.json, or timeline.json in a workspace Remotion project and revalidate."""
        return runtime.envelope(
            runtime.video.remotion_configure_project(project_dir, brand=brand, assets=assets, timeline=timeline)
        )

    def video_remotion_render(
        project_dir: str,
        output_file: str = "out/final.mp4",
        composition_id: str = "BrandVideo",
        concurrency: int | None = None,
        gl: str | None = None,
        frames_range: str | None = None,
        scale: float | None = None,
        dry_run: bool = True,
    ) -> dict[str, Any]:
        """Validate and optionally render a workspace Remotion project (defaults to dry_run=True)."""
        return runtime.envelope(
            runtime.video.remotion_render_project(
                project_dir,
                output_file=output_file,
                composition_id=composition_id,
                concurrency=concurrency,
                gl=gl,
                frames_range=frames_range,
                scale=scale,
                dry_run=dry_run,
            )
        )

    def video_remotion_stills(
        project_dir: str,
        frames: list[int] | None = None,
        composition_id: str = "BrandVideo",
        output_dir: str = "out/stills",
        show_safe_zone: bool = False,
        dry_run: bool = True,
    ) -> dict[str, Any]:
        """Render or preview QA still frames (frame 0 & mid-motion) via `remotion still`."""
        return runtime.envelope(
            runtime.video.remotion_render_stills(
                project_dir,
                frames=frames,
                composition_id=composition_id,
                output_dir=output_dir,
                show_safe_zone=show_safe_zone,
                dry_run=dry_run,
            )
        )

    def video_remotion_captions(
        words_file: str | None = None,
        words: list[dict[str, Any]] | None = None,
        output_file: str | None = None,
    ) -> dict[str, Any]:
        """Convert transcribe words JSON ({w,start,end}) into Remotion Caption[] format."""
        return runtime.envelope(
            runtime.video.build_remotion_captions(words_file, words=words, output_file=output_file)
        )

    return {
        "skills_list": skills_list,
        "skills_resolve": skills_resolve,
        "skills_references": skills_references,
        "seo_audit_landing_page": seo_audit_landing_page,
        "prospects_query": prospects_query,
        "safety_validate_command": safety_validate_command,
        "reports_render_qahera": reports_render_qahera,
        "audit_summary": audit_summary,
        "video_check_env": video_check_env,
        "video_validate_shots": video_validate_shots,
        "video_validate_plan": video_validate_plan,
        "video_probe_media": video_probe_media,
        "video_remotion_init": video_remotion_init,
        "video_remotion_validate": video_remotion_validate,
        "video_remotion_configure": video_remotion_configure,
        "video_remotion_render": video_remotion_render,
        "video_remotion_stills": video_remotion_stills,
        "video_remotion_captions": video_remotion_captions,
    }


def serve_mcp_stdio(context: WorkspaceContext) -> None:
    """Runs an MCP stdio server if the optional `mcp` extra is installed."""
    try:
        from mcp.server.fastmcp import FastMCP
    except ImportError as exc:  # pragma: no cover - depends on optional extra
        raise RuntimeError(
            "MCP server mode requires the optional `mcp` package. Install with: pip install 'agent-marketer[mcp]'"
        ) from exc

    runtime = MarketingRuntime(context)
    tools = build_mcp_dispatcher(context)
    mcp = FastMCP("agent-marketer")

    for name, fn in tools.items():
        mcp.tool(name=name)(fn)

    @mcp.resource("skill://{slug}/SKILL.md")
    def read_skill_resource(slug: str) -> str:
        return json.dumps(runtime.skills.get_skill(slug), ensure_ascii=False, indent=2)

    mcp.run(transport="stdio")
