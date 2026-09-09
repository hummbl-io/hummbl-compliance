# DOCTRINE.md — hummbl-compliance

**Status:** v0.1
**Steward:** HUMMBL Research Institute

## 1. Thesis

hummbl-compliance is the canonical mapping between HUMMBL's governance
controls and major compliance frameworks — NIST CSF 2.0, NIST AI RMF, ISO 27001,
ISO 42001, EU AI Act, and SOC 2 Type II. The core bet is that compliance
crosswalks should be structured, traceable data — not prose documents or
one-off skill outputs. By formalizing the mapping logic that exists in Claude
Code skills (`/nist-map`, `/iso-crosswalk`, `/soc2-check`), this repo makes
gap analysis and remediation planning a repeatable, auditable process.

The repo is in **BUILD FROM SKILLS** extraction status. The mapping logic has
been proven in skill invocations across the HUMMBL fleet. This repo's job is to
extract that logic into maintained structured data (JSON/YAML crosswalk files)
and provide tooling for automated gap analysis, report generation, and
framework-to-framework mapping. The federal gap analysis
(`docs/federal-gap-analysis-v0.1.md`) identified that no unified, traceable
control matrix exists for HUMMBL's core governance primitives — this repo is
the remediation for that gap (GAP-10).

## 2. Conceptual vocabulary

- **Crosswalk** — a structured mapping from one framework's control
  identifiers to another's, with confidence scores and evidence sources.
- **HUMMBL control** — a governance primitive or capability in the HUMMBL
  ecosystem (e.g., kill switch, circuit breaker, delegation token, audit log)
  that maps to compliance framework controls.
- **Gap analysis** — the process of comparing current HUMMBL implementation
  state against crosswalk requirements to identify missing controls, partial
  mappings, and remediation priorities.
- **Framework** — a published compliance standard with a defined control
  catalog (NIST CSF 2.0, NIST AI RMF, ISO 27001, ISO 42001, EU AI Act,
  SOC 2 Type II).
- **Control identifier** — the canonical reference for a specific requirement
  within a framework (e.g., NIST CSF `PR.AC-1`, ISO 27001 `A.9.1.1`,
  SOC 2 `CC6.1`).
- **Traceable control matrix** — a data structure linking
  `REQUIREMENT → CONTROL → IMPLEMENTATION → TEST → RESULT → EVIDENCE` chains,
  as required by the federal readiness standard.
- **Extraction status** — the README field indicating the repo's implementation
  maturity: `BUILD FROM SKILLS` means mapping logic exists in skills but has
  not yet been formalized as structured data and tooling in this repo.

## 3. Design principles

1. **Structured data over prose.** Crosswalks are JSON/YAML data files, not
   documents. The data is the source of truth; reports are generated from it.
2. **Traceable by default.** Every mapping cites its source — a skill
   invocation, a published framework catalog, or an existing HUMMBL compliance
   artifact. Untraceable mappings are invalid.
3. **Stdlib-only, zero dependencies.** The tooling runs on Python 3.11+ with
   no third-party runtime deps, consistent with the HUMMBL fleet standard.
4. **Framework fidelity.** Crosswalk data must reflect the actual published
   control catalogs. Mappings must not invent or paraphrase control
   identifiers.
5. **Gap honesty.** Gap analysis must distinguish "mapped," "partially
   mapped," and "unmapped." Presenting partial coverage as full is a
   violation.
6. **Proven before shipped.** Mapping logic is extracted from skills only
   after it has been validated through real skill invocations.

## 4. Boundaries

hummbl-compliance provides crosswalk data and analysis tooling; it is not a
compliance certification body and does not issue attestations. It does not
define HUMMBL governance primitives — that is hummbl-governance's role. It
maps existing primitives to external frameworks. It does not run agents or
orchestrate governance actions. It does not produce legal opinions or
regulatory advice. It produces structured evidence that a compliance process
consumes. It is not a replacement for formal compliance assessment by an
accredited auditor.

## 5. Open questions

- How should crosswalk data stay current as frameworks evolve (NIST CSF 2.0
  updates, EU AI Act implementing acts, ISO 42001 amendments)?
- Should the traceable control matrix be JSONL (line-oriented, append-friendly)
  or YAML (human-readable, structured) — or both with a canonical format?
- How should partial mappings be represented — a confidence score, a coverage
  percentage, or a discrete enum (full/partial/none)?
- Should the gap analyzer integrate with hummbl-governance's compliance_mapper
  primitive, or remain independent to avoid coupling?
- What is the right cadence for re-auditing the 20 core HUMMBL repos against
  the crosswalk to detect drift?
