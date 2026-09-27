# FIPS 140-2 Evidence — hummbl-bus HMAC-SHA256 Module

**Compliance Domain**: FIPS 140-2 (Security Requirements for Cryptographic Modules)
**Module ID**: hummbl-bus-hmac-sha256
**Module Name**: hummbl-bus message signing subsystem
**Module Version**: git SHA `085e19612b834cae0e8200deba587718ee0f5ad9` (hummbl-io/hummbl-bus)
**Vendor / Manufacturer**: HUMMBL, LLC (open source)
**Assessment Date**: 2026-09-22
**Assessor**: devin (agent) — code-level assessment, not CMVP laboratory testing

> **Critical boundary**: FIPS 140-2 compliance is conferred only by CMVP
> validation certificate. This document is a gap-analysis assessment of the
> module's actual cryptographic construction against the standard's
> requirement areas. It is evidence for remediation planning, not a
> validation claim.

---

## FIPS 140-2 Applicability Documentation

### Module Classification

**Module Type**: Software
**Module Implementation**: Software-only / Non-Modifiable Operational Environment
(assessed as a Python package; the cryptographic boundary is
`src/hummbl_bus/message_signing.py`, `bus_manager.py::_derive_key`, and
`bridge_server.py` SHA-256 ledger hashing)

### Not Applicable Designations

**Section 4.5 (Physical Security)**:
- [x] N/A — Software-only module (no physical protection mechanisms)

**Rationale**: The module is a pure-Python software package; physical
security requirements apply to hardware modules only.

**Section 4.6 (Operational Environment)**:
- [x] Applicable — General operational environment (CPython on
  Windows/Linux/macOS hosts)

### Applicability Summary

**Overall Applicability**: Partial Applicability

**Applicable Security Requirement Areas**:
- [x] 4.1 Cryptographic Module Specification
- [x] 4.2 Cryptographic Module Ports and Interfaces
- [x] 4.3 Roles, Services, and Authentication
- [x] 4.4 Finite State Model
- [ ] 4.5 Physical Security — N/A (software-only)
- [x] 4.6 Operational Environment
- [x] 4.7 Cryptographic Key Management
- [ ] 4.8 EMI/EMC — N/A (software-only)
- [x] 4.9 Self Tests
- [x] 4.10 Design Assurance
- [ ] 4.11 Mitigation of Other Attacks — partially applicable (timing only)

---

## Cryptographic Module Validation Certificate

### Validation Information

**Validation Certificate Number**: NONE — module is not CMVP-validated
**Validation Date**: N/A
**Validation Expiration**: N/A
**Validation Level**: N/A (would target Level 1 as a software module)
**Testing Laboratory**: N/A
**CMVP Status**: Not submitted

### Cryptographic Backend

The module delegates all primitives to CPython's stdlib, which links
OpenSSL. Host backend observed: **OpenSSL 3.5.7 (9 Jun 2026)** via
`ssl.OPENSSL_VERSION`. `ssl.HAS_FIPS` is absent — no FIPS mode flag.
OpenSSL 3.5.x is not a CMVP-validated module version; OpenSSL's validated
FIPS provider covers specific 3.0.x/3.1.x releases under 140-3 certificates.

**Finding**: Even where the underlying library version held a certificate,
use of a validated backend does not make this module validated — FIPS
140-2 validates the module, not the library it calls.

---

## Key Management Records

### Key Generation

**Key Generation Method**: Approved-equivalent — `secrets.token_bytes(32)`
(OS CSPRNG; BCryptGenRandom on Windows, getrandom/urandom on Linux)
produces 256-bit HMAC keys. Deterministic per-identity keys are derived as
`HMAC-SHA256(master_secret, identity_id)` in
`bus_manager.py::_derive_key` — a single-shot HKDF-like extract, not a
full HKDF (no expand step, no salt).

**Key Generation Entropy**: Sufficient (256 bits from OS CSPRNG)
**Key Generation Date**: Runtime — keys generated/derived at call time
**Key Generation Actor**: `BusIdentity`/`BusManager` at identity registration

**Key Generation Evidence**:
- [x] Key generation procedure documented (`message_signing.py:18-25`,
  `bus_manager.py:123-137`)
- [x] Key generation entropy verified (256-bit CSPRNG output)
- [ ] Key generation protected during process — partial: keys exist as
  process memory; no secure-erasure on destruction (Python has no reliable
  memory zeroization)

### Key Storage

**Storage Method**: Configuration — master secret supplied to `BusManager`
at construction; per-identity secrets held in memory and/or persisted in
the identity registry per repo configuration
**Storage Location**: Host filesystem (bus directory), access-controlled
by OS permissions
**Storage Protection**: Access-controlled (OS file ACLs); no HSM/TPM
integration; no at-rest key encryption beyond host filesystem protections

**Key Storage Evidence**:
- [x] Storage location documented
- [ ] Storage protection verified — OS ACLs only; no cryptographic
  wrapping at rest
- [x] Access controls implemented (OS-level; application-level relies on
  bus directory permissions)

### Key Distribution

**Distribution Method**: Manual/out-of-band — secrets are provisioned to
bus participants outside the bus protocol; no in-protocol key exchange
**Distribution Date**: Per-deployment
**Distribution Actor**: Operator
**Distribution Recipients**: Registered bus identities

**Key Distribution Evidence**:
- [x] Distribution channel documented (out-of-band provisioning)
- [ ] Distribution integrity verified — no in-band integrity check on
  provisioning path
- [x] Recipients documented (identity registry)

### Key Destruction

**Destruction Date**: N/A — no key-lifecycle termination procedure exists
**Destruction Method**: Not implemented — Python GC reclaims key material;
no explicit zeroization
**Destruction Actor**: N/A
**Destruction Verification**: Not verified

**Key Destruction Evidence**:
- [ ] Destruction method documented — **finding: none exists**
- [ ] Destruction verified
- [ ] No remnants detected

---

## Self-Test Records

### Self-Test Requirements

- [ ] Power-on self-tests — **not implemented**; module performs no
  cryptographic self-test at import/init
- [ ] Conditional self-tests — not implemented
- [ ] Software/firmware load integrity tests — not implemented (no
  module-signature check on load)
- [ ] Continuous random number generator tests — delegated to OS CSPRNG
- [~] Known-answer tests — **partial**: `tests/test_message_signing.py`
  contains a deterministic-signature test (fixed inputs → expected output)
  and tamper-detection tests, run in CI, not at module power-on

### Self-Test Results

| Self-Test Type | Test Date | Test Result | Evidence Reference |
|---------------|-----------|-------------|-------------------|
| Deterministic signature (KAT-like) | 2026-09-22 | Pass | `tests/test_message_signing.py::test_sign_payload_is_deterministic` |
| Tamper detection | 2026-09-22 | Pass | `tests/test_message_signing.py::test_verify_signature_detects_tampering` |
| Secret length (32 bytes) | 2026-09-22 | Pass | `tests/test_message_signing.py::test_generate_secret_is_32_bytes` |
| Power-on crypto self-test | — | Not implemented | — |

### Self-Test Summary

**Overall Self-Test Status**: Functional tests passing (734 tests green
under air-gap harness, 2026-09-22 — see `docs/air-gap-execution-receipt.md`,
hummbl-compliance PR #14); FIPS-required power-up/conditional self-tests
absent.

---

## Design Assurance

### Design Documentation

**Module Specification**: `src/hummbl_bus/message_signing.py` docstrings;
canonical form documented: `timestamp|sender|recipient|msg_type|sorted-json|nonce`
**Module Ports and Interfaces**: `sign_payload()` / `verify_signature()` /
`generate_secret()`; bus write/read paths in `bus_manager.py`
**Roles, Services, and Authentication**: identities registered via
`BusManager.register_identity`; authentication is possession-of-HMAC-key
(symmetric, no role separation)
**Finite State Model**: Implicit — no formal FSM document exists

### Design Review

**Design Review Date**: 2026-09-22 (this assessment)
**Design Reviewers**: devin (agent)
**Design Review Findings**: Algorithms are FIPS-approved (HMAC per FIPS
198-1, SHA-256 per FIPS 180-4); construction is sound (canonical
serialization, constant-time compare via `hmac.compare_digest`, nonce +
300 s TTL replay protection via `NonceTracker`); missing FIPS-specific
machinery (self-tests, key zeroization, formal FSM, CMVP validation).
**Design Review Status**: Conditionally Approved — sound construction,
not a validated module

---

## Mitigation of Other Attacks

**Attack Types Addressed**:
- [x] Side-channel attacks — timing only: `hmac.compare_digest` provides
  constant-time signature comparison (`message_signing.py:120`)
- [x] Other: replay attacks — per-message nonce + TTL window
  (`NonceTracker`, `message_signing.py:178-259`)
- [ ] Differential power analysis — N/A (software module)
- [ ] TEMPEST — N/A
- [ ] Fault injection — not addressed

---

## Compliance Assessment Summary

| Security Requirement Area | Implementation Status | Assessment Result | Evidence Reference |
|-------------------------|----------------------|------------------|-------------------|
| 4.1 Cryptographic Module Specification | Implemented | Compliant (design) | `message_signing.py`, `bus_manager.py` |
| 4.2 Cryptographic Module Ports and Interfaces | Implemented | Compliant (design) | `bus_manager.py` write/read paths |
| 4.3 Roles, Services, and Authentication | Partial | Non-Compliant | no role separation; single symmetric-key service |
| 4.4 Finite State Model | Partial | Non-Compliant | implicit states; no FSM doc |
| 4.5 Physical Security | N/A | N/A | software-only |
| 4.6 Operational Environment | Partial | Non-Compliant | general-purpose OS, no FIPS mode (`ssl.HAS_FIPS` absent) |
| 4.7 Cryptographic Key Management | Partial | Non-Compliant | no zeroization, no destruction procedure, at-rest protection is OS ACL only |
| 4.8 EMI/EMC | N/A | N/A | software-only |
| 4.9 Self Tests | Partial | Non-Compliant | CI KAT-like tests exist; no power-on/conditional self-tests |
| 4.10 Design Assurance | Implemented | Compliant (design) | docstrings, this assessment |
| 4.11 Mitigation of Other Attacks | Partial | Partial | constant-time compare; replay nonce |

### Overall Assessment

**Compliance Status**: **Non-Compliant** (as expected for a non-validated
module — FIPS 140-2 compliance requires CMVP validation, which cannot be
self-declared)

**Compliance Percentage**: ~40% of applicable requirement areas met at
design level; 0% at validation level (no CMVP certificate).

**Critical Findings**:
- Module uses FIPS-approved algorithms correctly (HMAC-SHA256 per FIPS
  198-1, SHA-256 per FIPS 180-4) — the gap is *validation and lifecycle
  machinery*, not algorithm choice.
- No power-on or conditional self-tests; CI functional tests are the only
  correctness evidence.
- No key zeroization or destruction procedure; Python cannot guarantee
  memory erasure.
- Underlying OpenSSL 3.5.7 is not a CMVP-validated module version; no
  FIPS mode is enabled.
- No formal finite-state-model or ports/interfaces document beyond
  docstrings.

**Recommendations**:
- For federal/CMMC L2 contexts: route signing through a CMVP-validated
  module (e.g., a FIPS-mode OpenSSL 3.0.x provider build, or platform
  CNG on Windows) rather than relying on this code path as-is.
- Add a module-import known-answer test (sign fixed vector, verify
  expected digest, refuse to operate on mismatch) — cheap, raises 4.9
  coverage materially.
- Document key provisioning and destruction procedures in the operator
  runbook even if the module cannot enforce them.
- Track FIPS 140-3 (140-2 cert issuance ended 2022-05; new submissions
  go to 140-3).

---

## FIPS 140-3 Migration Path

**FIPS 140-3 Status**: Not applicable to this module today — no CMVP
submission exists for either standard
**Migration Target Date**: N/A — gated on the federal-readiness decision
(whether hummbl-bus deployments enter ATO scope)
**Migration Planning**: If federal scope activates, the path is backend
substitution (validated OpenSSL FIPS provider or CNG) plus a thin module
wrapper — the `sign_payload`/`verify_signature` interface is already
narrow enough to make that swap small.

---

## Signatures

**Assessor Signature**: devin-agent-assessment (unsigned — agent-produced
evidence; AO signature required before this document is used in any formal
package)
**Assessor Date**: 2026-09-22

**AO Signature**: [PENDING — operator]
**AO Date**: [PENDING]

---

## Pliny Standard for Evidence Quality

| Check | Question | Status |
|-------|----------|--------|
| **Observed Directly** | Was this evidence collected by direct observation, not inferred or reported secondhand? | [x] YES — direct source inspection of `message_signing.py`, `bus_manager.py`, `bridge_server.py`, `tests/test_message_signing.py` at SHA `085e196` |
| **Source Reliability** | Is the primary source documented and reachable? | [x] PRIMARY — hummbl-io/hummbl-bus source at pinned SHA |
| **Cross-Referenced** | Has this finding been confirmed by a second independent method or assessor? | [ ] NO — single-assessor code review; test-suite pass (734 tests, air-gap receipt) corroborates function but not compliance |
| **Doubt Noted** | Are there any assumptions, gaps, or reasons to doubt this evidence? | [x] MINOR — key-at-rest storage detail depends on deployment config not fully visible from source; assessment covers the code path, not any specific deployment |
| **HMAC Verified** | Is the evidence integrity protected by HMAC-SHA256 or equivalent? | [ ] NO — git-commit integrity only |
| **Temporal Validity** | Is this evidence still valid as of the assessment date? | [x] YES — generated 2026-09-22 against current HEAD |

---

## Related Documents

- Template: `provider-governance/founder_mode/docs/compliance/evidence-template-fips-140-2.md`
- Air-gap receipt: `docs/air-gap-execution-receipt.md` (hummbl-compliance PR #14)
- Gap issue: hummbl-io/hummbl-compliance#9
