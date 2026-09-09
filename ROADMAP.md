# hummbl-compliance Roadmap

This document outlines the strategic direction and technical evolution of
**hummbl-compliance**, the HUMMBL compliance crosswalk library.

---

## Current Status: v0.1 (BUILD FROM SKILLS)

**Focus:** Formalizing Claude Code skill mapping logic as structured crosswalk
data and implementing gap analysis tooling.

- ✅ README with extraction status and supported framework table
- ✅ CLAUDE.md with project conventions
- ✅ SECURITY.md with vulnerability reporting policy
- ✅ AGENTS.md with agent operating contract
- ✅ CI: Gitea Actions (`.gitea/workflows/ci.yml`) and GitHub Actions
  (`.github/workflows/ci.yml`) with docs lifecycle validation
- ✅ Federal gap analysis (`docs/federal-gap-analysis-v0.1.md`) identifying
  10 highest-value compliance gaps across 20 core HUMMBL repos
- ✅ Initial audit (`docs/AUDIT-2026-08-23.md`) documenting scaffold state
- ⬜ Crosswalk data files (JSON/YAML) for 6 mapped frameworks
- ⬜ `crosswalk_engine.py` — framework-to-framework mapping engine
- ⬜ `gap_analyzer.py` — automated gap analysis
- ⬜ `report_generator.py` — assessment report generation
- ⬜ Test suite
- ⬜ `schemas/` directory with crosswalk and control schemas

---

## Phase 1: Crosswalk Data Formalization

**Focus:** Extract mapping logic from skills into structured data files.

### v0.2.0: Core Crosswalks

- Formalize NIST CSF 2.0 crosswalk as structured JSON/YAML in
  `schemas/crosswalks/`
- Formalize NIST AI RMF crosswalk (GOVERN/MAP/MEASURE/MANAGE)
- Formalize SOC 2 Type II crosswalk (TSC categories)
- Define crosswalk schema (`schemas/crosswalk.schema.json`)
- Define HUMMBL control catalog (`schemas/controls/hummbl-controls.json`)
- Add validation tests for crosswalk data integrity

### v0.3.0: ISO + EU AI Act

- Formalize ISO 27001 crosswalk (Annex A controls)
- Formalize ISO 42001 crosswalk (AI management system clauses)
- Complete EU AI Act crosswalk (Articles 9-17, Annex III/IV)
- Add framework control index (`schemas/controls/framework-index.json`)

---

## Phase 2: Tooling Implementation

**Focus:** Build the three planned modules from the README.

### v0.4.0: Crosswalk Engine

- Implement `src/crosswalk_engine.py`
  - Load crosswalk data from `schemas/crosswalks/`
  - Map HUMMBL controls to framework controls (bidirectional)
  - Support multi-framework queries
  - Confidence score aggregation
- Add `pyproject.toml` with `[test]` extras
- Add unit tests for crosswalk engine

### v0.5.0: Gap Analyzer

- Implement `src/gap_analyzer.py`
  - Compare current repo state against crosswalk requirements
  - Identify missing controls, partial mappings, remediation priorities
  - Output structured gap reports (JSON)
  - Integrate with HUMMBL control catalog
- Add unit tests for gap analyzer

### v0.6.0: Report Generator

- Implement `src/report_generator.py`
  - Produce assessment reports from crosswalk data and gap analysis
  - Support JSON, Markdown, and HTML output formats
  - Template-based report generation
  - Per-framework and cross-framework summary views
- Add unit tests for report generator

---

## Phase 3: Framework Expansion

**Focus:** Add privacy frameworks and expand coverage.

### v0.7.0: Privacy Frameworks

- CCPA/CPRA crosswalk
- GDPR crosswalk
- Privacy-specific control mappings (data subject rights, breach notification)

### v0.8.0: Additional Frameworks

- CMMC 2.0 Level 2 crosswalk (from federal gap analysis)
- NIST SP 800-171 crosswalk
- NIST SSDF SP 800-218 crosswalk
- SLSA crosswalk (build levels)

---

## Phase 4: Integration & Automation

**Focus:** Connect with the broader HUMMBL fleet.

### v0.9.0: Fleet Integration

- Integrate with `hummbl-governance` ComplianceMapper (P9)
- Cross-reference `hummbl-framework-crosswalks` agent-authorization data
- Automated re-audit of 20 core repos against crosswalks
- Drift detection between crosswalk data and actual repo state

### v1.0.0: Production Release

- API stability guarantee
- Full documentation (methodology, gap-analysis, remediation)
- Example assessments for each supported framework
- Coverage metrics for all crosswalks
- PyPI publication (if applicable)

---

## Phase 5: Continuous Compliance

**Focus:** Keep crosswalks current as frameworks evolve.

- Framework version tracking (NIST CSF updates, EU AI Act implementing acts)
- Automated framework catalog updates
- Crosswalk version migration tooling
- Federal readiness conformance profile assessment
- Integration with RegulatorExport (P35) for evidence generation

---

_Copyright 2026 HUMMBL, LLC. All rights reserved._
