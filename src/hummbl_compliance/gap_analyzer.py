"""Repo-state gap analysis against the federal readiness control matrix.

Controls derive from docs/federal-gap-analysis-v0.1.md (GAP-1..GAP-10):
SBOM in CI, releases, tests, offline tests,
provenance attestations, threat model, reproducible builds, plus the base
hygiene floor (LICENSE, SECURITY.md, AGENTS.md/CLAUDE.md, .gitattributes).

Signing and review enforcement require separate evidence from the host.
Presence evidence only: a workflow file mentioning SBOM is reported as
``present`` — whether it actually runs is a separate (CI-executed) check.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from pathlib import Path


@dataclass
class ControlResult:
    control: str
    present: bool
    evidence: list[str] = field(default_factory=list)
    note: str = ""


@dataclass
class RepoAssessment:
    repo: str
    path: str
    controls: list[ControlResult]
    unassessed: list[str] = field(default_factory=list)

    @property
    def gaps(self) -> list[ControlResult]:
        return [c for c in self.controls if not c.present]

    @property
    def coverage(self) -> float:
        return len([c for c in self.controls if c.present]) / len(self.controls) if self.controls else 0.0


def _has(root: Path, *names: str) -> list[str]:
    return [n for n in names if (root / n).exists()]


def _workflows(root: Path) -> list[Path]:
    wf = root / ".github" / "workflows"
    return sorted(wf.glob("*.y*ml")) if wf.is_dir() else []


def _grep_files(pattern: str, files: list[Path]) -> list[str]:
    rx = re.compile(pattern, re.IGNORECASE)
    hits = []
    for f in files:
        try:
            if rx.search(f.read_text(encoding="utf-8", errors="replace")):
                hits.append(f.name)
        except OSError:
            continue
    return hits


_SKIP_DIRS = {".git", "node_modules", ".venv", "venv", "dist", "build", "__pycache__", ".mypy_cache", ".pytest_cache", "target", ".wrangler"}


def _walk(root: Path) -> list[Path]:
    """Bounded tree walk — skips dependency/build/vendor dirs."""
    out = []
    stack = [root]
    while stack:
        current = stack.pop()
        try:
            for entry in current.iterdir():
                if entry.is_dir() and entry.name not in _SKIP_DIRS:
                    stack.append(entry)
                elif entry.is_file():
                    out.append(entry)
        except OSError:
            continue
    return out


def _doc_tree(root: Path) -> list[Path]:
    return [p for p in _walk(root) if p.suffix.lower() in (".md", ".txt", ".yaml", ".yml", ".toml", ".json")]


def analyze_repo(path: str | Path, repo_name: str | None = None) -> RepoAssessment:
    """Scan one repository checkout for governed-control artifacts."""
    root = Path(path)
    if not root.is_dir():
        raise ValueError(f"not a repository checkout: {root}")
    repo = repo_name or root.name or root.resolve().name or str(root)
    workflows = _workflows(root)
    controls: list[ControlResult] = []

    controls.append(ControlResult("license", bool(ev := _has(root, "LICENSE", "LICENSE.md", "LICENSE-MIT", "LICENSE-APACHE", "COPYING")), ev))
    controls.append(ControlResult("security_policy", bool(ev := _has(root, "SECURITY.md", "docs/SECURITY.md")), ev))
    controls.append(ControlResult("agent_instructions", bool(ev := _has(root, "AGENTS.md", "CLAUDE.md", "GEMINI.md")), ev))
    controls.append(ControlResult("gitattributes", bool(ev := _has(root, ".gitattributes")), ev))

    ci = bool(workflows)
    controls.append(ControlResult("ci_workflows", ci, [w.name for w in workflows]))

    test_files = [p for p in _walk(root) if p.name.startswith("test_") and p.suffix == ".py"]
    controls.append(ControlResult("test_suite", bool(test_files), [str(p.relative_to(root)) for p in test_files[:5]]))

    offline = _grep_files(r"offline|--offline|no.network|air.?gap", workflows)
    controls.append(ControlResult("offline_test_track", bool(offline), offline, "workflow reference to offline/air-gap execution"))

    sbom = _grep_files(r"sbom|cyclonedx|spdx|syft", workflows)
    controls.append(ControlResult("sbom_in_ci", bool(sbom), sbom, "workflow reference to SBOM generation"))

    prov = _grep_files(r"provenance|attest|slsa|sigstore|cosign", workflows)
    controls.append(ControlResult("provenance_attestation", bool(prov), prov, "workflow reference to provenance/signing attestation"))

    docs = _doc_tree(root)
    tm = [str(rel) for rel in (p.relative_to(root) for p in docs) if "threat" in str(rel).lower()]
    controls.append(ControlResult("threat_model_doc", bool(tm), tm))

    repro = [str(p.relative_to(root)) for p in docs if "reproduc" in p.name.lower()]
    if not repro:
        repro = _grep_files(r"reproducible build|reproducibility", [p for p in docs if p.suffix.lower() == ".md"])
    controls.append(ControlResult("reproducible_build_doc", bool(repro), repro))

    release = _grep_files(r"release|tag_name|gh release|softprops/action-gh-release", workflows)
    controls.append(ControlResult("release_automation", bool(release), release))

    return RepoAssessment(
        repo=repo,
        path=str(root),
        controls=controls,
        unassessed=["required_signed_commits", "required_reviews"],
    )


def analyze_fleet(root: str | Path, pattern: str = "*") -> list[RepoAssessment]:
    """Assess every git checkout directly under a fleet root directory."""
    root = Path(root)
    out = []
    for child in sorted(root.glob(pattern)):
        if child.is_dir() and (child / ".git").exists():
            try:
                out.append(analyze_repo(child))
            except ValueError:
                continue
    return out
