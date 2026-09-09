# SCAVENGE.md — hummbl-compliance

## Status

**Active.** This repo is not archived. It is in BUILD FROM SKILLS extraction
status — the mapping logic exists in Claude Code skills and this repo is the
formalization target.

## Scavenge policy

This repo is **not** in scavenger mode. It is an active development target
within the HUMMBL fleet. Do not extract code from this repo to elsewhere;
instead, contribute crosswalk data and tooling implementations here.

## Valuable artifacts for extraction (inbound)

The following existing HUMMBL artifacts contain mapping logic that should be
extracted *into* this repo:

| Artifact | Location | What's there |
|---|---|---|
| `/nist-map` skill | Claude Code skills | NIST CSF 2.0 and NIST AI RMF mapping logic |
| `/iso-crosswalk` skill | Claude Code skills | ISO 27001 and ISO 42001 mapping logic |
| `/soc2-check` skill | Claude Code skills | SOC 2 Type II mapping logic |
| Agent-authorization crosswalk | `hummbl-framework-crosswalks/frameworks/agent-authorization/v0.1/crosswalk.jsonl` | 10+ rows mapping HUMMBL primitives to MCP, A2A, capability tokens |
| NIST AI RMF crosswalk | `hummbl-legal/research/2026-05-10-nist-ai-rmf-crosswalk.md` | 248 lines mapping HUMMBL paralegal governance to GOVERN/MAP/MEASURE/MANAGE |
| Standards crosswalk v0.1 | `provider-governance/founder-mode/docs/proposals/STANDARDS_CROSSWALK_v0.1_2026-04-09.md` | 8 HUMMBL capabilities mapped to NIST AI RMF, ISO 42001, EU AI Act, CMMC 2.0 |
| Federal gap analysis | `docs/federal-gap-analysis-v0.1.md` (this repo) | 20-repo audit, 10 highest-value gaps, conformance profiles |

## Scavenge priority (inbound)

1. `/nist-map` skill output — NIST CSF 2.0 + NIST AI RMF crosswalk data
2. `/soc2-check` skill output — SOC 2 Type II crosswalk data
3. `/iso-crosswalk` skill output — ISO 27001 + ISO 42001 crosswalk data
4. `hummbl-framework-crosswalks` agent-authorization JSONL — structured data template
5. EU AI Act mapping logic — complete the in-progress crosswalk
