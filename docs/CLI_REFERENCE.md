# CronGuard CLI Reference

## Help Output

```text
usage: cronguard [-h] {explain,next,lint} ...

Validate cron expressions, simulate future runs, and lint schedule files.

positional arguments:
  {explain,next,lint}
    explain            Validate and explain a cron expression
    next               Simulate the next N UTC run timestamps
    lint               Lint a crontab or GitHub Actions workflow YAML

options:
  -h, --help           show this help message and exit
```
