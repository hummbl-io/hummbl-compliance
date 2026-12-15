# HUMMBL Federal/Military Acceptance Standard — Gap Analysis v0.1

**Date:** 2026-08-26
**Standard:** `federal-military-acceptance-standard.md` + `federal-dod-funding-readiness-strategy.md`
**Scope:** 20 core HUMMBL repositories
**Method:** API audit of SBOM, commit signing, branch protection, threat models, releases, tests, offline tests, provenance attestations across core repos. Cross-referenced against existing compliance artifacts (NIST AI RMF crosswalk, standards crosswalk v0.1, air-gapped governance rule, DFARS test plan, FIPS 140-2 template, IL4/IL5 evidence packet).

---

## Audit Matrix (20 Core Repos)

| Repo | SBOM in CI | Signed commits | Required reviews | Release | Tests | Offline tests | Provenance |
|------|-----------|---------------|-----------------|---------|-------|--------------|------------|
| hummbl-governance | No | No | No | Yes | Yes | No | No |
| hummbl-bus | No | No | No | No | Yes | No | No |
| hummbl-agent | No | No | No | Yes | Yes | Yes | Yes |
| mcp-server | No | No | No | Yes | Yes | No | No |
| hummbl-library | No | No | No | No | Yes | No | No |
| hummbl-clp | No | No | No | No | Yes | No | No |
| base120 | No | No | No | Yes | Yes | No | No |
| hummbl-transparency | No | Yes | 0 | Yes | Yes | No | No |
| arbiter | No | No | No | Yes | Yes | No | No |
| governed-compression | No | No | No | Yes | Yes | No | No |
| hummbl-security-auditor | No | No | 1 | No | Yes | No | No |
| hummbl-compliance | No | No | No | No | Yes | No | No |
| hummbl-framework-crosswalks | No | No | No | No | No | No | No |
| hummbl-response-objects | No | No | No | No | No | No | No |
| hummbl-agent-sdk | No | No | No | No | No | No | No |
| hummbl-foundry | No | Yes | No | No | No | No | No |
| hummbl-cli | No | Yes | No | No | No | No | No |
| hummbl-eval | No | No | No | No | Yes | No | No |
| hummbl-quality | No | No | No | No | Yes | No | No |
| apex-nexus | No | No | No | No | Yes | Yes | Yes |

**Summary:** 0/20 repos have SBOM in CI. 3/20 have signed commits. 1/20 has required reviews. 0/20 have reproducible build docs. 0/20 have provenance attestations.

---

## Existing Compliance Artifacts (Not Fabricated)

These were verified by reading the actual files:

1. **NIST AI RMF Crosswalk** (248 lines) — `hummbl-legal/research/2026-05-10-nist-ai-rmf-crosswalk.md` — maps HUMMBL paralegal governance overlay to GOVERN/MAP/MEASURE/MANAGE. Status: partial — covers paralegal use case, not core governance primitives.

2. **Standards Crosswalk v0.1** — `provider-governance/founder-mode/docs/proposals/STANDARDS_CROSSWALK_v0.1_2026-04-09.md` — maps 8 HUMMBL capabilities to NIST AI RMF, ISO 42001, EU AI Act, CMMC 2.0. Status: proposal, not traceable control matrix. The doc itself says "Recommended Next Step: Convert this proposal into a traceable control matrix."

3. **Air-Gapped Governance Rule** (240 lines) — `agents/rules/air-gapped-governance.md` — maps NIST SP 800-53 (AC-19, MP-5, AU-2, AU-6, CM-6, CM-7, SI-2, SC-7(21)), DoD RMF CIN Overlay, FIPS 140-2/140-3, ISO 27001:2022. Status: rule file with mappings, not deployed and verified environment.

4. **DFARS Air-Gapped Federal/Defense Test Plan** (379 lines) — `hummbl-legal/research/air-gapped-federal-defense-test-plan.md` — maps NIST 800-171, CMMC 2.0 Level 2, DFARS 252.204-7012, EO 14110. Includes external dependency audit. Status: readiness document, not executed — no execution receipt.

5. **FIPS 140-2 Evidence Collection Template** (272 lines) — `provider-governance/founder_mode/docs/compliance/evidence-template-fips-140-2.md` — full template for module classification, N/A designations, validation certificate. Status: template, not completed for any actual module.

6. **IL4/IL5 Air Gap Evidence Packet** (171 lines) — `oss/docs/artifacts/EVIDENCE_PACKET_il4_il5_air_gap_claim.md` — claim decomposition, surface verification sweep, external source basis. Status: draft — explicitly states "does not establish federal readiness."

7. **Defense AI Assurance Receipts PRD** (109 lines) — `provider-governance/founder-mode/docs/governance/PRD-defense-ai-assurance-receipts.md` — 6 product surfaces for defense-adjacent AI assurance. Status: draft PRD, not implemented.

8. **Federal Wedge BD Strategy** (136 lines) — `hummbl-strategy/partnerships/federal-wedge-bd.md` — partner targets (Coalfire, Carahsoft, Telos, GuidePoint), SBIR path, 90-day action plan. Status: strategy doc, no BD activity executed.

9. **NIST RFI Response** (33KB) — `provider-governance/founder-mode/docs/nist-rfi-final.md` — submitted to NIST-2025-0035. Status: submitted.

10. **CMMC Blog Post** (114 lines) — `hummbl-dev/docs/research/ai-slop-crisis/blog/defense-federal-cmmc-ai-governance.md` — CMMC 2.0 Level 2 practice-to-primitive mapping (AU-2, AU-3, AC-2, SC-7, SI-4, CM-2). Status: published content, not certifiable evidence.

11. **Agent-Authorization Crosswalk** — `hummbl-framework-crosswalks/frameworks/agent-authorization/v0.1/crosswalk.jsonl` — 10+ rows mapping HUMMBL primitives to MCP, A2A, capability tokens, Arcade.dev. Status: implemented as structured data with confidence scores and do_not_infer boundaries.

12. **hummbl-compliance repo** — README describes gap_analyzer.py, report_generator.py, crosswalk_engine.py. **src/ contains only .gitkeep** — the described tooling does not exist.

13. **SBOM generation skill** — `agents/skills/sbom-generate/SKILL.md` — generates SPDX or CycloneDX from project dependencies. Status: skill exists, not wired into any CI pipeline.

14. **Container scan skill** — `agents/skills/container-scan/SKILL.md` — scans Docker/OCI images with optional SBOM output. Status: skill exists, not wired into CI.

15. **Krineia** — `hummbl-io/krineia` (internal repo — fleet members only) — cryptographic receipt system for skill invocations (4538KB repo). Status: exists, not mapped to SLSA/in-toto/Sigstore.

---

## Ten Highest-Value Gaps

### GAP-1: SBOM generation not wired into CI
**Classification:** SUPPLY_CHAIN
**Applicable standards:** NIST SSDF SP 800-218 (PS.3.1), EO 14028, NTIA SBOM minimum elements, CMMC 2.0 (CM.2.137), SLSA Build L2
**Mandatory/benchmark:** MANDATORY for federal software procurement under EO 14028. BENCHMARK for SLSA L2.
**Current state:** 0/20 core repos generate SBOMs in CI. The `sbom-generate` skill exists but is not invoked by any workflow.
**Evidence:** API audit of `.github/workflows/` across 20 repos — no workflow file matches "sbom".
**Remediation:** Add a `sbom.yml` workflow to each core repo that invokes the sbom-generate skill logic (parse manifest, resolve versions, enrich metadata, output SPDX/CycloneDX). Attach SBOM artifact to GitHub release. Start with hummbl-governance, hummbl-bus, hummbl-agent.
**Effort:** Medium — skill logic exists, needs workflow wiring and per-repo manifest detection.

### GAP-2: Commit signing absent on 17/20 core repos
**Classification:** SECURITY + SUPPLY_CHAIN
**Applicable standards:** NIST SSDF SP 800-218 (PS.1.1), SLSA Build L2 (provenance attestation), NIST SP 800-53 (AU-10 non-repudiation), CMMC 2.0 (AU.2.3.2)
**Mandatory/benchmark:** MANDATORY for SLSA L2+ and federal supply chain integrity. BENCHMARK for NIST SSDF.
**Current state:** Only hummbl-transparency, hummbl-foundry, hummbl-cli have signed commits. The air-gapped governance rule requires commit signing.
**Evidence:** API audit of latest commit `verification.verified` field across 20 repos — 17 returned `false`.
**Remediation:** Configure GPG or SSH commit signing for the `hummbl-agent` and `hummbl-dev` service accounts. Enforce signed commits via branch protection `required_signatures` on core repos.
**Effort:** Low-Medium — GitHub supports commit signing via GPG/SSH keys; branch protection enforcement is an API call.

### GAP-3: Branch protection lacks required reviews on 19/20 repos
**Classification:** AUTHORITY + SECURITY
**Applicable standards:** NIST SSDF SP 800-218 (PW.7.1 — review changes before approval), NIST SP 800-53 (CM-3 change control), CMMC 2.0 (CM.2.3.1), DoD DevSecOps guidance
**Mandatory/benchmark:** MANDATORY for federal software development. Separation of duties is a core RMF control.
**Current state:** Only hummbl-security-auditor has 1 required review. 19/20 repos allow solo merges.
**Evidence:** API audit of `branches/main/protection` — 19 repos returned `required_reviews: null`.
**Remediation:** Enable `required_pull_request_reviews` with minimum 1 approving review on all core repos. Note: this requires a second reviewer — Reuben remains merge authority but review must come from a second party (hummbl-agent service account or a trusted reviewer).
**Effort:** Low — API call per repo. Process change is the real cost (every PR needs a reviewer).

### GAP-4: hummbl-compliance tooling does not exist
**Classification:** EVIDENCE + INTEROPERABILITY
**Applicable standards:** NIST AI RMF (GOVERN 5 — policies for AI system inventory), ISO 42001 (clause 6.1 — risk assessment), EU AI Act (Art. 11 — technical documentation)
**Mandatory/benchmark:** BENCHMARK for federal readiness — the tooling would automate crosswalk gap analysis.
**Current state:** `hummbl-compliance` README describes `gap_analyzer.py`, `report_generator.py`, `crosswalk_engine.py` in `src/`. The `src/` directory contains only `.gitkeep`.
**Evidence:** API check of `repos/hummbl-io/hummbl-compliance/contents/src` — returns `[{"name": ".gitkeep"}]`.
**Remediation:** Implement the three described modules. Start with `crosswalk_engine.py` (load crosswalk.jsonl data from hummbl-framework-crosswalks, map HUMMBL controls to framework controls). Then `gap_analyzer.py` (compare current repo state against crosswalk requirements). Then `report_generator.py` (produce assessment report).
**Effort:** High — three Python modules from scratch, but the crosswalk data and requirements are already documented.

### GAP-5: No reproducible build documentation
**Classification:** REPRODUCIBILITY + SUPPLY_CHAIN
**Applicable standards:** SLSA Build L3 (reproducible builds), NIST SSDF SP 800-218 (PW.6.1 — verify build), in-toto framework
**Mandatory/benchmark:** MANDATORY for SLSA L3. BENCHMARK for federal verification.
**Current state:** 0/20 repos document how to reproduce a build from source. No repo has a `BUILD.md` or reproducibility instructions.
**Evidence:** No `BUILD.md` or `reproducibility` file found in any core repo contents listing.
**Remediation:** For each core repo, add a `BUILD.md` documenting: pinned dependencies, lockfile usage, exact build commands, expected output hashes, and verification instructions. Start with stdlib-only repos (hummbl-governance, hummbl-bus, base120) since they have zero third-party runtime dependencies — reproducibility is trivially achievable.
**Effort:** Low for stdlib-only repos (no dependency resolution needed). Medium for repos with npm/pip dependencies.

### GAP-6: No standalone threat model documents
**Classification:** SECURITY + DOCUMENTATION
**Applicable standards:** NIST SP 800-53 (RA-3 — security assessment), NIST SSDF SP 800-218 (PO.5.1 — threat modeling), DoD RMF (Step 3 — security assessment), CISA Secure by Design
**Mandatory/benchmark:** MANDATORY for RMF/ATO. MANDATORY for NIST SSDF. BENCHMARK for CISA Secure by Design.
**Current state:** "Threat model" is mentioned in 10+ docs across the org but no repo has a dedicated `THREAT_MODEL.md` or `docs/threat-model.md` as described in the standard's required evidence artifacts.
**Evidence:** Code search for "threat model" returns mentions in AGENTS.md files and research docs, not standalone threat model documents.
**Remediation:** Create `docs/threat-model.md` for each core repo covering: assets, adversaries, attack surfaces, trust boundaries, threat scenarios, mitigations, residual risk. Start with hummbl-governance (the governance kernel) and hummbl-bus (the coordination bus).
**Effort:** Medium per repo — requires actual security analysis, not documentation templating.

### GAP-7: Air-gap proof track not executed
**Classification:** DDIL + EVIDENCE
**Applicable standards:** DoD RMF CIN Overlay, NIST SP 800-53 (SC-7(21) — isolation), DISA SRG IL4/IL5, DoD Zero Trust
**Mandatory/benchmark:** MANDATORY for the DDIL capability claim. The standard says "Create evidence, not just architecture diagrams."
**Current state:** The DFARS test plan (379 lines) has a dependency audit classifying 9 categories but no execution receipt. The air-gap governance rule defines Levels 0-5 but no component has been tested against them. The IL4/IL5 evidence packet explicitly states "does not establish federal readiness."
**Evidence:** DFARS test plan section 3.1 has the dependency classification but no section labeled "Execution Results" or "Test Receipt."
**Remediation:** Execute the air-gap test plan on Anvil. For each stdlib-only component (hummbl-governance, hummbl-bus, base120): disconnect from network, run test suite, generate governance receipts, verify offline operation, document results as `docs/air-gap-execution-receipt.md`. Target Level 2 (Offline Capable) for core primitives, Level 3 (Air-Gapped) for hummbl-bus.
**Effort:** Medium — Anvil is available as reference environment. stdlib-only repos should work offline by design. The work is generating the evidence, not fixing the architecture.

### GAP-8: No provenance attestations (SLSA/in-toto/Sigstore)
**Classification:** SUPPLY_CHAIN + EVIDENCE
**Applicable standards:** SLSA Build L2+ (provenance attestation), in-toto framework, Sigstore (cosign), NIST SSDF SP 800-218 (PS.2.1 — provenance)
**Mandatory/benchmark:** MANDATORY for SLSA L2+. BENCHMARK for federal supply chain security under EO 14028.
**Current state:** SLSA, in-toto, and Sigstore are referenced in prior-art docs (`execution-receipts/docs/prior-art.md`, `ai-source-verification/docs/prior-art.md`) but not implemented. No repo generates SLSA provenance attestations or signs artifacts with Sigstore.
**Evidence:** Code search for "SLSA OR in-toto OR sigstore" returns prior-art docs and research notes, not workflow files or attestation configs.
**Remediation:** Add SLSA provenance generation to CI workflows using `slsa-github-generator`. Sign release artifacts with Sigstore/cosign. Map HUMMBL execution receipts to in-toto attestation format. Start with hummbl-governance releases.
**Effort:** Medium — SLSA generator is a GitHub Action. Sigstore/cosign is well-documented. The mapping of HUMMBL receipts to in-toto is research work.

### GAP-9: FIPS 140-2 evidence template not completed for any module
**Classification:** SECURITY + EVIDENCE
**Applicable standards:** FIPS 140-2/140-3, NIST SP 800-53 (SC-13 — cryptographic protection), CMMC 2.0 (SC.3.1.1)
**Mandatory/benchmark:** MANDATORY for federal crypto modules. BENCHMARK for CMMC L2.
**Current state:** The FIPS 140-2 evidence template (272 lines) exists but no actual module has been assessed. The air-gapped governance rule maps FIPS 140-2 applicability for software-only modules (Section 4.5 Physical Security N/A, Section 4.6 Operational Environment N/A).
**Evidence:** Template file exists at `provider-governance/founder_mode/docs/compliance/evidence-template-fips-140-2.md` with all fields as `[PLACEHOLDER]`.
**Remediation:** Complete the template for the hummbl-bus HMAC-SHA256 module (the primary cryptographic primitive in the governance stack). Document: module classification (software-only), N/A designations (4.5, 4.6), applicable security requirement areas, key management approach. Note: FIPS 140-2 validation requires CMVP testing — this is documentation of applicability, not validation itself.
**Effort:** Low-Medium — the template is comprehensive, the module is well-understood (HMAC-SHA256 via Python stdlib `hmac` module).

### GAP-10: Standards crosswalk is a proposal, not a traceable control matrix
**Classification:** EVIDENCE + INTEROPERABILITY
**Applicable standards:** NIST AI RMF, NIST SSDF SP 800-218, NIST SP 800-171, CMMC 2.0, ISO 42001, EU AI Act
**Mandatory/benchmark:** MANDATORY for federal readiness — the standard requires `REQUIREMENT → CONTROL → IMPLEMENTATION → TEST → RESULT → EVIDENCE` chains.
**Current state:** The standards crosswalk v0.1 is a proposal mapping 8 capabilities to 4 frameworks. The NIST AI RMF crosswalk covers the paralegal use case. The agent-authorization crosswalk has structured JSONL data. But no unified, traceable control matrix exists for the core governance primitives.
**Evidence:** Standards crosswalk doc says "Recommended Next Step: Convert this proposal into a traceable control matrix with: control identifier, HUMMBL capability owner, evidence artifact type, framework references, residual gaps, applicability notes by deployment type."
**Remediation:** Build the traceable control matrix as structured data (JSONL or YAML). For each HUMMBL primitive (tool_contract, admission_receipt, trace_contract, recovery_policy, review_independence, agent_attribution_evidence, receipt, kill_switch, circuit_breaker): map to NIST AI RMF subcategory, NIST SSDF practice, NIST 800-53 control, CMMC practice, ISO 42001 clause. Include: implementation status, evidence artifact path, test reference, residual gap.
**Effort:** High — requires reading every framework's control catalog and mapping each HUMMBL primitive. The agent-authorization crosswalk JSONL is the template format.

---

## Classification Summary

| Gap | Classification | Mandatory/Benchmark | Effort |
|-----|---------------|-------------------|--------|
| GAP-1: SBOM in CI | SUPPLY_CHAIN | MANDATORY (EO 14028) | Medium |
| GAP-2: Commit signing | SECURITY + SUPPLY_CHAIN | MANDATORY (SLSA L2) | Low-Medium |
| GAP-3: Required reviews | AUTHORITY + SECURITY | MANDATORY (NIST SSDF) | Low (process cost is real) |
| GAP-4: Compliance tooling | EVIDENCE + INTEROPERABILITY | BENCHMARK | High |
| GAP-5: Reproducible builds | REPRODUCIBILITY + SUPPLY_CHAIN | MANDATORY (SLSA L3) | Low (stdlib) / Medium (deps) |
| GAP-6: Threat models | SECURITY + DOCUMENTATION | MANDATORY (RMF/ATO) | Medium per repo |
| GAP-7: Air-gap proof track | DDIL + EVIDENCE | MANDATORY (DDIL claim) | Medium |
| GAP-8: Provenance attestations | SUPPLY_CHAIN + EVIDENCE | MANDATORY (SLSA L2+) | Medium |
| GAP-9: FIPS 140-2 evidence | SECURITY + EVIDENCE | MANDATORY (federal crypto) | Low-Medium |
| GAP-10: Traceable control matrix | EVIDENCE + INTEROPERABILITY | MANDATORY (federal readiness) | High |

---

## Remediation Priority Order

Ordered by: mandatory first, then by effort-to-impact ratio.

1. **GAP-2 (commit signing)** — Low effort, mandatory, unblocks SLSA L2
2. **GAP-3 (required reviews)** — Low effort, mandatory, but requires process change
3. **GAP-1 (SBOM in CI)** — Medium effort, mandatory, skill already exists
4. **GAP-5 (reproducible builds)** — Low effort for stdlib repos, mandatory for SLSA L3
5. **GAP-7 (air-gap proof track)** — Medium effort, mandatory for DDIL claim, Anvil available
6. **GAP-9 (FIPS 140-2 evidence)** — Low-medium effort, template exists
7. **GAP-6 (threat models)** — Medium effort per repo, mandatory for RMF
8. **GAP-8 (provenance attestations)** — Medium effort, mandatory for SLSA L2+
9. **GAP-10 (traceable control matrix)** — High effort, mandatory for federal readiness
10. **GAP-4 (compliance tooling)** — High effort, benchmark (automates GAP-10)

---

## Conformance Profile Assessment

Per the funding strategy's progressive profiles:

| Profile | Current Status | Blocker |
|---------|---------------|---------|
| PUBLIC HUMMBL | Partially met — OSS, Apache 2.0, SECURITY.md, LICENSE, CI exists | Missing: SBOM, reproducible builds, threat models |
| FEDERAL-READY HUMMBL | Not met | Missing: provenance attestations, traceable control matrix, commit signing, required reviews |
| CUI-READY HUMMBL | Not met | Missing: NIST 800-171 control implementation, FIPS 140-2 evidence, air-gap execution receipt |
| DOD-READY HUMMBL | Not met | Missing: CMMC assessment, RMF documentation, Zero Trust architecture, separation of duties |
| DISCONNECTED HUMMBL | Partially met — stdlib-only architecture, zero telemetry, Anvil as reference env | Missing: execution receipt, Level 2-5 proof track evidence |

---

## Do-Not-Infer

- This audit does not claim HUMMBL is federal-ready.
- This audit does not claim any specific compliance certification.
- This audit does not claim the existing crosswalks are complete or accurate.
- This audit does not establish that HUMMBL would pass a federal technical evaluation.
- This audit identifies gaps between current state and the acceptance standard. Closing gaps is not the same as achieving acceptance.
