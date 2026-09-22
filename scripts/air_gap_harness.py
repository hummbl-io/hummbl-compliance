"""Air-gap test harness — runs a command with process-level egress isolation.

Mechanism, honestly bounded: injects a ``sitecustomize.py`` via PYTHONPATH that
wraps ``socket.socket.connect*`` to allow loopback destinations only and log
every refused outbound attempt to a JSONL file. Proxy env vars are pointed at a
dead loopback address as defense in depth for urllib/requests-style traffic.

This is *process-level* isolation evidence — Level 2 (Offline Capable). It is
not physical disconnection and does not satisfy Level 3 (Air-Gapped), which
requires host-level network separation (firewall rules, disabled interfaces)
beyond this harness's authority.

Usage:
    python air_gap_harness.py --repo <path> --name <label> -- <command ...>
"""

from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
import tempfile
import time
from datetime import datetime, timezone
from pathlib import Path

SITECUSTOMIZE = '''\
"""sitecustomize injected by air_gap_harness: refuse non-loopback egress."""
import json
import os
import socket
import time

_LOG = os.environ.get("AIRGAP_LOG", "")

_orig_connect = socket.socket.connect
_orig_connect_ex = socket.socket.connect_ex
_orig_create_connection = socket.create_connection

_LOOPBACK = {"127.0.0.1", "::1", "localhost"}


def _allowed(address):
    try:
        host = address[0]
    except (TypeError, IndexError):
        return False
    return host in _LOOPBACK or (isinstance(host, str) and host.startswith("127."))


def _record(address):
    if not _LOG:
        return
    try:
        with open(_LOG, "a", encoding="utf-8") as fh:
            fh.write(json.dumps({
                "ts": time.time(),
                "pid": os.getpid(),
                "target": str(address),
            }) + "\\n")
    except OSError:
        pass


def _guarded_connect(self, address):
    if _allowed(address):
        return _orig_connect(self, address)
    _record(address)
    raise OSError(f"air-gap harness refused outbound connection to {address!r}")


def _guarded_connect_ex(self, address):
    if _allowed(address):
        return _orig_connect_ex(self, address)
    _record(address)
    return 111  # ECONNREFUSED


def _guarded_create_connection(address, *a, **kw):
    if _allowed(address):
        return _orig_create_connection(address, *a, **kw)
    _record(address)
    raise OSError(f"air-gap harness refused outbound connection to {address!r}")


socket.socket.connect = _guarded_connect
socket.socket.connect_ex = _guarded_connect_ex
socket.create_connection = _guarded_create_connection
'''

DEAD_PROXY = "http://127.0.0.1:1"
PROXY_VARS = ("HTTP_PROXY", "HTTPS_PROXY", "http_proxy", "https_proxy", "ALL_PROXY", "all_proxy")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--repo", required=True, help="repository checkout to test")
    parser.add_argument("--name", help="component label (default: repo dir name)")
    parser.add_argument("--log", help="append result JSON to this file")
    parser.add_argument("command", nargs=argparse.REMAINDER, help="test command after --")
    args = parser.parse_args(argv)

    command = [c for c in args.command if c != "--"]
    if not command:
        command = [sys.executable, "-m", "pytest", "tests/", "-q"]

    repo = Path(args.repo).resolve()
    if not repo.is_dir():
        print(f"error: not a directory: {repo}", file=sys.stderr)
        return 2

    guard_dir = Path(tempfile.mkdtemp(prefix="airgap-sitecustomize-"))
    (guard_dir / "sitecustomize.py").write_text(SITECUSTOMIZE, encoding="utf-8")
    log_path = guard_dir / "refused-egress.jsonl"

    env = dict(os.environ)
    env["AIRGAP_LOG"] = str(log_path)
    env["PYTHONPATH"] = str(guard_dir) + os.pathsep + env.get("PYTHONPATH", "")
    # Keep loopback bypass intact — emptying NO_PROXY would send even 127.0.0.1
    # traffic through the dead proxy and break in-process test servers.
    env["NO_PROXY"] = env["no_proxy"] = "127.0.0.1,localhost,::1"
    for var in PROXY_VARS:
        env[var] = DEAD_PROXY

    sha = subprocess.run(
        ["git", "-C", str(repo), "rev-parse", "HEAD"],
        capture_output=True, text=True, check=False,
    ).stdout.strip()

    started = datetime.now(timezone.utc)
    t0 = time.monotonic()
    proc = subprocess.run(command, cwd=repo, env=env, capture_output=True, text=True, check=False)
    duration = time.monotonic() - t0

    refused = []
    if log_path.is_file():
        for line in log_path.read_text(encoding="utf-8").splitlines():
            try:
                refused.append(json.loads(line))
            except json.JSONDecodeError:
                continue

    tail = (proc.stdout + proc.stderr).strip().splitlines()[-8:]
    result = {
        "component": args.name or repo.name,
        "repo_path": str(repo),
        "git_sha": sha,
        "command": command,
        "isolation": "process-level egress guard (sitecustomize socket wrap) + dead-proxy env",
        "isolation_boundary": "refuses non-loopback TCP/UDP connect attempts in-process and in Python children; not physical disconnection",
        "started_at": started.isoformat(),
        "duration_s": round(duration, 1),
        "exit_code": proc.returncode,
        "egress_attempts_refused": len(refused),
        "egress_targets": sorted({r["target"] for r in refused}),
        "output_tail": tail,
    }
    print(json.dumps(result, indent=2))
    if args.log:
        Path(args.log).parent.mkdir(parents=True, exist_ok=True)
        with open(args.log, "a", encoding="utf-8") as fh:
            fh.write(json.dumps(result) + "\n")
    return proc.returncode


if __name__ == "__main__":
    raise SystemExit(main())
