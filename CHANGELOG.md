# Changelog

All notable changes to **hummbl-compliance** are documented here.

Format follows [Keep a Changelog](https://keepachangelog.com/en/1.0.0/).
Versions follow [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

---

## [Unreleased]

### Added

- **Full 17-doc governance stack** — created all missing governance documents
  to bring the repo to the HUMMBL Repo Standard: CONSTITUTION.md, KRINEIA.md,
  DOCTRINE.md, CONTRIBUTING.md, CODE_OF_CONDUCT.md, TRADEMARK.md,
  COMMERCIAL_USE.md, PRIMITIVES.md, ROADMAP.md, AUDIT.md, BRAND_GUIDELINES.md,
  SCAVENGE.md, CHANGELOG.md. Existing docs (AGENTS.md, CLAUDE.md, README.md,
  SECURITY.md) were preserved without modification.
- **CONSTITUTION.md** — protected invariants specific to compliance crosswalks:
  zero runtime dependencies, crosswalk traceability, framework fidelity, gap
  analysis integrity, extraction status honesty.
- **KRINEIA.md** — repo-local KRINEIA manifest declaring receipt chain
  requirements for canonical docs, schema changes, and release tags.
- **DOCTRINE.md** — thesis (structured crosswalk data over prose), design
  principles (traceable, stdlib-only, framework fidelity, gap honesty), and
  boundaries (evidence producer, not certification body).
- **PRIMITIVES.md** — canonical reference for planned modules
  (crosswalk_engine, gap_analyzer, report_generator), crosswalk data
  (8 frameworks: 6 mapped, 2 planned), and HUMMBL primitive mapping sources.
- **ROADMAP.md** — 5-phase development plan from BUILD FROM SKILLS through
  continuous compliance, covering crosswalk formalization, tooling
  implementation, framework expansion, fleet integration, and production
  release.
- **AUDIT.md** — current audit documenting the scaffold state: 0 implemented
  modules, 0 test files, no `schemas/` directory, dual CI configuration, and
  conformance profile assessment.
- **SCAVENGE.md** — active repo status (not archived), inbound extraction
  priorities from Claude Code skills and existing HUMMBL compliance artifacts.

---

## [0.1.0] — 2026-08-23

### Added

- Initial repository scaffold with README, CLAUDE.md, SECURITY.md, and AGENTS.md.
- README describing the repo's purpose: framework crosswalks mapping HUMMBL
  controls to NIST CSF 2.0, NIST AI RMF, ISO 27001, ISO 42001, EU AI Act, and
  SOC 2 Type II.
- Extraction status field: BUILD FROM SKILLS.
- Supported frameworks table with mapping status.
- Planned structure: `docs/`, `schemas/`, `src/`, `tests/`, `examples/`.
- CI: Gitea Actions workflow (`.gitea/workflows/ci.yml`) with Python 3.11,
  ruff, mypy, and pytest (all `continue-on-error`).
- GitHub Actions workflow (`.github/workflows/ci.yml`) with docs lifecycle
  validation.
- Dual license: MIT OR Apache-2.0.
- `docs/AUDIT-2026-08-23.md` — initial audit documenting the scaffold state
  and README drift.
- `docs/federal-gap-analysis-v0.1.md` — 20-repo gap analysis identifying 10
  highest-value compliance gaps, including GAP-4 (hummbl-compliance tooling
  does not exist) and GAP-10 (no traceable control matrix).

---

[0.1.0]: https://github.com/hummbl-io/hummbl-compliance/releases/tag/v0.1.0
