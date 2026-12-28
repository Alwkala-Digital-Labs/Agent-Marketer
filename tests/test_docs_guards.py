"""Documentation guards (Phase 0).

Prevents the two onboarding defects found in the v0.18 review from
returning: hardcoded test counts that go stale (the old "6 passed"),
and getting-started pages without their Arabic mirror.
"""

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
COUNT_RE = re.compile(r"\b\d+\s+passed\b")


def _scoped_docs():
    docs = [ROOT / "README.md", ROOT / "README.ar.md", ROOT / "CONTRIBUTING.md"]
    docs += sorted((ROOT / "docs").rglob("*.md"))
    return [d for d in docs if d.is_file()]


def test_no_hardcoded_test_counts_in_docs():
    offenders = [
        str(doc.relative_to(ROOT))
        for doc in _scoped_docs()
        if COUNT_RE.search(doc.read_text(encoding="utf-8", errors="ignore"))
    ]
    assert not offenders, (
        "Hardcoded test counts go stale; state the command instead: "
        + ", ".join(offenders)
    )


def test_getting_started_pages_have_arabic_mirrors():
    start = ROOT / "docs" / "getting-started"
    missing = []
    for page in sorted(start.glob("*.md")):
        if page.name.endswith(".ar.md"):
            mirror = start / (page.name[: -len(".ar.md")] + ".md")
        else:
            mirror = start / (page.stem + ".ar.md")
        if not mirror.is_file():
            missing.append(f"{page.name} -> {mirror.name}")
    assert not missing, "Missing bilingual mirrors: " + ", ".join(missing)


def test_runtime_version_matches_version_file():
    """CLI/runtime version must not drift from the VERSION file."""
    import re as _re

    version = (ROOT / "VERSION").read_text(encoding="utf-8").strip()
    runtime = (ROOT / "src" / "agent_marketer" / "runtime.py").read_text(
        encoding="utf-8"
    )
    match = _re.search(r'VERSION = "([^"]+)"', runtime)
    assert match, "VERSION constant not found in runtime.py"
    assert match.group(1) == version, (
        f"runtime VERSION {match.group(1)} != VERSION file {version}"
    )
