"""Command-line interface for CronGuard."""

from __future__ import annotations

import argparse
import json
import sys
from datetime import datetime, timezone
from typing import List, Optional

from .linter import lint_file
from .parser import explain_cron, next_runs


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="cronguard",
        description="Validate cron expressions, simulate future runs, and lint schedule files.",
    )
    sub = parser.add_subparsers(dest="command", required=True)

    p_exp = sub.add_parser("explain", help="Validate and explain a cron expression")
    p_exp.add_argument("expression", help="5-field cron expression or macro")

    p_next = sub.add_parser("next", help="Simulate the next N UTC run timestamps")
    p_next.add_argument("expression", help="5-field cron expression or macro")
    p_next.add_argument("--count", type=int, default=5, help="Number of upcoming runs (default: 5)")
    p_next.add_argument("--from", dest="from_ts", default=None, help="ISO-8601 UTC start timestamp")
    p_next.add_argument("--json", action="store_true", help="Emit JSON output")

    p_lint = sub.add_parser("lint", help="Lint a crontab or GitHub Actions workflow YAML")
    p_lint.add_argument("file", help="Path to crontab or .yml workflow file")
    p_lint.add_argument("--fail-on-error", action="store_true", help="Exit 1 if any findings exist")
    p_lint.add_argument("--json", action="store_true", help="Emit JSON output")

    return parser


def main(argv: Optional[List[str]] = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    try:
        if args.command == "explain":
            print(explain_cron(args.expression))
            return 0

        if args.command == "next":
            start = (
                datetime.fromisoformat(args.from_ts.replace("Z", "+00:00"))
                if args.from_ts
                else datetime.now(timezone.utc)
            )
            runs = next_runs(args.expression, count=args.count, start_from=start)
            iso_runs = [r.isoformat() for r in runs]
            if args.json:
                print(json.dumps({"expression": args.expression, "runs": iso_runs}, indent=2))
            else:
                for ts in iso_runs:
                    print(ts)
            return 0

        if args.command == "lint":
            report = lint_file(args.file)
            if args.json:
                print(
                    json.dumps(
                        {
                            "expressions_checked": report.expressions_checked,
                            "findings": [
                                {
                                    "rule_id": f.rule_id,
                                    "severity": f.severity,
                                    "location": f.location,
                                    "expression": f.expression,
                                    "message": f.message,
                                }
                                for f in report.findings
                            ],
                        },
                        indent=2,
                    )
                )
            else:
                print(f"Checked {report.expressions_checked} schedule(s): {len(report.findings)} finding(s)")
                for f in report.findings:
                    print(f"[{f.severity}] {f.rule_id} {f.location} ({f.expression}) - {f.message}")

            if args.fail_on_error and report.findings:
                return 1
            return 0
    except (FileNotFoundError, ValueError) as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 2

    return 1


if __name__ == "__main__":
    raise SystemExit(main())
