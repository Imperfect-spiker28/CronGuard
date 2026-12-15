#!/usr/bin/env bash
set -euo pipefail
echo 'Running CronGuard checks'
pytest -q
