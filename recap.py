#!/usr/bin/env python3
"""Writes recap.md from state.json (idempotent; safe to run any time)."""
import json, os, datetime as dt
from zoneinfo import ZoneInfo
CODE = os.path.dirname(os.path.abspath(__file__))
B = os.environ.get("PAPER_OUT_DIR") or CODE
import sys
SP = os.path.join(B, "state.json")
if not os.path.exists(SP):
    open(os.path.join(B, "recap.md"), "w").write("# Overnight paper-trading recap\n\nNO SCAN CYCLES RAN: state.json was never written (box likely suspended for the whole window). Start balance $70.00 = end balance $70.00, 0 trades.\n")
    print("recap.md written (no state)"); sys.exit(0)
st = json.load(open(SP))
T = st["closed_trades"]
now = dt.datetime.now(ZoneInfo("America/Chicago")).strftime("%Y-%m-%d %H:%M CT")
start, end_cash, eq = st["start_balance"], st["cash"], st["equity"]
L = [f"# Overnight paper-trading recap (SIMULATED - no real trades)", "", f"Generated {now}. Session {st['meta']['started_at']} -> {st['meta']['session_end']}. Status: **{st['status']}** {st.get('status_reason','')}", ""]
L += ["## Balance", f"- Start balance: ${start:.2f}", f"- End balance (cash): ${end_cash:.2f}", f"- End equity (incl. any open): ${eq:.2f}",
      f"- Net P/L: ${eq-start:+.2f} ({(eq/start-1)*100:+.1f}%)", f"- Peak equity: ${st['peak_equity']:.2f} | max drawdown from peak: {st['max_drawdown_pct']:.1f}%",
      f"- Drawdown pause triggered: {'YES - ' + st.get('status_reason','') if st['entries_paused'] else 'no'}", ""]
L += ["## Trades", f"- Total trades (closed positions): {len(T)} | wins {st['wins']} / losses {st['losses']}" + (f" | win rate {st['wins']/len(T)*100:.0f}%" if T else ""),
      f"- Open positions at recap time: {len(st['open_positions'])}"]
if T:
    b = max(T, key=lambda t: t["pnl_usd"]); w = min(T, key=lambda t: t["pnl_usd"])
    L += [f"- Best trade: {b['symbol']} ({b['mint']}) ${b['pnl_usd']:+.2f} ({b['pnl_pct']:+.1f}%), exit: {b['final_reason']}",
          f"- Worst trade: {w['symbol']} ({w['mint']}) ${w['pnl_usd']:+.2f} ({w['pnl_pct']:+.1f}%), exit: {w['final_reason']}",
          f"- Avg trade P/L: ${sum(t['pnl_usd'] for t in T)/len(T):+.2f}; avg hold: n/a" ]
    agg = {}
    for t in T: agg.setdefault((t["symbol"], t["mint"]), 0); agg[(t["symbol"], t["mint"])] += t["pnl_usd"]
    top = sorted(agg.items(), key=lambda x: -x[1])[:3]
    L += ["", "## Top 3 coins by profit"] + [f"{i+1}. {k[0]} ({k[1]}): ${v:+.2f}" for i, (k, v) in enumerate(top)]
    reasons = {}
    for t in T: r = t["final_reason"].split(" ")[0]; reasons[r] = reasons.get(r, 0) + 1
    L += ["", "## Exit reasons"] + [f"- {k}: {v}" for k, v in sorted(reasons.items(), key=lambda x: -x[1])]
    L += ["", "## All trades", "| # | Coin | Entry (CT) | Cost | P/L $ | P/L % | Signals | Final exit |", "|---|---|---|---|---|---|---|---|"]
    for i, t in enumerate(T): L.append(f"| {i+1} | {t['symbol']} | {t['entry_time']} | ${t['cost_usd']:.2f} | {t['pnl_usd']:+.2f} | {t['pnl_pct']:+.1f}% | {'+'.join(t['signals'])} | {t['final_reason']} |")
else:
    L += ["- Best / worst trade: none - no position was opened.", "", "## Top 3 coins by profit", "- none (no trades)"]
c = st["counters"]
L += ["", "## Scanner / filter stats", f"- Scan cycles: {c['scan_cycles']} | unique tokens discovered: {c['tokens_seen']} | pair evaluations: {c['pairs_evaluated']} | filter hits: {c['filtered']} | errors: {c['errors']} | restarts: {c['restarts']}"]
L += [f"- {k}: {v}" for k, v in sorted(st["filtered_by_reason"].items(), key=lambda x: -x[1])]
ct = st.get("cycle_times", [])
L += ["", "## Scan coverage", f"- Cycles: {len(ct)} | first: {ct[0] if ct else 'none'} | last: {ct[-1] if ct else 'none'} | heartbeats: {st.get('heartbeats', 0)}"]
gaps = st.get("gaps", [])
L += [f"- Gaps > 5 min: {len(gaps)}" + (f", total {sum(g['minutes'] for g in gaps):.0f} min uncovered" if gaps else " (full coverage)")]
L += [f"  - {g['start']} -> {g['end']} ({g['minutes']} min, {g['where']})" for g in gaps]
L += ["", "## Signal availability"] + [f"- {k}: {v}" for k, v in st["meta"]["signals"].items()]
L += ["", "## Data sources (ok / fail calls)"] + [f"- {k}: {v['ok']} ok / {v['fail']} fail {('- last error: ' + v['note']) if v['fail'] else ''}" for k, v in st["data_sources"].items()]
L += ["", f"Full log: {st['meta']['files']['log']}", f"State: {st['meta']['files']['state']}"]
open(os.path.join(B, "recap.md"), "w").write("\n".join(L) + "\n")
print("recap.md written")
