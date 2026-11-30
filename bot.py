#!/usr/bin/env python3
"""
Overnight PAPER-TRADING bot for fresh Solana meme-coin pairs.
SIMULATED FILLS ONLY. No wallet, no keys, no transactions are ever signed or sent.
Live read-only data: DexScreener, GeckoTerminal, RugCheck.xyz, Jupiter (lite-api quote + price).
Implements the user's overnight prompt (universe, SCANNER, RUG CHECK, SIZER, EXECUTOR,
TP ladder, stops, LOGGER, EQUITY, entry rules, no-chasing, -30% DD pause, compounding).
"""
import json, os, sys, time, math, signal, traceback, argparse, datetime as dt
from zoneinfo import ZoneInfo
import requests

CODE_DIR = os.path.dirname(os.path.abspath(__file__))
CT = ZoneInfo("America/Chicago")
SOL = "So11111111111111111111111111111111111111112"
PROCESS_START = time.time()
_STOP = {"requested": False, "reason": ""}

def _parse_cli():
    p = argparse.ArgumentParser(description="Overnight Solana meme-coin PAPER trader (simulated fills only; no wallet, no keys)")
    p.add_argument("--dry-run-cycles", type=int, default=int(os.environ.get("DRY_RUN_CYCLES", "0") or 0),
                   help="Stop after N scan cycles (smoke/test). Env: DRY_RUN_CYCLES")
    p.add_argument("--duration-minutes", type=float, default=float(os.environ.get("DURATION_MINUTES", "0") or 0),
                   help="Stop this many minutes after process start (smoke/test). Env: DURATION_MINUTES")
    p.add_argument("--force-end-ct", default=os.environ.get("PAPER_FORCE_END_CT", "") or "",
                   help="Naive America/Chicago timestamp (YYYY-MM-DDTHH:MM:SS). Exit cleanly at this time without closing open positions (mid-night handoff). Env: PAPER_FORCE_END_CT")
    p.add_argument("--max-runtime-s", type=int, default=int(os.environ.get("PAPER_MAX_RUNTIME_S", "0") or 0),
                   help="Exit cleanly this many seconds after process start (keeps the Actions job under 6h). Env: PAPER_MAX_RUNTIME_S")
    p.add_argument("--session-file", default=os.environ.get("PAPER_SESSION_FILE") or "",
                   help="Path to session.json. Env: PAPER_SESSION_FILE")
    p.add_argument("--out-dir", default=os.environ.get("PAPER_OUT_DIR") or "",
                   help="Where to write state/logs. Env: PAPER_OUT_DIR")
    return p.parse_args()

ARGS = _parse_cli()
# PAPER_OUT_DIR lets a dry run write to a separate, throwaway state/log directory
BASE = ARGS.out_dir or os.environ.get("PAPER_OUT_DIR") or CODE_DIR
os.makedirs(BASE, exist_ok=True)
LOG = os.path.join(BASE, "trades.log")
STATE = os.path.join(BASE, "state.json")
CACHE = os.path.join(BASE, "runtime_cache.json")
HEARTBEAT = os.path.join(BASE, "heartbeat")
SESSION_FILE = ARGS.session_file or os.environ.get("PAPER_SESSION_FILE") or os.path.join(CODE_DIR, "session.json")
DRY_RUN_CYCLES = ARGS.dry_run_cycles
DURATION_MINUTES = ARGS.duration_minutes
MAX_RUNTIME_S = ARGS.max_runtime_s
FORCE_END = None
if str(ARGS.force_end_ct).strip():
    FORCE_END = dt.datetime.fromisoformat(str(ARGS.force_end_ct).strip()).replace(tzinfo=CT)

def _on_stop(signum, frame):
    _STOP["requested"] = True
    _STOP["reason"] = f"signal {signum}"

signal.signal(signal.SIGTERM, _on_stop)
signal.signal(signal.SIGINT, _on_stop)

def should_handoff():
    """True when this process should exit cleanly and leave open positions for the next job."""
    if _STOP["requested"]:
        return True
    if FORCE_END is not None and dt.datetime.now(CT) >= FORCE_END:
        _STOP["reason"] = f"force-end {ARGS.force_end_ct} CT"
        return True
    if MAX_RUNTIME_S and (time.time() - PROCESS_START) >= MAX_RUNTIME_S:
        _STOP["reason"] = f"max runtime {MAX_RUNTIME_S}s"
        return True
    if DURATION_MINUTES and (time.time() - PROCESS_START) >= DURATION_MINUTES * 60:
        _STOP["reason"] = f"duration {DURATION_MINUTES} min"
        return True
    return False

def handoff_exit(st, where):
    reason = _STOP.get("reason") or where
    if st is not None:
        st["status"] = "HANDOFF"
        st["status_reason"] = reason
        log(st, "STATUS", f"Clean handoff ({reason}). Leaving {len(st.get('open_positions', []))} open position(s) for the next job; state saved.")
        save_state(st)
    else:
        print(f"{dt.datetime.now(CT).strftime('%Y-%m-%d %H:%M:%S CT')} | STATUS   | Clean handoff ({reason}) before state existed.", flush=True)

# ---------------- config (from the user's prompt) ----------------
CFG = dict(
    start_balance=70.0,
    session_start_ct="2026-11-24T23:00:00",
    session_end_ct="2026-11-25T07:00:00",
    max_pair_age_h=6.0, min_liq_usd=40_000, min_vol_m5_usd=25_000, min_holders=300,
    allowed_dex=["pumpswap", "pumpfun", "raydium", "meteora", "meteoradbc", "pump.fun", "raydium-clmm", "raydium-cp", "meteora-damm", "meteora-dlmm"],
    sig_new_pair_max_age_min=60, sig_vol_spike_x=5.0, sig_buy_ratio=0.70, sig_holder_growth_pct=5.0,
    dev_max_pct=5.0, top10_max_pct=35.0, lp_min_locked_pct=90.0, lp_min_lock_days=30,
    bundle_max_insider_pct=10.0, honeypot_max_roundtrip_loss_pct=10.0,
    size_by_signals={2: 0.20, 3: 0.30, 4: 0.40}, losing_streak_scale=0.5, max_open_positions=2,
    max_slippage_pct=2.5, entry_parts=2, fee_usd_per_swap=0.01,
    tp1_x=2.0, tp1_frac=0.40, tp2_x=4.0, tp2_frac=0.30, runner_trail_pct=25.0,
    hard_stop_pct=-12.0, time_stop_min=25, lp_pull_drop_pct=50.0,
    no_chase_h1_pct=300.0, no_chase_pullback_pct=15.0,
    dd_limit_pct=-30.0, scan_interval_s=45, monitor_interval_s=15,
)
CFG.update(http_hard_timeout_s=25, heartbeat_every_s=600, gap_threshold_s=300)
if os.path.exists(SESSION_FILE):  # session window + overrides are configurable here
    CFG.update({k: v for k, v in json.load(open(SESSION_FILE)).items() if k in CFG})
SESSION_START = dt.datetime.fromisoformat(CFG["session_start_ct"]).replace(tzinfo=CT)
SESSION_END = dt.datetime.fromisoformat(CFG["session_end_ct"]).replace(tzinfo=CT)
LIQ_K = f"${CFG['min_liq_usd']/1000:.0f}k"

SIGNALS_DOC = {
    "NEW_PAIR": "AVAILABLE - pair created <= 60 min ago (DexScreener pairCreatedAt).",
    "VOLUME_SPIKE": "AVAILABLE - 5m volume > 5x the average 5m volume of the prior part of the last hour (DexScreener volume.m5/h1).",
    "BUY_RATIO": "AVAILABLE - 5m buys/(buys+sells) > 70% (DexScreener txns.m5).",
    "HOLDER_GROWTH": "PARTIAL - computed only from this bot's own RugCheck totalHolders snapshots (>=4 min apart, within 20 min, >= +5%). No indexer holder-history feed; never fires on first sighting.",
    "SMART_MONEY": "UNAVAILABLE - user confirmed no smart-money wallet list is coming; signal dropped. Never counted as fired.",
    "KOL_BUY": "UNAVAILABLE - user confirmed no KOL wallet list is coming; signal dropped. Never counted as fired.",
}
ASSUMPTIONS = [
    "PAPER TRADING ONLY: all fills are simulated from live quotes; no wallet, no keys, nothing is ever sent on-chain.",
    "Fill price = Jupiter lite-api SOL->token (buy) / token->SOL (sell) quote for the actual simulated size, converted with Jupiter SOL/USD price; pool fees are inside the quote. Slippage = quote price vs a tiny reference quote. Fallback when Jupiter fails: DexScreener priceUsd + modeled impact (size / half-liquidity + 0.25%), flagged fill_source=model.",
    "Fee estimate: $0.01 per simulated swap (Solana base + priority fee), on top of pool fees in the quote.",
    "Entries split in 2 parts: part 1 at decision, part 2 on the next monitor tick (~15s later) at the then-live quote, skipped if slippage > 2.5% or price already at hard stop.",
    "Sizing: 2 fired signals = 20% of current equity, 3 = 30%, 4+ = 40%; x0.5 after two consecutive losses until the next win. Max 2 open positions (prompt text around 'positions' was garbled).",
    "Time stop 25 min applies until TP2 (4x) is hit; after TP2 the 30% runner is governed only by the 25% trailing stop from its peak (plus dev-sell / LP-pull exits).",
    "Dev-sell detection: RugCheck creatorBalance re-polled every ~2 min while in a position; any decrease => instant exit. LP-pull: DexScreener liquidity drops >50% vs entry, RugCheck lpLockedPct falls below 90, or rugged flag => instant exit.",
    "Bundled launch = RugCheck risk mentioning bundle/insider OR RugCheck insider networks currently holding > 10% of supply.",
    "Top-10 holders excludes AMM/pool/locker accounts flagged by RugCheck knownAccounts.",
    "Honeypot check = Jupiter sell (token->SOL) quote for the would-be position size must route and round-trip loss must be < 10%; Token-2022 transfer fee must be 0.",
    "No-chase: skip if 1h price change > +300% and price is within 15% of the last-hour high (GeckoTerminal 1-min OHLCV), i.e. no pullback.",
    "Drawdown: if equity < 70% of peak equity (session = 'day'), new entries pause for the rest of the night; open positions are still managed.",
    f"Liquidity floor is {LIQ_K} (configurable in session.json; night 1 used $40k).",
    "Every HTTP call has a per-socket timeout AND a hard wall-clock limit (SIGALRM, 25s) so no single call can hang the loop.",
    "HEARTBEAT line every ~10 min; GAP line whenever wall time jumps > 5 min between loop iterations (e.g. the box/VM was suspended). Gaps are listed in state.gaps and in recap.md coverage.",
    "At 07:00 CT any open position is closed at the live sell quote (reason SESSION_END) so end balance is cash.",
    "User steering (22:58 CT): capital preservation first - entries need 2+ fired signals from the AVAILABLE ones (NEW_PAIR momentum, VOLUME_SPIKE, BUY_RATIO, HOLDER_GROWTH), strict RUG CHECK PASS (any failed or unknown check = no trade), candidates evaluated highest-liquidity first, and the bot sits out (logs SIT_OUT) when nothing qualifies.",
    "FILTERED lines are de-duplicated: the same token+reason is logged at most once per 20 min.",
]

S = requests.Session()
S.headers["User-Agent"] = "paper-trader/1.0 (read-only research)"

def now_ct(): return dt.datetime.now(CT)
def ts(): return now_ct().strftime("%Y-%m-%d %H:%M:%S CT")

class HardTimeout(Exception): pass
def _alarm(sig, frm): raise HardTimeout("HTTP hard wall-clock timeout")
signal.signal(signal.SIGALRM, _alarm)

TICK = {"t": None}
ST_REF = {"st": None}
def tick(where):
    """Records wall time at every activity point; any jump > 5 min between points = GAP (no call can take that long thanks to hard timeouts)."""
    n = time.time(); p = TICK["t"]; TICK["t"] = n
    if p and n - p > CFG["gap_threshold_s"] and ST_REF["st"] is not None:
        note_gap(ST_REF["st"], p, n, where)

def get(url, params=None, timeout=15, tries=2):
    tick("before HTTP " + url.split("/")[2])
    try:
        return _get(url, params, timeout, tries)
    finally:
        tick("after HTTP " + url.split("/")[2])

def _get(url, params=None, timeout=15, tries=2):
    for i in range(tries):
        try:
            signal.alarm(CFG["http_hard_timeout_s"])
            try:
                r = S.get(url, params=params, timeout=(5, min(timeout, 20)))
                body = r.json() if r.status_code < 400 else None
            finally:
                signal.alarm(0)
            if r.status_code == 429:
                time.sleep(3 + 3 * i); continue
            if r.status_code >= 400:
                return None, r.status_code
            return body, 200
        except Exception as e:
            err = str(e)[:80]
            time.sleep(1)
    return None, "err"

# ---------------- state ----------------
def load_state():
    if os.path.exists(STATE):
        try:
            return json.load(open(STATE))
        except Exception:
            pass
    st = dict(
        meta=dict(mode="PAPER (simulated fills, no wallet, no keys)", started_at=ts(), session_start=CFG["session_start_ct"] + " CT", session_end=CFG["session_end_ct"] + " CT",
                  config=CFG, signals=SIGNALS_DOC, assumptions=ASSUMPTIONS, files=dict(log=LOG, state=STATE, recap=os.path.join(BASE, "recap.md"))),
        status="RUNNING", status_reason="", start_balance=CFG["start_balance"], cash=CFG["start_balance"],
        equity=CFG["start_balance"], peak_equity=CFG["start_balance"], max_drawdown_pct=0.0,
        equity_curve=[dict(t=ts(), equity=CFG["start_balance"], event="START")],
        open_positions=[], closed_trades=[], wins=0, losses=0, consecutive_losses=0, entries_paused=False,
        counters=dict(scan_cycles=0, tokens_seen=0, pairs_evaluated=0, filtered=0, entries=0, exits=0, errors=0, restarts=0),
        filtered_by_reason={}, data_sources={}, cycle_times=[], gaps=[], heartbeats=0, last_scan=None, last_update=None, recent_log=[],
    )
    return st

def save_state(st):
    st["last_update"] = ts()
    tmp = STATE + ".tmp"
    json.dump(st, open(tmp, "w"), indent=1, default=str)
    os.replace(tmp, STATE)

def log(st, kind, msg):
    line = f"{ts()} | {kind:<8} | {msg}"
    with open(LOG, "a") as f:
        f.write(line + "\n")
    st["recent_log"] = (st.get("recent_log", []) + [line])[-200:]
    print(line, flush=True)

def src_ok(st, name, ok, note=""):
    d = st["data_sources"].setdefault(name, dict(ok=0, fail=0, last_ok=None, last_fail=None, note=""))
    if ok: d["ok"] += 1; d["last_ok"] = ts()
    else: d["fail"] += 1; d["last_fail"] = ts(); d["note"] = str(note)[:120]

# ---------------- data ----------------
SOL_USD = {"p": None, "t": 0}
def sol_usd(st):
    if SOL_USD["p"] and time.time() - SOL_USD["t"] < 60: return SOL_USD["p"]
    d, c = get("https://lite-api.jup.ag/price/v3", {"ids": SOL})
    if d and SOL in d:
        SOL_USD.update(p=float(d[SOL]["usdPrice"]), t=time.time()); src_ok(st, "jupiter_price", True)
    else:
        src_ok(st, "jupiter_price", False, c)
    return SOL_USD["p"]

def jup_quote(st, inp, out, amount_raw):
    d, c = get("https://lite-api.jup.ag/swap/v1/quote", {"inputMint": inp, "outputMint": out, "amount": str(int(amount_raw)), "slippageBps": 250, "restrictIntermediateTokens": "true"})
    if d and "outAmount" in d:
        src_ok(st, "jupiter_quote", True); return d
    src_ok(st, "jupiter_quote", False, c if not d else d.get("error")); return None

def discover(st, cache):
    mints = {}
    d, c = get("https://api.dexscreener.com/token-profiles/latest/v1"); src_ok(st, "dexscreener_profiles", bool(d), c)
    for x in d or []:
        if x.get("chainId") == "solana": mints[x["tokenAddress"]] = "dex_profile"
    d, c = get("https://api.dexscreener.com/token-boosts/latest/v1"); src_ok(st, "dexscreener_boosts", bool(d), c)
    for x in d or []:
        if x.get("chainId") == "solana": mints[x["tokenAddress"]] = "dex_boost"
    for path in ["new_pools?page=1", "new_pools?page=2", "trending_pools?duration=5m", "trending_pools?duration=1h"]:
        d, c = get(f"https://api.geckoterminal.com/api/v2/networks/solana/{path}"); src_ok(st, "geckoterminal", bool(d), c)
        for p in (d or {}).get("data", []):
            bid = p.get("relationships", {}).get("base_token", {}).get("data", {}).get("id", "")
            if bid.startswith("solana_"):
                m = bid[7:]
                if m != SOL: mints.setdefault(m, "gecko_" + path.split("?")[0])
        time.sleep(2.1)  # GeckoTerminal free tier ~30 req/min
    d, c = get("https://api.rugcheck.xyz/v1/stats/new_tokens"); src_ok(st, "rugcheck_new_tokens", bool(d), c)
    for x in d or []: mints.setdefault(x["mint"], "rugcheck_new")
    d, c = get("https://api.rugcheck.xyz/v1/stats/trending")
    for x in d or []:
        if isinstance(x, dict) and x.get("mint"): mints.setdefault(x["mint"], "rugcheck_trending")
    wl = cache.setdefault("watch", {})
    t = time.time()
    for m, s in mints.items():
        if m not in wl: wl[m] = dict(first=t, src=s)
    # prune: older than 7h in watchlist, or seen >45 min with tiny liquidity
    for m in list(wl):
        w = wl[m]
        if t - w["first"] > 7 * 3600 or (t - w["first"] > 1200 and w.get("liq", 1e9) < 5000) or w.get("too_old"):
            del wl[m]
    st["counters"]["tokens_seen"] = len(cache.setdefault("seen_all", {}))
    for m in mints: cache["seen_all"][m] = 1
    return list(wl.keys())

def dex_pairs(st, mints):
    best = {}
    for i in range(0, len(mints), 30):
        chunk = mints[i:i + 30]
        d, c = get("https://api.dexscreener.com/tokens/v1/solana/" + ",".join(chunk)); src_ok(st, "dexscreener_tokens", d is not None, c)
        for p in d or []:
            b = p.get("baseToken", {}).get("address")
            if b not in chunk: continue
            liq = (p.get("liquidity") or {}).get("usd") or 0
            if b not in best or liq > ((best[b].get("liquidity") or {}).get("usd") or 0): best[b] = p
        time.sleep(0.3)
    return best

RC = {}
def rugcheck(st, mint, max_age=90):
    c = RC.get(mint)
    if c and time.time() - c["t"] < max_age: return c["d"]
    d, code = get(f"https://api.rugcheck.xyz/v1/tokens/{mint}/report", timeout=25)
    src_ok(st, "rugcheck_report", bool(d), code)
    if d: RC[mint] = dict(t=time.time(), d=d)
    time.sleep(0.5)
    return d

# ---------------- analysis ----------------
def pair_age_min(p):
    ca = p.get("pairCreatedAt")
    return (time.time() * 1000 - ca) / 60000 if ca else None

def scanner(p, cache, mint, holders):
    sig, det = [], {}
    age = pair_age_min(p) or 9999
    if age <= CFG["sig_new_pair_max_age_min"]: sig.append("NEW_PAIR")
    det["age_min"] = round(age, 1)
    v = p.get("volume") or {}; m5 = v.get("m5") or 0; h1 = v.get("h1") or 0
    win = min(60.0, max(age, 5.0))
    prior_buckets = max((win - 5) / 5.0, 0)
    if prior_buckets >= 2:
        prior_avg = (h1 - m5) / prior_buckets
        det["vol_spike_x"] = round(m5 / prior_avg, 2) if prior_avg > 0 else None
        if prior_avg > 0 and m5 > CFG["sig_vol_spike_x"] * prior_avg: sig.append("VOLUME_SPIKE")
    else:
        det["vol_spike_x"] = "n/a (pair < 15 min old)"
    tx = (p.get("txns") or {}).get("m5") or {}
    b, s = tx.get("buys", 0), tx.get("sells", 0)
    if b + s > 0:
        det["buy_ratio_m5"] = round(b / (b + s), 3)
        if b / (b + s) > CFG["sig_buy_ratio"]: sig.append("BUY_RATIO")
    hs = cache.setdefault("holders", {}).setdefault(mint, [])
    t = time.time()
    if holders and (not hs or t - hs[-1][0] > 60): hs.append([t, holders])
    hs[:] = [h for h in hs if t - h[0] < 1800]
    base = [h for h in hs if 240 <= t - h[0] <= 1200]
    if base and holders:
        g = (holders - base[0][1]) / base[0][1] * 100
        det["holder_growth_pct"] = round(g, 2)
        if g >= CFG["sig_holder_growth_pct"]: sig.append("HOLDER_GROWTH")
    else:
        det["holder_growth_pct"] = "n/a (need snapshot 4-20 min old)"
    det["SMART_MONEY"] = "UNAVAILABLE"; det["KOL_BUY"] = "UNAVAILABLE"
    return sig, det

def lp_status(rc):
    mk = rc.get("markets") or []
    pct = max([(m.get("lp") or {}).get("lpLockedPct") or 0 for m in mk] or [0])
    lockers = rc.get("lockers") or {}
    short = []
    for k, l in lockers.items():
        ud = l.get("unlockDate") or 0
        if ud and ud < time.time() + CFG["lp_min_lock_days"] * 86400 and ud > 0: short.append(k)
    return pct, short

def rug_check(st, rc, pair):
    """Returns (pass_bool, reasons list, details)."""
    R, D = [], {}
    if rc.get("rugged"): R.append("rugged flag set")
    tok = rc.get("token") or {}
    supply = tok.get("supply") or 0
    known = rc.get("knownAccounts") or {}
    excl = {a for a, v in known.items() if v.get("type") in ("AMM", "LOCKER")} | {pair.get("pairAddress")}
    creator = rc.get("creator")
    dev = (rc.get("creatorBalance") or 0) / supply * 100 if supply else None
    for h in rc.get("topHolders") or []:
        if creator and h.get("owner") == creator: dev = max(dev or 0, h.get("pct") or 0)
    D["dev_pct"] = round(dev, 3) if dev is not None else None
    if dev is None: R.append("dev balance unknown")
    elif dev >= CFG["dev_max_pct"]: R.append(f"dev wallet {dev:.2f}% >= 5%")
    th = [h for h in rc.get("topHolders") or [] if h.get("owner") not in excl and h.get("address") not in excl]
    top10 = sum((h.get("pct") or 0) for h in th[:10])
    D["top10_pct"] = round(top10, 2)
    if top10 >= CFG["top10_max_pct"]: R.append(f"top10 {top10:.1f}% >= 35%")
    risks = [r.get("name", "") for r in rc.get("risks") or []]
    D["rugcheck_risks"] = risks
    bundle_risk = [r for r in risks if "bundle" in r.lower() or "insider" in r.lower()]
    ins = sum((n.get("currentHolding") or 0) for n in rc.get("insiderNetworks") or [])
    ins_pct = ins / supply * 100 if supply else 0
    D["insider_network_pct"] = round(ins_pct, 2)
    if bundle_risk: R.append("bundled/insider risk: " + ", ".join(bundle_risk))
    elif ins_pct > CFG["bundle_max_insider_pct"]: R.append(f"insider/bundle networks hold {ins_pct:.1f}% > 10%")
    pct, short = lp_status(rc)
    D["lp_locked_pct"] = pct
    if pct < CFG["lp_min_locked_pct"]: R.append(f"LP locked/burned only {pct:.0f}%")
    if short: R.append("LP lock < 30d")
    tf = (rc.get("transferFee") or {}).get("pct") or 0
    if tf: R.append(f"transfer fee {tf}%")
    D["rugcheck_score_norm"] = rc.get("score_normalised")
    return (not R), R, D

def honeypot_and_slippage(st, mint, decimals, usd_size, sol_price):
    """Buy quote for usd_size, then sell quote for those tokens. Returns dict or None."""
    lamports = usd_size / sol_price * 1e9
    ref = jup_quote(st, SOL, mint, 1e6)  # 0.001 SOL reference
    buy = jup_quote(st, SOL, mint, lamports)
    if not ref or not buy: return dict(ok=False, reason="no Jupiter buy route")
    ref_px = (1e6 / 1e9 * sol_price) / (int(ref["outAmount"]) / 10 ** decimals)
    tokens = int(buy["outAmount"]) / 10 ** decimals
    buy_px = usd_size / tokens
    slip = (buy_px / ref_px - 1) * 100
    sell = jup_quote(st, mint, SOL, int(buy["outAmount"]))
    if not sell: return dict(ok=False, reason="HONEYPOT: no Jupiter sell route", slip=slip)
    back = int(sell["outAmount"]) / 1e9 * sol_price
    rt = (1 - back / usd_size) * 100
    return dict(ok=True, ref_px=ref_px, buy_px=buy_px, tokens=tokens, slip=slip, roundtrip_loss=rt, decimals=decimals)

def gecko_no_chase(st, pool, h1chg, price):
    if h1chg is None or h1chg <= CFG["no_chase_h1_pct"]: return True, "h1 %+.0f%% <= 300%%" % (h1chg or 0)
    d, c = get(f"https://api.geckoterminal.com/api/v2/networks/solana/pools/{pool}/ohlcv/minute", {"aggregate": 1, "limit": 60})
    src_ok(st, "geckoterminal_ohlcv", bool(d), c)
    try:
        hi = max(float(r[2]) for r in d["data"]["attributes"]["ohlcv_list"])
    except Exception:
        return False, "h1 > +300% and pullback unknown (OHLCV unavailable) -> skip"
    pb = (1 - price / hi) * 100
    if pb >= CFG["no_chase_pullback_pct"]: return True, f"h1 +{h1chg:.0f}% but pulled back {pb:.0f}% from 1h high"
    return False, f"NO CHASE: h1 +{h1chg:.0f}% with only {pb:.1f}% pullback from 1h high"

# ---------------- equity ----------------
def mark_equity(st, prices):
    eq = st["cash"]
    for p in st["open_positions"]:
        px = prices.get(p["mint"], p.get("last_px", p["avg_entry"]))
        eq += p["qty"] * px
    st["equity"] = round(eq, 4)
    if eq > st["peak_equity"]: st["peak_equity"] = round(eq, 4)
    dd = (eq / st["peak_equity"] - 1) * 100
    st["max_drawdown_pct"] = round(min(st["max_drawdown_pct"], dd), 2)
    if dd <= CFG["dd_limit_pct"] and not st["entries_paused"]:
        st["entries_paused"] = True; st["status"] = "PAUSED_DRAWDOWN"
        st["status_reason"] = f"equity ${eq:.2f} is {dd:.1f}% below peak ${st['peak_equity']:.2f} (limit -30%)"
        log(st, "PAUSE", "Daily drawdown limit hit: " + st["status_reason"] + ". No new entries; open positions still managed.")
    return eq

# ---------------- execution (simulated) ----------------
def sim_buy(st, mint, decimals, usd, sol_price, fallback_px, liq):
    q = honeypot_and_slippage(st, mint, decimals, usd, sol_price) if sol_price else None
    if q and q.get("ok"):
        return dict(px=q["buy_px"], tokens=q["tokens"], slip=q["slip"], source="jupiter", rt=q["roundtrip_loss"])
    if fallback_px:
        slip = usd / max(liq / 2, 1) * 100 + 0.25
        px = fallback_px * (1 + slip / 100)
        return dict(px=px, tokens=usd / px, slip=slip, source="model", rt=None)
    return None

def sim_sell(st, pos, qty, sol_price, fallback_px):
    raw = int(qty * 10 ** pos["decimals"])
    if sol_price and raw > 0:
        q = jup_quote(st, pos["mint"], SOL, raw)
        if q:
            usd = int(q["outAmount"]) / 1e9 * sol_price
            return usd, usd / qty, "jupiter"
    if fallback_px:
        slip = (qty * fallback_px) / max(pos.get("liq_now", pos["entry_liq"]) / 2, 1) * 100 + 0.25
        px = fallback_px * (1 - slip / 100)
        return qty * px, px, "model"
    return None

def close_part(st, pos, frac_of_orig, reason, sol_price, price_now):
    qty = min(pos["qty"], pos["orig_qty"] * frac_of_orig) if frac_of_orig < 1 else pos["qty"]
    if qty <= 0: return
    r = sim_sell(st, pos, qty, sol_price, price_now)
    if not r:
        log(st, "ERROR", f"{pos['symbol']} could not price exit ({reason}); will retry"); return
    usd, px, src = r
    usd -= CFG["fee_usd_per_swap"]
    cost = qty * pos["avg_entry"]
    pnl = usd - cost
    pos["qty"] -= qty; pos["realized_usd"] += usd; pos["realized_pnl"] += pnl
    st["cash"] += usd
    pos["exits"].append(dict(t=ts(), reason=reason, qty=qty, fill_px=px, usd=round(usd, 4), pnl=round(pnl, 4), fill_source=src))
    full = pos["qty"] <= pos["orig_qty"] * 1e-6
    log(st, "EXIT", f"{pos['symbol']} ({pos['mint']}) reason={reason} sold={qty:.4g} tok ({'ALL' if full else f'{frac_of_orig*100:.0f}% of orig'}) "
        f"fill=${px:.8g} ({src}) proceeds=${usd:.2f} legPnL=${pnl:+.2f} ({pnl/cost*100:+.1f}%) cash=${st['cash']:.2f}")
    if full:
        tot = pos["realized_pnl"] - pos["entry_fees"]
        pos["closed_at"] = ts(); pos["pnl_usd"] = round(tot, 4); pos["pnl_pct"] = round(tot / pos["cost_usd"] * 100, 2)
        pos["final_reason"] = reason
        st["open_positions"] = [p for p in st["open_positions"] if p is not pos]
        st["closed_trades"].append(pos)
        if tot > 0: st["wins"] += 1; st["consecutive_losses"] = 0
        else: st["losses"] += 1; st["consecutive_losses"] += 1
        st["counters"]["exits"] += 1
        eq = mark_equity(st, {})
        st["equity_curve"].append(dict(t=ts(), equity=round(eq, 4), event=f"CLOSE {pos['symbol']} {tot:+.2f}"))
        log(st, "CLOSED", f"{pos['symbol']} ({pos['mint']}) total PnL=${tot:+.2f} ({pos['pnl_pct']:+.1f}%) held {(time.time()-pos['entry_ts'])/60:.1f} min | "
            f"W/L {st['wins']}/{st['losses']} | cash=${st['cash']:.2f} equity=${eq:.2f}")
        if st["consecutive_losses"] >= 2:
            log(st, "SIZER", f"{st['consecutive_losses']} losses in a row -> next sizes scaled down 50%")

def try_enter(st, mint, p, sigs, det, rcd, holders, sol_price):
    eq = st["equity"]
    nsig = len(sigs)
    frac = CFG["size_by_signals"][min(nsig, 4)]
    if st["consecutive_losses"] >= 2: frac *= CFG["losing_streak_scale"]
    usd_total = round(eq * frac, 2)
    usd_total = min(usd_total, st["cash"] - 0.05)
    if usd_total < 1: return False, "insufficient cash"
    part = usd_total / CFG["entry_parts"]
    decimals = (rcd.get("token") or {}).get("decimals") or 6
    hp = honeypot_and_slippage(st, mint, decimals, usd_total, sol_price) if sol_price else dict(ok=False, reason="no SOL price")
    if not hp.get("ok"): return False, "RUGCHECK FAIL: " + hp.get("reason", "honeypot sim failed")
    if hp["roundtrip_loss"] > CFG["honeypot_max_roundtrip_loss_pct"]: return False, f"RUGCHECK FAIL: sell sim round-trip loss {hp['roundtrip_loss']:.1f}% > 10% (honeypot-like)"
    if hp["slip"] > CFG["max_slippage_pct"]: return False, f"slippage {hp['slip']:.2f}% > 2.5% max"
    f1 = sim_buy(st, mint, decimals, part, sol_price, float(p.get("priceUsd") or 0), (p.get("liquidity") or {}).get("usd") or 0)
    if not f1 or f1["slip"] > CFG["max_slippage_pct"]: return False, "part-1 fill rejected (slippage/route)"
    fee = CFG["fee_usd_per_swap"]
    st["cash"] -= part + fee
    pos = dict(mint=mint, symbol=p["baseToken"]["symbol"], name=p["baseToken"].get("name"), pair=p.get("pairAddress"), dex=p.get("dexId"),
               url=p.get("url"), decimals=decimals, entry_time=ts(), entry_ts=time.time(), signals=sigs, signal_detail=det,
               rug_detail=rcd.get("_rug_detail"), holders_at_entry=holders, entry_liq=(p.get("liquidity") or {}).get("usd") or 0,
               creator=rcd.get("creator"), creator_bal_entry=rcd.get("creatorBalance") or 0,
               planned_usd=usd_total, size_frac=frac, fills=[dict(part=1, t=ts(), usd=part, px=f1["px"], tokens=f1["tokens"], slip_pct=round(f1["slip"], 3), fill_source=f1["source"], fee=fee)],
               qty=f1["tokens"], orig_qty=f1["tokens"], cost_usd=part, avg_entry=f1["px"], entry_fees=fee, pending_part2=part,
               peak_px=f1["px"], last_px=f1["px"], tp1_done=False, tp2_done=False, realized_usd=0.0, realized_pnl=0.0, exits=[],
               last_rc_check=time.time(), honeypot_roundtrip_loss_pct=round(hp["roundtrip_loss"], 2))
    st["open_positions"].append(pos); st["counters"]["entries"] += 1
    log(st, "ENTER", f"{pos['symbol']} ({mint}) part 1/2 size=${part:.2f} ({frac*100:.0f}% of equity ${eq:.2f} split 2) fill=${f1['px']:.8g} "
        f"slip={f1['slip']:.2f}% ({f1['source']}) fee=${fee} | signals={'+'.join(sigs)} | rug=PASS dev={rcd['_rug_detail']['dev_pct']}% top10={rcd['_rug_detail']['top10_pct']}% "
        f"LP={rcd['_rug_detail']['lp_locked_pct']}% sellsim_rt_loss={hp['roundtrip_loss']:.1f}% | liq=${pos['entry_liq']:,.0f} holders={holders} | {pos['url']}")
    return True, ""

def fill_part2(st, pos, sol_price, price_now):
    part = pos.pop("pending_part2", 0)
    if not part: return
    if price_now and price_now <= pos["avg_entry"] * (1 + CFG["hard_stop_pct"] / 100):
        log(st, "SKIP", f"{pos['symbol']} part 2/2 skipped: price already at/below hard stop"); return
    f2 = sim_buy(st, pos["mint"], pos["decimals"], part, sol_price, price_now, pos.get("liq_now", pos["entry_liq"]))
    if not f2 or f2["slip"] > CFG["max_slippage_pct"]:
        log(st, "SKIP", f"{pos['symbol']} part 2/2 skipped: slippage {f2['slip'] if f2 else float('nan'):.2f}% > 2.5% or no route"); return
    if st["cash"] < part + CFG["fee_usd_per_swap"]: return
    st["cash"] -= part + CFG["fee_usd_per_swap"]
    pos["fills"].append(dict(part=2, t=ts(), usd=part, px=f2["px"], tokens=f2["tokens"], slip_pct=round(f2["slip"], 3), fill_source=f2["source"], fee=CFG["fee_usd_per_swap"]))
    pos["qty"] += f2["tokens"]; pos["orig_qty"] += f2["tokens"]; pos["cost_usd"] += part; pos["entry_fees"] += CFG["fee_usd_per_swap"]
    pos["avg_entry"] = pos["cost_usd"] / pos["orig_qty"]
    log(st, "ENTER", f"{pos['symbol']} ({pos['mint']}) part 2/2 size=${part:.2f} fill=${f2['px']:.8g} slip={f2['slip']:.2f}% ({f2['source']}) "
        f"| total cost=${pos['cost_usd']:.2f} avg entry=${pos['avg_entry']:.8g} cash=${st['cash']:.2f}")

def monitor(st):
    if not st["open_positions"]: return
    sp = sol_usd(st)
    mints = [p["mint"] for p in st["open_positions"]]
    d, c = get("https://lite-api.jup.ag/price/v3", {"ids": ",".join(mints)})
    prices = {}
    for m in mints:
        if d and m in d and d[m].get("usdPrice"): prices[m] = float(d[m]["usdPrice"])
    dx = dex_pairs(st, mints)
    for m in mints:
        if m not in prices and m in dx and dx[m].get("priceUsd"): prices[m] = float(dx[m]["priceUsd"])
    for pos in list(st["open_positions"]):
        px = prices.get(pos["mint"])
        if m := dx.get(pos["mint"]): pos["liq_now"] = (m.get("liquidity") or {}).get("usd") or 0
        if px is None: continue
        pos["last_px"] = px
        if "pending_part2" in pos: fill_part2(st, pos, sp, px)
        mult = px / pos["avg_entry"]
        pos["peak_px"] = max(pos["peak_px"], px)
        pos["unrealized_pct"] = round((mult - 1) * 100, 2)
        # instant exits: LP pull / dev sell
        if pos.get("liq_now") is not None and pos["entry_liq"] and pos["liq_now"] < pos["entry_liq"] * (1 - CFG["lp_pull_drop_pct"] / 100):
            close_part(st, pos, 1, f"LP_PULL (liquidity ${pos['liq_now']:,.0f} vs ${pos['entry_liq']:,.0f} at entry)", sp, px); continue
        if time.time() - pos["last_rc_check"] > 120:
            pos["last_rc_check"] = time.time()
            rc = rugcheck(st, pos["mint"], max_age=60)
            if rc:
                cb = rc.get("creatorBalance") or 0
                lpp, _ = lp_status(rc)
                if pos["creator_bal_entry"] and cb < pos["creator_bal_entry"]:
                    close_part(st, pos, 1, f"DEV_SELL (creator balance {pos['creator_bal_entry']} -> {cb})", sp, px); continue
                if rc.get("rugged") or lpp < CFG["lp_min_locked_pct"]:
                    close_part(st, pos, 1, f"LP_PULL/RUG (rugged={rc.get('rugged')}, LP locked {lpp:.0f}%)", sp, px); continue
        if mult <= 1 + CFG["hard_stop_pct"] / 100 and not pos["tp1_done"]:
            close_part(st, pos, 1, f"HARD_STOP {(mult-1)*100:.1f}%", sp, px); continue
        if not pos["tp1_done"] and mult >= CFG["tp1_x"]:
            pos["tp1_done"] = True; close_part(st, pos, CFG["tp1_frac"], f"TP1 2x (x{mult:.2f})", sp, px)
        if pos in st["open_positions"] and not pos["tp2_done"] and mult >= CFG["tp2_x"]:
            pos["tp2_done"] = True; pos["runner_peak"] = px; close_part(st, pos, CFG["tp2_frac"], f"TP2 4x (x{mult:.2f})", sp, px)
        if pos not in st["open_positions"]: continue
        if pos["tp2_done"]:
            pos["runner_peak"] = max(pos.get("runner_peak", px), px)
            if px <= pos["runner_peak"] * (1 - CFG["runner_trail_pct"] / 100):
                close_part(st, pos, 1, f"RUNNER_TRAIL_STOP 25% off peak (x{mult:.2f})", sp, px); continue
        else:
            if pos["tp1_done"] and mult <= 1 + CFG["hard_stop_pct"] / 100:
                close_part(st, pos, 1, f"HARD_STOP after TP1 {(mult-1)*100:.1f}%", sp, px); continue
            if time.time() - pos["entry_ts"] >= CFG["time_stop_min"] * 60:
                close_part(st, pos, 1, f"TIME_STOP 25 min (x{mult:.2f})", sp, px); continue
    mark_equity(st, prices)

FILT_SEEN = {}
def filtered(st, p_or_mint, sym, reason, key):
    st["counters"]["filtered"] += 1
    st["filtered_by_reason"][key] = st["filtered_by_reason"].get(key, 0) + 1
    k = (p_or_mint, key)
    if time.time() - FILT_SEEN.get(k, 0) < 1200: return
    FILT_SEEN[k] = time.time()
    log(st, "FILTERED", f"{sym} ({p_or_mint}) {reason}")

def scan(st, cache):
    sp = sol_usd(st)
    wl = discover(st, cache)
    pairs = dex_pairs(st, wl)
    st["counters"]["scan_cycles"] += 1
    n_univ, n_eval, flagged = 0, 0, []
    entries_before = st["counters"]["entries"]
    held = {p["mint"] for p in st["open_positions"]}
    # prefer higher-liquidity pairs: evaluate highest liquidity first so capital goes to the deepest pools
    for mint, p in sorted(pairs.items(), key=lambda kv: -(((kv[1].get("liquidity") or {}).get("usd")) or 0)):
        w = cache["watch"].get(mint, {})
        sym = p.get("baseToken", {}).get("symbol", "?")
        liq = (p.get("liquidity") or {}).get("usd") or 0
        w["liq"] = liq
        age = pair_age_min(p)
        st["counters"]["pairs_evaluated"] += 1; n_eval += 1
        if mint in held: continue
        if age is None or age > CFG["max_pair_age_h"] * 60:
            w["too_old"] = True
            filtered(st, mint, sym, f"UNIVERSE: pair age {('%.1fh' % (age/60)) if age else 'unknown'} > 6h", "universe_age"); continue
        dexid = (p.get("dexId") or "").lower()
        if not any(dexid.startswith(a.split('-')[0]) for a in CFG["allowed_dex"]):
            filtered(st, mint, sym, f"UNIVERSE: dex '{dexid}' not pump.fun/Raydium/Meteora", "universe_dex"); continue
        if liq < CFG["min_liq_usd"]:
            filtered(st, mint, sym, f"UNIVERSE: liquidity ${liq:,.0f} < {LIQ_K}", "universe_liq"); continue
        v5 = (p.get("volume") or {}).get("m5") or 0
        if v5 < CFG["min_vol_m5_usd"]:
            filtered(st, mint, sym, f"UNIVERSE: 5m volume ${v5:,.0f} < $25k (liq ${liq:,.0f})", "universe_vol"); continue
        rc = rugcheck(st, mint)
        if not rc:
            filtered(st, mint, sym, "UNIVERSE: RugCheck report unavailable -> cannot verify mint/freeze/LP/holders, skip", "rugcheck_unavailable"); continue
        tok = rc.get("token") or {}
        if tok.get("freezeAuthority") or rc.get("freezeAuthority"):
            filtered(st, mint, sym, "UNIVERSE: freeze authority set (frozen mint risk)", "universe_freeze"); continue
        if tok.get("mintAuthority") or rc.get("mintAuthority"):
            filtered(st, mint, sym, "UNIVERSE: mint authority open", "universe_mint"); continue
        lpp, short = lp_status(rc)
        if lpp < CFG["lp_min_locked_pct"] or short:
            filtered(st, mint, sym, f"UNIVERSE: LP unlocked (locked/burned {lpp:.0f}%{', lock <30d' if short else ''})", "universe_lp"); continue
        holders = rc.get("totalHolders") or 0
        sigs, det = scanner(p, cache, mint, holders)
        if holders < CFG["min_holders"]:
            filtered(st, mint, sym, f"UNIVERSE: holders {holders} < 300", "universe_holders"); continue
        n_univ += 1
        hchg = (p.get("priceChange") or {}).get("h1")
        if len(sigs) < 2:
            filtered(st, mint, sym, f"SCANNER: only {len(sigs)} signal(s) {sigs} (need 2) det={det}", "scanner_lt2"); continue
        flagged.append(sym)
        log(st, "FLAG", f"{sym} ({mint}) SCANNER flagged {'+'.join(sigs)} det={det} liq=${liq:,.0f} v5m=${v5:,.0f} h1={hchg}% holders={holders}")
        ok, reasons, rdet = rug_check(st, rc, p)
        rc["_rug_detail"] = rdet
        if not ok:
            filtered(st, mint, sym, "RUGCHECK FAIL: " + "; ".join(reasons) + f" det={rdet}", "rugcheck_fail"); continue
        price = float(p.get("priceUsd") or 0)
        okc, why = gecko_no_chase(st, p.get("pairAddress"), hchg, price)
        if not okc:
            filtered(st, mint, sym, why, "no_chase"); continue
        if st["entries_paused"]:
            filtered(st, mint, sym, "ENTRY BLOCKED: drawdown pause active (" + st["status_reason"] + ")", "dd_pause"); continue
        if len(st["open_positions"]) >= CFG["max_open_positions"]:
            filtered(st, mint, sym, "ENTRY BLOCKED: max 2 open positions", "max_positions"); continue
        if now_ct() >= SESSION_END - dt.timedelta(minutes=5):
            filtered(st, mint, sym, "ENTRY BLOCKED: <5 min to session end", "session_end"); continue
        okE, whyE = try_enter(st, mint, p, sigs, det, rc, holders, sp)
        if not okE:
            filtered(st, mint, sym, whyE, "rugcheck_fail" if "RUGCHECK" in whyE else "executor_reject")
        else:
            held.add(mint)
    entered_now = st["counters"]["entries"] - entries_before
    if not entered_now and not st["open_positions"]:
        log(st, "SIT_OUT", f"no coin qualified this cycle (universe pass={n_univ}, flagged={len(flagged)}) - staying in cash")
    st.setdefault("cycle_times", []).append(ts())
    st["last_scan"] = dict(t=ts(), watchlist=len(wl), pairs_with_data=len(pairs), passed_universe=n_univ, flagged=flagged, sol_usd=sp)
    log(st, "SCAN", f"cycle {st['counters']['scan_cycles']}: watchlist={len(wl)} pairs={len(pairs)} passed_universe={n_univ} flagged={flagged} "
        f"open={len(st['open_positions'])} cash=${st['cash']:.2f} equity=${st['equity']:.2f} SOL=${sp}")

def write_header_once():
    if os.path.exists(LOG) and os.path.getsize(LOG) > 0: return
    with open(LOG, "w") as f:
        f.write("#" * 100 + "\n# OVERNIGHT PAPER-TRADING LOG  (SIMULATED FILLS ONLY - no wallet, no keys, no real trades)\n")
        f.write(f"# Session: {CFG['session_start_ct']} -> {CFG['session_end_ct']} America/Chicago | start balance ${CFG['start_balance']:.2f} (simulated)\n")
        f.write("# Data: DexScreener (profiles, boosts, tokens), GeckoTerminal (new/trending pools, OHLCV), RugCheck.xyz (report, new/trending), Jupiter lite-api (quote, price)\n# SIGNAL AVAILABILITY:\n")
        for k, v in SIGNALS_DOC.items(): f.write(f"#   {k:<14} {v}\n")
        f.write("# ASSUMPTIONS / INTERPRETATIONS:\n")
        for a in ASSUMPTIONS: f.write(f"#   - {a}\n")
        f.write(f"# Liquidity floor: {LIQ_K}. Heartbeat every ~10 min; GAP = wall time jumped > 5 min between loop iterations (box suspended / process frozen).\n# Line kinds: HEARTBEAT, GAP, SCAN (cycle summary), FLAG (scanner >=2 signals), FILTERED, ENTER, EXIT (each partial sell), CLOSED (position done), SIZER, PAUSE, SIT_OUT, SKIP, ERROR, STATUS\n")
        f.write("#" * 100 + "\n")

def note_gap(st, prev_wall, now_wall, where):
    gap = now_wall - prev_wall
    g = dict(start=dt.datetime.fromtimestamp(prev_wall, CT).strftime("%Y-%m-%d %H:%M:%S CT"),
             end=dt.datetime.fromtimestamp(now_wall, CT).strftime("%Y-%m-%d %H:%M:%S CT"), minutes=round(gap / 60, 1), where=where)
    st.setdefault("gaps", []).append(g)
    log(st, "GAP", f"wall clock jumped {g['minutes']} min between loop iterations ({g['start']} -> {g['end']}, {where}). "
        f"No scanning or position management happened in this window (box/VM suspended or process frozen).")

def heartbeat(st, started):
    st["heartbeats"] = st.get("heartbeats", 0) + 1
    ls = st.get("last_scan") or {}
    log(st, "HEARTBEAT", f"alive pid={os.getpid()} up {(time.time()-started)/60:.0f} min | cycles={st['counters']['scan_cycles']} last_scan={ls.get('t')} "
        f"| open={len(st['open_positions'])} cash=${st['cash']:.2f} equity=${st['equity']:.2f} | status={st['status']} | gaps so far={len(st.get('gaps', []))}")

def main():
    # wait for session start (bot may be launched early); detect suspension while waiting too
    while now_ct() < SESSION_START:
        if should_handoff():
            handoff_exit(None, "before session start")
            return
        time.sleep(min(30, max(1, (SESSION_START - now_ct()).total_seconds())))
    if should_handoff():
        handoff_exit(None, "before session start")
        return
    write_header_once()
    st = load_state()
    cache = json.load(open(CACHE)) if os.path.exists(CACHE) else {}
    if st["counters"].get("scan_cycles", 0) > 0 or st["counters"].get("restarts", 0) > 0 or len(st.get("recent_log", [])) > 1:
        st["counters"]["restarts"] += 1
        lu = st.get("last_update")
        log(st, "STATUS", f"Bot (re)started, resuming state (restart #{st['counters']['restarts']}) pid={os.getpid()} last state write={lu}")
    else:
        log(st, "STATUS", f"Bot started pid={os.getpid()} PAPER mode, start balance ${st['cash']:.2f}, liquidity floor {LIQ_K}, window {CFG['session_start_ct']} -> {CFG['session_end_ct']} CT")
    st["meta"]["signals"] = SIGNALS_DOC; st["meta"]["assumptions"] = ASSUMPTIONS; st["meta"]["config"] = CFG
    st["pid"] = os.getpid()
    if not st["entries_paused"]: st["status"] = "RUNNING"
    save_state(st)
    started = time.time(); last_scan = 0; last_hb = 0
    cycles_at_start = st["counters"]["scan_cycles"]
    ST_REF["st"] = st
    if not st.get("cycle_times") and time.time() - SESSION_START.timestamp() > CFG["gap_threshold_s"]:
        note_gap(st, SESSION_START.timestamp(), time.time(), "bot first ran late (box/supervisor not running at session start)")
    elif st.get("last_update"):
        try:
            lu = dt.datetime.strptime(st["last_update"], "%Y-%m-%d %H:%M:%S CT").replace(tzinfo=CT).timestamp()
            if time.time() - lu > CFG["gap_threshold_s"]:
                note_gap(st, lu, time.time(), "between previous bot process's last state write and this restart")
        except Exception:
            pass
    tick("loop start")
    while now_ct() < SESSION_END:
        if should_handoff():
            handoff_exit(st, "mid-session")
            return
        noww = time.time()
        tick("main loop")
        try:
            open(HEARTBEAT, "w").write(str(noww))
            if noww - last_hb >= CFG["heartbeat_every_s"]:
                last_hb = noww; heartbeat(st, started)
            monitor(st)
            if time.time() - last_scan >= CFG["scan_interval_s"]:
                last_scan = time.time()
                scan(st, cache)
                json.dump(cache, open(CACHE, "w"))
                if st["equity_curve"][-1]["t"][:15] != ts()[:15]:  # ~ every 10 min snapshot
                    st["equity_curve"].append(dict(t=ts(), equity=st["equity"], event="MARK"))
            save_state(st)
        except Exception as e:
            st["counters"]["errors"] += 1
            log(st, "ERROR", f"{type(e).__name__}: {e} | {traceback.format_exc().splitlines()[-3:]}")
            save_state(st)
        if DRY_RUN_CYCLES and st["counters"]["scan_cycles"] - cycles_at_start >= DRY_RUN_CYCLES:
            log(st, "STATUS", f"DRY RUN: stopping after {DRY_RUN_CYCLES} cycles"); save_state(st); return
        if should_handoff():
            handoff_exit(st, "mid-session")
            return
        time.sleep(CFG["monitor_interval_s"])
        tick("after sleep")
    tick("session end")
    # session end: close everything at live quote
    sp = sol_usd(st)
    for pos in list(st["open_positions"]):
        pos.pop("pending_part2", None)
        close_part(st, pos, 1, "SESSION_END 07:00 CT", sp, pos.get("last_px"))
    mark_equity(st, {})
    st["equity_curve"].append(dict(t=ts(), equity=st["equity"], event="END"))
    st["status"] = "FINISHED"; st["status_reason"] = "07:00 CT session end"
    log(st, "STATUS", f"Session finished. End balance ${st['cash']:.2f} (start ${st['start_balance']:.2f}), trades={len(st['closed_trades'])}, W/L {st['wins']}/{st['losses']}, gaps={len(st.get('gaps', []))}")
    save_state(st)
    os.system(f"{sys.executable} {os.path.join(CODE_DIR, 'recap.py')}")

if __name__ == "__main__":
    main()
