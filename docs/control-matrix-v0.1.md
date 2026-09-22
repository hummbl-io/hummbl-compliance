# Traceable Control Matrix v0.1 — GAP-10

**Status**: candidate
**Created**: 2026-09-22
**Data**: `schemas/controls/control-matrix-v0.1.jsonl` (53 rows)
**Sidecar**: `schemas/controls/control-matrix-v0.1.source.json`
**Format convention**: `hummbl-framework-crosswalks/frameworks/agent-authorization/v0.1/crosswalk.jsonl`

Converts the standards crosswalk v0.1 proposal
(`provider-governance/founder-mode/docs/proposals/STANDARDS_CROSSWALK_v0.1_2026-04-09.md`)
into a traceable control matrix. Each row is one link in the chain
**REQUIREMENT → CONTROL → IMPLEMENTATION → TEST → RESULT → EVIDENCE**
that federal readiness requires.

## Scope

9 HUMMBL governance primitives × 6 frameworks:

| Primitive | Control ID | Implementation | Status |
|---|---|---|---|
| tool_contract | HUMMBL-CTRL-TC-01 | `contract_enforcement.py` + `sandbox_contracts.py` + cross_repo_contract schema | implemented |
| admission_receipt | HUMMBL-CTRL-AR-01 | `kernel/admission_control.py` + admission_control schema | implemented |
| trace_contract | HUMMBL-CTRL-TR-01 | `kernel/receipt_engine.py` + `transition_receipt.py` | **partial** — no dedicated module |
| recovery_policy | HUMMBL-CTRL-RP-01 | `kernel/recovery_verifier.py` + recovery_verifier + rollback schemas | implemented |
| review_independence | HUMMBL-CTRL-RI-01 | `human_review_gate.py` + review-receipt schema | implemented |
| agent_attribution_evidence | HUMMBL-CTRL-AA-01 | agent_registry + signing_identity_registry + hummbl-bus `message_signing.py` | implemented |
| receipt | HUMMBL-CTRL-RC-01 | `kernel/receipt_engine.py` + `transition_receipt.py` + receipt schema + integrity monitor | implemented |
| kill_switch | HUMMBL-CTRL-KS-01 | `kill_switch.py` + sandbox kill-switch schema | implemented |
| circuit_breaker | HUMMBL-CTRL-CB-01 | `circuit_breaker.py` | implemented |

Implementation snapshot: `hummbl-governance` @ `86d70b3`,
`hummbl-bus` @ `085e196`. Test evidence: pytest suites green under the
air-gap harness run 2026-09-22 (3496 + 734 tests; see
`docs/air-gap-execution-receipt.md`, PR #14).

## Coverage

| Framework | Rows | Requirements covered |
|---|---|---|
| NIST AI RMF 1.0 | 10 | GOVERN-1.4/1.7/3.1/5.1, MAP-5.1, MEASURE-1.1/2.7, MANAGE-1.4/2.4/4.1 |
| NIST SP 800-53 R5 | 10 | AC-3, AC-6, AU-6, AU-9, AU-10, CM-3, CP-10, IR-4, SI-4, RA-3 |
| ISO/IEC 42001:2023 | 9 | Cl.6.1, 8.2, 8.3, 9.1, 10; Annex A.9.2, A.6.2.4, A.7.4, A.10.2 |
| NIST SSDF SP 800-218 | 8 | PO.5.1, PS.1.1, PS.3.1, PW.4.4, PW.6.1, PW.7.1, RV.1.1, RV.1.3 |
| CMMC 2.0 | 8 | AC.L2-3.1.1/3.1.2, AU.L2-3.3.1/3.3.3, IR.L2-3.6.1, SI.L2-3.14.6, CM.L2-3.4.1, SC.3.1.1 |
| EU AI Act | 8 | Art.9, 11, 12, 14, 15, 17, 26 (two Art-14 links) |

## Honest residuals (the `none` rows)

Two rows map to **no current control** — these are the matrix's most
valuable outputs because they name the real gaps:

- `nist-ssdf-800-218 / PS.3.1` (SBOM production) → **GAP-1**, open
- `cmmc-2.0 / SC.3.1.1` (FIPS-validated crypto for CUI) → **GAP-9**,
  evidence completed in PR #15; module not CMVP-validated

51 of 53 rows are `partial` by design: HUMMBL primitives provide the
technical mechanism; the organizational process half of each control
(policies, cadences, deployment configuration) is deployment scope, not
this codebase. That boundary is the point of the matrix — it makes the
unmet half explicit per row in `residual_gap`.

## do_not_infer

- Do not infer compliance certification from this matrix.
- Do not infer framework coverage is complete.
- Do not infer applicability independent of deployment role,
  jurisdiction, and scope (esp. EU AI Act, CMMC).

## Re-generation

The JSONL is authored data, not generated — update rows in place and bump
`source.json.row_count` and `framework_version`. Structural validation:
`tests/test_control_matrix.py`.
