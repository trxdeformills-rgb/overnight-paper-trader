#!/usr/bin/env python3
"""Write a short in-progress smoke session; does not touch tonight's session.json."""
import json, os, datetime as dt
from zoneinfo import ZoneInfo
CT = ZoneInfo("America/Chicago")
now = dt.datetime.now(CT)
start = now - dt.timedelta(minutes=1)
end = now + dt.timedelta(minutes=20)
s = dict(
    session_start_ct=start.strftime("%Y-%m-%dT%H:%M:%S"),
    session_end_ct=end.strftime("%Y-%m-%dT%H:%M:%S"),
    min_liq_usd=15000,
    start_balance=70.0,
    note="SMOKE TEST only; not the overnight session.",
)
json.dump(s, open("smoke-session.json", "w"), indent=2)
os.makedirs("smoke-out", exist_ok=True)
print(s)
