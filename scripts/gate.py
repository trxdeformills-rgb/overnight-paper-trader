#!/usr/bin/env python3
"""Exit 0 and print should_run=true/false. Used so backup cron / queued runs no-op."""
import os, sys, datetime as dt
from zoneinfo import ZoneInfo

CT = ZoneInfo("America/Chicago")
now = dt.datetime.now(CT)
which = sys.argv[1] if len(sys.argv) > 1 else "first"
# workflow_dispatch can force a run (used by the smoke workflow, not by night jobs)
force = os.environ.get("GATE_FORCE", "").lower() in {"1", "true", "yes"}

def out(run, reason):
    print(f"now={now.strftime('%Y-%m-%d %H:%M:%S CT')} job={which} should_run={run} reason={reason}")
    print(f"SHOULD_RUN={'true' if run else 'false'}")
    # GitHub Actions output
    gh = os.environ.get("GITHUB_OUTPUT")
    if gh:
        with open(gh, "a") as f:
            f.write(f"should_run={'true' if run else 'false'}\n")
            f.write(f"reason={reason}\n")
    raise SystemExit(0)

if force:
    out(True, "forced")

h, m = now.hour, now.minute
if which == "first":
    # Launch window: 22:30 CT through 03:59 CT (covers early wait + late cron).
    in_window = (h > 22) or (h == 22 and m >= 30) or (h < 4)
    out(in_window, "in first-half window 22:30-03:59 CT" if in_window else "outside first-half window")
elif which == "second":
    in_window = (h > 4 or (h == 4 and m >= 0)) and (h < 7 or (h == 7 and m <= 10))
    out(in_window, "in second-half window 04:00-07:10 CT" if in_window else "outside second-half window")
else:
    out(False, f"unknown job {which}")
