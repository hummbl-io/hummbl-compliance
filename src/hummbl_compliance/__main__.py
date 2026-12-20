"""CLI: python -m hummbl_compliance <command>.

Commands:
  analyze --repo PATH [--repo ...]   gap-analyze repo checkouts
  fleet --root DIR                   gap-analyze every checkout under DIR
  crosswalk PATH                     summarize a crosswalk.jsonl
  report --repo PATH [--format md|json] [--crosswalk PATH] [--out FILE]
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from .crosswalk_engine import Crosswalk
from .gap_analyzer import analyze_fleet, analyze_repo
from .report_generator import render_json, render_markdown


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="hummbl_compliance")
    sub = parser.add_subparsers(dest="command", required=True)

    p_analyze = sub.add_parser("analyze", help="gap-analyze one or more repo checkouts")
    p_analyze.add_argument("--repo", action="append", required=True, help="path to a repository checkout")

    p_fleet = sub.add_parser("fleet", help="gap-analyze every checkout under a directory")
    p_fleet.add_argument("--root", required=True, help="fleet root directory")

    p_cross = sub.add_parser("crosswalk", help="summarize a crosswalk.jsonl")
    p_cross.add_argument("path", help="path to crosswalk.jsonl")

    p_report = sub.add_parser("report", help="render an assessment report")
    p_report.add_argument("--repo", action="append", required=True)
    p_report.add_argument("--crosswalk", action="append", default=[], help="path to crosswalk.jsonl (repeatable)")
    p_report.add_argument("--format", choices=["md", "json"], default="md")
    p_report.add_argument("--out", help="write to file instead of stdout")

    args = parser.parse_args(argv)

    try:
        if args.command in ("analyze", "fleet"):
            if args.command == "analyze":
                assessments = [analyze_repo(r) for r in args.repo]
            else:
                assessments = analyze_fleet(args.root)
                if not assessments:
                    print(f"no repository checkouts under {args.root}", file=sys.stderr)
                    return 2
            for a in assessments:
                gaps = ", ".join(c.control for c in a.gaps) or "none"
                unassessed = ", ".join(a.unassessed) or "none"
                print(f"{a.repo}: {a.coverage:.0%} local artifact checks matched; gaps: {gaps}; unassessed: {unassessed}")
            return 0

        if args.command == "crosswalk":
            cw = Crosswalk.load(args.path)
            s = cw.summary()
            print(f"{s['framework']}: {s['rows']} rows, {s['source_refs']} source refs, "
                  f"{s['primitives']} primitives, {s['gaps']} gap rows")
            for t, n in sorted(s["mapping_types"].items()):
                print(f"  {t}: {n}")
            return 0

        assessments = [analyze_repo(r) for r in args.repo]
        crosswalks = [Crosswalk.load(p) for p in args.crosswalk]
        out = render_json(assessments, crosswalks) if args.format == "json" else render_markdown(assessments, crosswalks)
        if args.out:
            Path(args.out).write_text(out, encoding="utf-8")
            print(f"wrote {args.out}")
        else:
            print(out, end="")
        return 0
    except (ValueError, OSError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
