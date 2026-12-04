# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project

A single-file, standard-library-only CLI (`cloudbyte_report.py`) that reads CloudByte's access log, joins it to a staff roster, and prints a plain-text activity report. It is built up feature by feature as part of a Python bootcamp chapter (see README.md for the feature history).

## Commands

```bash
source .venv/bin/activate              # venv lives in the project folder (laptop only)
python3 cloudbyte_report.py            # defaults: --logs cloudbyte_access.log --userfile users.csv
python3 cloudbyte_report.py --user alice -v
ruff check cloudbyte_report.py         # ruff is installed in .venv; no config file, defaults apply
```

There is no test suite. Behaviour is checked by regenerating the report and diffing it against a saved one:

```bash
python3 cloudbyte_report.py > /tmp/new-report.txt && diff baseline-report.txt /tmp/new-report.txt
```

`baseline-report.txt`, `laptop-report.txt` and `host-report.txt` are reference outputs (git-ignored). Any change that alters stdout will show up in this diff, so keep report output byte-identical unless a change to the output is intended.

## Constraints

- **Python 3.9 compatibility is required.** The deployment host (AWS EC2) runs Python 3.9.25; the laptop runs 3.13. Don't use newer syntax/stdlib features (e.g. `match`, `X | Y` type unions at runtime, `tomllib`), so both machines produce the same report.
- **Standard library only.** `requirements.txt` is intentionally empty; nothing gets installed on the host.
- On the host the script runs from cron (`0 7 * * *`, `CRON_TZ=Europe/Berlin`), with stdout going to `report.txt` and stderr to `cron-report.err`. Report content belongs on stdout; diagnostics go through `logging` (stderr).
- Never read or commit `*.pem`, `*.key`, `*.env` (see `.gitignore` and `.claude/settings.json` deny rules).

## Architecture

- Argument parsing and `logging.basicConfig` run at **module level** (on import), before `main()`. Functions other than `main()` don't depend on `args`.
- `main()` loads `users.csv` into a `username -> department` dict, then parses each log line with the `LOG_LINE` regex into a dict (`date`, `time`, `user`, `action`, `path`, `status`). Malformed lines are skipped with a warning; an empty result exits with status 1.
- Every report section follows the same pattern: optionally filter `log_lines` with a list comprehension, then call `count_and_rank(records, get_key)` with one of the small `get_*` key functions. It returns `(count, key)` pairs sorted by count descending, then name (`by_count_then_name`).
- Department views reuse the per-user pairs: `total_and_rank(user_pairs, dept_of)` rolls user counts up into department totals. A user in the log but missing from `users.csv` raises `KeyError` there.
- "Failed requests" means status `404` or `500`.
- The header's time span uses the first and last records in file order, so it assumes the log is chronologically sorted.

Log line format:

```
2026-06-15T08:42:13 alice login "/auth/login" 200
```
