"""Schedule file and GitHub Actions workflow cron linter."""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from pathlib import Path
from typing import Dict, List

from .parser import next_runs, parse_cron

_GH_CRON_RE = re.compile(r"""^\s*-\s*cron:\s*['"]([^'"]+)['"]""")


@dataclass
class LintFinding:
    rule_id: str
    severity: str  # HIGH | MEDIUM | LOW
    location: str
    expression: str
    message: str


@dataclass
class LintReport:
    expressions_checked: int
    findings: List[LintFinding] = field(default_factory=list)


def extract_expressions(path: Path) -> List[tuple[int, str]]:
    """Extract (line_no, cron_expr) from a crontab or GitHub Actions YAML file."""
    lines = path.read_text(encoding="utf-8", errors="replace").splitlines()
    found: List[tuple[int, str]] = []
    is_yaml = path.suffix.lower() in (".yml", ".yaml")

    for idx, line in enumerate(lines, start=1):
        stripped = line.strip()
        if not stripped or stripped.startswith("#"):
            continue
        if is_yaml:
            m = _GH_CRON_RE.match(line)
            if m:
                found.append((idx, m.group(1).strip()))
        else:
            if stripped.startswith("@"):
                parts = stripped.split(None, 1)
                found.append((idx, parts[0]))
            else:
                parts = stripped.split()
                if len(parts) >= 5:
                    found.append((idx, " ".join(parts[:5])))
    return found


def lint_file(file_path: str | Path) -> LintReport:
    path = Path(file_path)
    if not path.exists():
        raise FileNotFoundError(f"File not found: {path}")

    items = extract_expressions(path)
    findings: List[LintFinding] = []
    seen_exprs: Dict[str, int] = {}

    for line_no, expr in items:
        loc = f"{path}:{line_no}"
        try:
            sched = parse_cron(expr)
        except ValueError as exc:
            findings.append(LintFinding("CG000", "HIGH", loc, expr, f"Invalid cron syntax: {exc}"))
            continue

        # Check high-frequency (< 5 min interval)
        runs = next_runs(expr, count=2)
        if len(runs) == 2:
            gap_mins = (runs[1] - runs[0]).total_seconds() / 60.0
            if gap_mins < 5.0:
                findings.append(
                    LintFinding(
                        "CG001",
                        "MEDIUM",
                        loc,
                        expr,
                        f"High-frequency schedule fires every {gap_mins:.0f} minute(s) (<5m minimum for GitHub Actions).",
                    )
                )

        if sched.expression in seen_exprs:
            findings.append(
                LintFinding(
                    "CG002",
                    "LOW",
                    loc,
                    expr,
                    f"Schedule collides with line {seen_exprs[sched.expression]} ({sched.expression}).",
                )
            )
        else:
            seen_exprs[sched.expression] = line_no

    return LintReport(expressions_checked=len(items), findings=findings)
