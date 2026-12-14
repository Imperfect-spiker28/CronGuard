#!/usr/bin/env bash
echo '### CronGuard Verification' >> "$GITHUB_STEP_SUMMARY"
pytest -q >> "$GITHUB_STEP_SUMMARY"
