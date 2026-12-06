"""Tests for CronGuard."""

from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path

from cronguard.cli import main
from cronguard.linter import lint_file
from cronguard.parser import explain_cron, next_runs


def test_next_runs_and_explain() -> None:
    start = datetime(2026, 12, 6, 7, 30, tzinfo=timezone.utc)
    runs = next_runs("0 8 * * *", count=2, start_from=start)
    assert len(runs) == 2
    assert runs[0].isoformat() == "2026-12-06T08:00:00+00:00"
    assert runs[1].isoformat() == "2026-12-07T08:00:00+00:00"
    assert "hour(s) [8]" in explain_cron("0 8 * * *")


def test_lint_yaml_detects_invalid_and_high_frequency(tmp_path: Path, capsys) -> None:
    wf = tmp_path / "ci.yml"
    wf.write_text(
        "on:\n  schedule:\n    - cron: '*/2 * * * *'\n    - cron: '99 * * * *'\n",
        encoding="utf-8",
    )
    report = lint_file(wf)
    ids = {f.rule_id for f in report.findings}
    assert {"CG000", "CG001"}.issubset(ids)

    rc = main(["lint", str(wf), "--fail-on-error", "--json"])
    assert rc == 1
    payload = json.loads(capsys.readouterr().out)
    assert payload["expressions_checked"] == 2
