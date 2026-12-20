"""Render gap-analysis results as JSON or Markdown assessment reports."""

from __future__ import annotations

import json
from dataclasses import asdict
from datetime import UTC, datetime
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from .crosswalk_engine import Crosswalk
    from .gap_analyzer import RepoAssessment


def _assessment_dict(a: RepoAssessment) -> dict:
    return {
        "repo": a.repo,
        "path": a.path,
        "coverage": round(a.coverage, 3),
        "controls": [asdict(c) for c in a.controls],
        "gaps": [c.control for c in a.gaps],
        "unassessed": a.unassessed,
    }


def render_json(
    assessments: list[RepoAssessment],
    crosswalks: list[Crosswalk] | None = None,
) -> str:
    """Machine-readable assessment document."""
    doc = {
        "schema": "hummbl-compliance.assessment.v0.1",
        "generated_at": datetime.now(UTC).isoformat(),
        "evidence_boundary": (
            "Presence evidence only — artifact existence, not correctness, "
            "execution status, or sufficiency. Coverage excludes unassessed controls. "
            "Claims require source citation."
        ),
        "crosswalks": [c.summary() for c in crosswalks] if crosswalks else [],
        "repos": [_assessment_dict(a) for a in assessments],
        "fleet": {
            "repos_assessed": len(assessments),
            "mean_coverage": round(
                sum(a.coverage for a in assessments) / len(assessments), 3
            )
            if assessments
            else 0.0,
        },
    }
    return json.dumps(doc, indent=2) + "\n"


def render_markdown(
    assessments: list[RepoAssessment],
    crosswalks: list[Crosswalk] | None = None,
    title: str = "HUMMBL Compliance Gap Assessment",
) -> str:
    """Human-readable assessment report matching the federal-gap-analysis style."""
    now = datetime.now(UTC).strftime("%Y-%m-%d %H:%M UTC")
    lines = [
        f"# {title}",
        "",
        f"**Generated:** {now}  ",
        f"**Repos assessed:** {len(assessments)}  ",
        (
            "**Evidence boundary:** presence evidence only — artifact existence is "
            "reported, not correctness, CI execution status, or sufficiency."
        ),
        "",
    ]
    if any(a.unassessed for a in assessments):
        lines += ["## Unassessed controls", "", "Excluded from coverage and gaps.", ""]
        for a in assessments:
            if a.unassessed:
                names = ", ".join(f"`{name}`" for name in a.unassessed)
                lines.append(f"- {a.repo}: {names}")
        lines.append("")
    if crosswalks:
        lines += ["## Crosswalk Inputs", "", "| Framework | Rows | Source refs | Primitives | Gap rows |", "|---|---|---|---|---|"]
        for c in crosswalks:
            s = c.summary()
            lines.append(f"| {s['framework']} | {s['rows']} | {s['source_refs']} | {s['primitives']} | {s['gaps']} |")
        lines.append("")
    controls = [c.control for c in assessments[0].controls] if assessments else []
    lines += ["## Control Matrix", "", "| Repo | " + " | ".join(controls) + " | Coverage |", "|---|" + "---|" * (len(controls) + 1)]
    for a in assessments:
        marks = ["yes" if c.present else "**no**" for c in a.controls]
        lines.append(f"| {a.repo} | " + " | ".join(marks) + f" | {a.coverage:.0%} |")
    lines += ["", "## Gap Detail", ""]
    for a in assessments:
        if not a.gaps:
            continue
        lines.append(f"### {a.repo}")
        for g in a.gaps:
            note = f" — {g.note}" if g.note else ""
            lines.append(f"- `{g.control}`{note}")
        lines.append("")
    return "\n".join(lines)
