# CronGuard

Zero-dependency cron expression validator, next-run simulator, plain-English explainer, and GitHub Actions schedule linter.

## Features

- **`explain`** — Validate 5-field cron expressions (including ranges, steps, lists, named days/months, and `@daily`/`@hourly` macros) and describe them in plain English.
- **`next`** — Simulate the next `N` UTC execution timestamps from any reference timestamp.
- **`lint`** — Scan crontab files or GitHub Actions workflow YAML files for invalid expressions, high-frequency `<5m` schedules (`CG001`), and colliding simultaneous schedules (`CG002`).
- **CI-ready** — Supports `--json` output and `--fail-on` exit codes.

## Installation

```bash
pip install -e .
```

## Usage

```bash
# Explain and simulate next 5 runs
cronguard explain "*/15 9-17 * * MON-FRI"
cronguard next "0 8 * * *" --count 5

# Lint workflow or crontab schedules
cronguard lint examples/schedules.cron --json
```

## CI Integration

A ready-to-use GitHub Actions workflow is included in [`docs/ci.yml`](docs/ci.yml).
