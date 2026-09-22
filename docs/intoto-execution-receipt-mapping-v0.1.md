# in-toto ↔ HUMMBL Execution Receipt Mapping v0.1

GAP-8 artifact (hummbl-io/hummbl-compliance#8). Maps the HUMMBL
execution-receipt packet format (`execution-receipts` repo,
`schemas/execution-receipts-v0.1.json`) onto the in-toto Statement v1
envelope with an SLSA Provenance v1 predicate — the attestation format
already emitted by `actions/attest-build-provenance` in
`oss/.github/workflows/publish-pypi.yml`.

Status: **candidate** (not canonical until reviewed). Sources:
in-toto Statement spec (`github.com/in-toto/attestation` — `spec/v1/statement.md`),
SLSA Provenance v1 (`slsa.dev/spec/v1.0/provenance`), and the receipt
schema cited above.

## Why in-toto

in-toto is the envelope Sigstore, GitHub `attest-build-provenance`, and
the SLSA ecosystem converge on: a signed Statement binding a `subject`
(digested artifacts) to a `predicate` (what is asserted about them).
HUMMBL receipts carry the same triple — hashed inputs/outputs, the
command that transformed them, and a verification chain — so the mapping
is structural, not translational.

## Envelope

| in-toto Statement v1 | HUMMBL receipt source |
|---|---|
| `_type` | Constant `https://in-toto.io/Statement/v1` |
| `subject[]` | `receiptContract.outputs[]` — `path` → `name`, `digest.value` → `digest.sha256` |
| `predicateType` | `https://slsa.dev/provenance/v1` for build receipts; `https://hummbl.dev/attestations/execution/v0.1` (proposed) for general execution receipts |
| `predicate` | Mapped per table below |

## Predicate (SLSA Provenance v1)

| in-toto field | HUMMBL receipt source | Notes |
|---|---|---|
| `buildDefinition.buildType` | Constant for the pipeline (e.g. `https://hummbl.dev/buildtypes/python-wheel/v1`) | Identifies which HUMMBL build contract produced the statement |
| `buildDefinition.externalParameters` | `receiptContract.command` — `argv`, `cwd`, `shell` | The invocable parameters |
| `buildDefinition.internalParameters` | `environment.fingerprint` | Hash-locked build env (oss `requirements-build.lock` digest) |
| `buildDefinition.resolvedDependencies[]` | `receiptContract.inputs[]` — `path` → `uri`, `digest` → `digest` | Content-addressed inputs map 1:1 |
| `runDetails.builder.id` | `environment.runner` + `environment.host` | Builder identity |
| `runDetails.metadata.invocationId` | `receiptContract.executionId` | |
| `runDetails.metadata.startedOn`/`finishedOn` | `authority.assertedAt` (receipt has one timestamp; a future receipt version should split start/finish) | **Gap** — noted below |
| `runDetails.byproducts[]` | `verificationChain[]` entries mapped to evidence artifacts | Verification results ride as byproducts |

## Fields with no in-toto home

| HUMMBL field | Disposition |
|---|---|
| `packetStatus` (`candidate`/`canon`) | HUMMBL governance posture — keep in a `https://hummbl.dev/attestations/execution/v0.1` extension predicate; not part of SLSA provenance |
| `authority.posture` | Same — governance extension |
| `receiptManifest` (title/scope) | Maps to `predicate.buildDefinition.buildType` semantics or annotation metadata |
| `receiptRequirements[]` | Human-readable contract text — embed under `runDetails.metadata.extension` or publish alongside |
| `exitStatus` | `runDetails.metadata.extension` (SLSA does not encode exit codes; a failed build should not produce a release attestation anyway) |

## Gaps in the receipt format for in-toto parity

1. **No start/finish timestamps** — `assertedAt` is a single point.
   SLSA provenance consumers expect `startedOn`/`finishedOn`.
   Receipt schema v0.2 should add `executionWindow`.
2. **Builder id is freeform** — in-toto expects a URI-shaped builder id.
   Proposed: `https://hummbl.dev/builders/<host>/<runner>` URN.
3. **Verification chain is prose** — `method`/`evidence` are strings;
   for machine-verifiable attestations these should become typed
   (e.g. `method: "sha256-recompute"` → a defined check enum).

## Relationship to the live pipeline

`oss` `publish-pypi.yml` already emits GitHub-issued in-toto provenance
(`actions/attest-build-provenance`, SLSA predicate, signed via Sigstore
keyless OIDC) for every `python/*/v*` tag. This mapping is for the
*HUMMBL-issued* layer: receipts produced by HUMMBL tooling (bus posts,
execution harnesses, audit runs) can be wrapped as signed in-toto
Statements and verified with the same toolchain (`cosign verify-blob-attestation`,
`gh attestation verify`), giving fleet-internal artifacts the same
attestation surface as published releases.

## Honest scope

- GitHub's `attest-build-provenance` provenance satisfies **SLSA Build
  L2** (hosted builder, signed provenance, OIDC-bound identity). It does
  **not** satisfy L3 (hardened/isolated builds — requires
  `slsa-framework/slsa-github-generator` or GitHub-hosted attested
  builders; `slsa-framework/*` is not currently in the org allowed-actions
  list — operator allowlist decision pending).
- A self-generated in-toto statement over a HUMMBL receipt is
  **L1-level** provenance (self-attested) unless the signing identity is
  bound to a trusted builder. This doc defines the format; it does not
  claim a level.
