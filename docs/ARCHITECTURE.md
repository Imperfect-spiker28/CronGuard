# CronGuard Architecture

## Source Modules

- `src/cronguard/__init__.py`
- `src/cronguard/cli.py`
- `src/cronguard/linter.py`
- `src/cronguard/parser.py`

## Design Principles
- Zero external runtime dependencies (Python standard library only where applicable).
- Deterministic exit codes (`0` pass, non-zero fail) for CI/CD integration.
- Machine-readable JSON output alongside human-readable terminal summaries.
