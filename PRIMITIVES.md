# PRIMITIVES.md — hummbl-compliance

**Version:** v0.1
**Extraction status:** BUILD FROM SKILLS
**Implemented modules:** 0 (planned)
**Supported frameworks:** 6 mapped, 2 planned

This document is the canonical reference for all hummbl-compliance modules and
crosswalk data. The repo is in BUILD FROM SKILLS status — the mapping logic
exists in Claude Code skills and existing HUMMBL compliance artifacts, but has
not yet been formalized as structured data and tooling in this repo.

---

## Planned Modules

### Tooling (src/)

| ID | Module | Description | Status |
|---|---|---|---|
| M1 | `crosswalk_engine.py` | Framework-to-framework mapping engine. Loads crosswalk data from `schemas/crosswalks/`, maps HUMMBL controls to framework controls, supports bidirectional lookup. | Planned |
| M2 | `gap_analyzer.py` | Automated gap analysis. Compares current HUMMBL implementation state against crosswalk requirements. Identifies missing controls, partial mappings, and remediation priorities. | Planned |
| M3 | `report_generator.py` | Assessment report generation. Produces structured reports from crosswalk data and gap analysis output. Supports multiple formats (JSON, Markdown, HTML). | Planned |

### Crosswalk Data (schemas/crosswalks/)

| ID | Framework | Status | Source |
|---|---|---|---|
| X1 | NIST CSF 2.0 | Mapped | `/nist-map` skill, NIST Cybersecurity Framework 2.0 |
| X2 | NIST AI RMF | Mapped | `/nist-map` skill, NIST AI 100-1 (2023) |
| X3 | ISO 27001 | Mapped | `/iso-crosswalk` skill, ISO/IEC 27001:2022 |
| X4 | ISO 42001 | Mapped | `/iso-crosswalk` skill, ISO/IEC 42001:2023 |
| X5 | EU AI Act | In progress | Regulation (EU) 2024/1689 |
| X6 | SOC 2 Type II | Mapped | `/soc2-check` skill, AICPA TSC 2017 |
| X7 | CCPA/CPRA | Planned | — |
| X8 | GDPR | Planned | — |

### Control Catalog (schemas/controls/)

| ID | Catalog | Description | Status |
|---|---|---|---|
| C1 | HUMMBL Control Catalog | Structured representation of HUMMBL governance primitives and capabilities, keyed by primitive ID (P1-P52 from hummbl-governance). | Planned |
| C2 | Framework Control Index | Index of all framework control identifiers referenced in crosswalks, with canonical names and descriptions. | Planned |

---

## Crosswalk Mapping Schema

Each crosswalk entry follows this structure (planned schema in
`schemas/crosswalk.schema.json`):

```
{
  "framework": "nist-csf-2.0",
  "control_id": "PR.AC-1",
  "control_title": "Identity and Credential Management",
  "hummbl_control": "P6 identity / P7 delegation",
  "confidence": "full",           // full | partial | none
  "evidence_source": "/nist-map skill invocation 2026-08-20",
  "implementation_status": "mapped",
  "residual_gap": null,
  "notes": "HUMMBL AgentRegistry maps to PR.AC-1 identity verification; DelegationToken maps to credential management."
}
```

---

## Framework Coverage Matrix

| Framework | Total Controls | Mapped | Partial | Unmapped | Coverage |
|---|---|---|---|---|---|
| NIST CSF 2.0 | — | — | — | — | Pending data |
| NIST AI RMF | — | — | — | — | Pending data |
| ISO 27001 | — | — | — | — | Pending data |
| ISO 42001 | — | — | — | — | Pending data |
| EU AI Act | — | — | — | — | In progress |
| SOC 2 Type II | — | — | — | — | Pending data |
| CCPA/CPRA | — | — | — | — | Not started |
| GDPR | — | — | — | — | Not started |

> Coverage counts will be populated once crosswalk data is formalized as
> structured JSON/YAML files. The existing skill outputs provide the mapping
> logic; this repo's task is to extract them into queryable data.

---

## HUMMBL Primitive Mapping Sources

Crosswalk mappings reference HUMMBL governance primitives by their P-number
from `hummbl-governance/PRIMITIVES.md`. The primary primitives mapped to
compliance frameworks include:

| Primitive | ID | Compliance Relevance |
|---|---|---|
| KillSwitch | P1 | NIST CSF (PR.IP-12), SOC 2 (CC7.4), ISO 27001 (A.17.1.2) |
| CircuitBreaker | P2 | NIST CSF (PR.IP-12), SOC 2 (CC7.4) |
| CostGovernor | P5 | NIST AI RMF (MEASURE-2.8) |
| Identity | P6 | NIST CSF (PR.AC-1), ISO 27001 (A.9.1.1), SOC 2 (CC6.1) |
| Delegation | P7 | NIST CSF (PR.AC-4), ISO 27001 (A.9.4.4) |
| AuditLog | P8 | NIST CSF (PR.PT-1), SOC 2 (CC7.2), ISO 27001 (A.12.4.1), GDPR (Art. 30) |
| ComplianceMapper | P9 | NIST AI RMF (GOVERN-1.1), ISO 42001 (clause 6.1) |
| SchemaValidator | P13 | NIST CSF (PR.IP-1) |
| Governance Kernel | P25-P26 | NIST AI RMF (GOVERN), ISO 42001 (clause 5-10) |
| Contestability | P31 | EU AI Act (Art. 14 — human oversight) |
| RegulatorExport | P35 | EU AI Act (Annex IV, V, XI), SOC 2, ISO 42001 |

> These mappings are derived from the federal gap analysis
> (`docs/federal-gap-analysis-v0.1.md`) and skill invocation outputs. They will
> be formalized as structured crosswalk data in Phase 1 of the roadmap.

---

## See also

- `docs/federal-gap-analysis-v0.1.md` — 20-repo gap analysis identifying the
  traceable control matrix gap (GAP-10)
- `docs/AUDIT-2026-08-23.md` — initial repo audit documenting the scaffold state
- `hummbl-governance/PRIMITIVES.md` — canonical HUMMBL primitive reference
- `hummbl-framework-crosswalks` — related repo with agent-authorization crosswalk data
