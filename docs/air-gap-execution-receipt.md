# Air-Gap Execution Receipt — GAP-7

**Test date:** 2026-09-22 (UTC)
**Host:** Anvil (canonical execution host)
**Executor:** devin (agent), unprivileged — no admin rights on host
**Harness:** `scripts/air_gap_harness.py` (this repo)
**Raw results:** JSONL receipts emitted per run; fields per component listed below.

## Isolation method and honest boundary

The harness injects a `sitecustomize.py` via `PYTHONPATH` that wraps
`socket.socket.connect` / `connect_ex` / UDP `sendto`-class outbound paths to
allow loopback destinations only, and logs every refused non-loopback attempt
to a JSONL file. Dead-proxy environment variables
(`HTTP_PROXY`/`HTTPS_PROXY`/`ALL_PROXY` -> `127.0.0.1:9`) provide
defense-in-depth for urllib/requests-style traffic; `NO_PROXY` preserves
loopback bypass so in-process test servers keep working.

**This is process-level egress isolation, not physical disconnection.** It
refuses non-loopback TCP/UDP connect attempts in the test process and in
Python child processes. It does not satisfy Level 3 (Air-Gapped), which
requires host-level network separation (firewall rules, disabled interfaces)
that was unavailable on this host (admin check returned `False`). Results are
a test receipt, not a federal-readiness or certification claim.

## Results

### hummbl-governance (`oss/packages/python/hummbl-governance`)

- Git SHA: `86d70b3dfe409d95750981f94f2754dc7f6b0b55`
- Command: `python -m pytest tests/ -q`
- Result: **3496 passed, 3 skipped, 4 errors** — exit 1
- Refused egress attempts: 0
- Errors: all four in `tests/test_release_artifact.py`
  (`test_wheel_includes_runtime_data_files[source|sdist]`,
  `test_console_script_entry_modules_are_in_wheel[source|sdist]`).
  These invoke `pip wheel` / `python -m build`, which fetch the build backend
  under pip's build isolation. This is a genuine air-gap finding: the
  **runtime** is fully offline-capable; **building release artifacts** is
  network-dependent by design.
- Classification: **Level 2 — Offline Capable**

### hummbl-bus (`PROJECTS/hummbl-bus`)

- Git SHA: `085e19612b834cae0e8200deba587718ee0f5ad9`
- Command: `python -m pytest tests/ -q`
- Result: **734 passed, 3 subtests passed** — exit 0
- Refused egress attempts: **1** — `('bus.hummbl-dev.com', 443)`
  (guard refused it; suite still passed — proves isolation is real, not vacuous)
- Classification: **Level 2 — Offline Capable**

### base120 (`PROJECTS/base120`)

- Git SHA: `0bfec2c9241f618007d090d550eefa440e2c3b03`
- Command: `python -m pytest tests/ -q`
- Result: **1322 passed** — exit 0
- Refused egress attempts: 0
- Classification: **Level 2 — Offline Capable**

## Isolation verification

- The hummbl-bus run demonstrates the guard intercepting a live outbound
  connect attempt (`bus.hummbl-dev.com:443`) and the suite passing anyway.
- hummbl-governance's loopback-dependent HTTP test
  (`situation_daemon` radar) passes under the guard — loopback preserved,
  external egress refused.
- `hummbl-bus` append-only logging and HMAC signing paths execute entirely
  offline (full suite green under guard).

## Known limitations

1. Process-level isolation only — a subprocess that is not Python (or that
   strips `PYTHONPATH`) would not be guarded. No such subprocesses were
   observed in these suites, but the receipt does not prove their absence
   beyond the logged runs.
2. Level 3 (Air-Gapped) is **not achieved** and cannot be claimed: host-level
   separation requires admin elevation that was unavailable. Escalation path:
   operator runs the same harness with firewall rules denying outbound, or on
   a physically disconnected host.
3. Release-artifact builds (`pip wheel`, `python -m build`) require network
   for build-backend fetch under default build isolation. Offline build would
   need `--no-build-isolation` with pre-installed backends — noted as a
   finding, not remediated here.

## Verdict

| Component | Level achieved | Level 3 | Evidence |
|---|---|---|---|
| hummbl-governance | **2 — Offline Capable** | not attempted (no admin) | 3496 pass, 0 egress, 4 build-isolation errors |
| hummbl-bus | **2 — Offline Capable** | not attempted (no admin) | 734 pass, 1 egress refused + suite green |
| base120 | **2 — Offline Capable** | not attempted (no admin) | 1322 pass, 0 egress |

The issue's Level-3 target for hummbl-bus is **blocked on operator elevation**:
either admin rights on Anvil to configure firewall/interface isolation, or a
dedicated air-gapped host. The harness and receipt format are ready to re-run
under either condition.
