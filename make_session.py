#!/usr/bin/env python3
"""Writes session.json for the coming/current night: 23:00 -> 07:00 America/Chicago.

Keeps an existing session if its end is still in the future (so the second
night job resumes the first job's $70-start state instead of wiping it).
Only deletes prior-night state when opening a genuinely new session window.
"""
import json, os, datetime as dt
from zoneinfo import ZoneInfo

CT = ZoneInfo("America/Chicago")
now = dt.datetime.now(CT)
HERE = os.path.dirname(os.path.abspath(__file__))
p = os.path.join(HERE, "session.json")

def window_for(now):
    end = now.replace(hour=7, minute=0, second=0, microsecond=0)
    if end <= now:
        end += dt.timedelta(days=1)
    start = end - dt.timedelta(hours=8)
    return start, end

def load(path):
    try:
        return json.load(open(path))
    except Exception:
        return None

existing = load(p) if os.path.exists(p) else None
if existing and existing.get("session_end_ct"):
    try:
        end_existing = dt.datetime.fromisoformat(existing["session_end_ct"]).replace(tzinfo=CT)
        if end_existing > now:
            print("session.json still current:", existing["session_start_ct"], "->", existing["session_end_ct"])
            raise SystemExit(0)
    except SystemExit:
        raise
    except Exception as e:
        print("ignoring unreadable session.json:", e)

start, end = window_for(now)
s = dict(
    session_start_ct=start.strftime("%Y-%m-%dT%H:%M:%S"),
    session_end_ct=end.strftime("%Y-%m-%dT%H:%M:%S"),
    min_liq_usd=int(os.environ.get("MIN_LIQ_USD", "15000")),
    start_balance=70.0,
    note="GitHub Actions run; same rules as night 2 ($15k liquidity floor, $70 start, paper only).",
)
# New night only: clear previous night's state so the bot starts fresh at $70.
# Never delete files if they already belong to this same window (resume / rerun).
state_path = os.path.join(HERE, "state.json")
same_window = False
if os.path.exists(state_path):
    st = load(state_path) or {}
    meta = st.get("meta") or {}
    same_window = (
        s["session_start_ct"] in str(meta.get("session_start", ""))
        or st.get("start_balance") is not None and str(meta.get("session_start", "")).startswith(s["session_start_ct"])
    )
if same_window:
    json.dump(s, open(p, "w"), indent=2)
    print("new session file written, existing state kept for", s["session_start_ct"], "->", s["session_end_ct"])
else:
    json.dump(s, open(p, "w"), indent=2)
    for name in ("state.json", "trades.log", "runtime_cache.json", "heartbeat", "recap.md", "bot.stdout"):
        fp = os.path.join(HERE, name)
        if os.path.exists(fp):
            os.remove(fp)
            print("cleared", name)
    print("new session:", s)
