# CONSTITUTION.md — hummbl-compliance

**Status:** v0.1
**Steward:** HUMMBL Research Institute
**Approving human:** Reuben Bowlby
**Standard:** HUMMBL Repo Standard v0.1
**Source of record:** git

## 1. Identity

`hummbl-io/hummbl-compliance` — Framework crosswalks mapping HUMMBL controls to NIST CSF 2.0, NIST AI RMF, ISO 27001, ISO 42001, EU AI Act, SOC 2 Type II, and other compliance standards. Formalizes mapping logic from Claude Code skills (`/nist-map`, `/iso-crosswalk`, `/soc2-check`) as maintained structured data and tooling.

- **Class:** library
- **Visibility:** public
- **License:** Apache-2.0
- **Validation:** `python -m pytest tests/ -v --tb=short` (once test suite is implemented)

## 2. Scope

This constitution operates under the HUMMBL Repo Standard (`hummbl-io/hummbl-governance/docs/standards/HUMMBL_REPO_STANDARD.md`) and the operating-environment constitution on the host machine. This constitution may be stricter than both, never weaker.

## 3. Protected invariants

These invariants are constitutionally protected. They cannot be changed, weakened, or conditionally suspended without a constitutional amendment (§7), a KRINEIA receipt, and human approval.

1. **Zero third-party runtime dependencies.** The runtime dependency set is empty. All modules use Python stdlib only. Test dependencies (pytest, pytest-cov) in `[test]` extras only. Adding a third-party runtime dependency is a constitutional violation.
2. **Crosswalk traceability.** Every framework mapping must trace from a compliance framework control identifier to a HUMMBL control or primitive, with a confidence score and evidence source. Untraceable mappings are invalid.
3. **Framework fidelity.** Crosswalk data must reflect the actual published control catalogs of each framework (NIST CSF 2.0, NIST AI RMF, ISO 27001, ISO 42001, EU AI Act, SOC 2). Mappings must not invent or paraphrase control identifiers.
4. **Gap analysis integrity.** Gap analysis output must distinguish between "mapped," "partially mapped," and "unmapped" — never presenting a partial mapping as full coverage.
5. **Apache-2.0 license.** The license is Apache-2.0, unchanged. No proprietary license may be introduced.
6. **Receipt integrity.** The Krineia chain (`_receipts/krineia/primary.jsonl`) is append-only and SHA-256-chained. No operator may rewrite history except via the documented `cut` operator.
7. **Schema stability.** JSON Schema definitions under `schemas/` are versioned. Breaking changes require a major version bump and a migration plan.
8. **Extraction status honesty.** The README's extraction status field must accurately reflect the implementation state. Describing planned modules as existing is a violation.

## 4. Normative files

The following files are normative. Edits require steward review (see `CODEOWNERS`):

- `CONSTITUTION.md`
- `KRINEIA.md`
- `hummbl.repo.yaml`
- `CODEOWNERS`
- `AGENTS.md`
- `README.md`
- `SECURITY.md`

## 5. Authority

- **Steward:** HUMMBL Research Institute
- **Approving human:** Reuben Bowlby
- **Codeowners:** `CODEOWNERS`
- **Agent operating contract:** `AGENTS.md`
- **Receipt manifest:** `KRINEIA.md`

## 6. Receipt-triggering changes

The following changes require a KRINEIA receipt before admission:

- Any edit to `CONSTITUTION.md`, `KRINEIA.md`, `hummbl.repo.yaml`, or `CODEOWNERS`
- Any change to a protected invariant (Section 3)
- Any change to crosswalk schema definitions or control catalog structure
- Any change to coverage floor or CI enforcement
- Any release or version bump
- Any change to `pyproject.toml` that alters the dependency contract

## 7. Amendment

Changes to this constitution require: a PR, an ADR under `docs/adr/`, a KRINEIA receipt, and human approval (Reuben Bowlby). Breaking changes bump this constitution's version (SemVer) and trigger a fleet re-audit of all repos consuming this repo's outputs.
