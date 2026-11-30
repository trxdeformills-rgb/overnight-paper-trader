# Overnight paper-trading recap (SIMULATED - no real trades)

Generated 2026-11-29 21:07 CT. Session 2026-11-29 21:06:10 CT -> 2026-11-29T21:26:10 CT. Status: **RUNNING** 

## Balance
- Start balance: $70.00
- End balance (cash): $70.00
- End equity (incl. any open): $70.00
- Net P/L: $+0.00 (+0.0%)
- Peak equity: $70.00 | max drawdown from peak: 0.0%
- Drawdown pause triggered: no

## Trades
- Total trades (closed positions): 0 | wins 0 / losses 0
- Open positions at recap time: 0
- Best / worst trade: none - no position was opened.

## Top 3 coins by profit
- none (no trades)

## Scanner / filter stats
- Scan cycles: 2 | unique tokens discovered: 101 | pair evaluations: 187 | filter hits: 187 | errors: 0 | restarts: 0
- universe_liq: 122
- universe_age: 34
- rugcheck_unavailable: 19
- universe_vol: 12

## Scan coverage
- Cycles: 2 | first: 2026-11-29 21:06:27 CT | last: 2026-11-29 21:07:26 CT | heartbeats: 1
- Gaps > 5 min: 0 (full coverage)

## Signal availability
- NEW_PAIR: AVAILABLE - pair created <= 60 min ago (DexScreener pairCreatedAt).
- VOLUME_SPIKE: AVAILABLE - 5m volume > 5x the average 5m volume of the prior part of the last hour (DexScreener volume.m5/h1).
- BUY_RATIO: AVAILABLE - 5m buys/(buys+sells) > 70% (DexScreener txns.m5).
- HOLDER_GROWTH: PARTIAL - computed only from this bot's own RugCheck totalHolders snapshots (>=4 min apart, within 20 min, >= +5%). No indexer holder-history feed; never fires on first sighting.
- SMART_MONEY: UNAVAILABLE - user confirmed no smart-money wallet list is coming; signal dropped. Never counted as fired.
- KOL_BUY: UNAVAILABLE - user confirmed no KOL wallet list is coming; signal dropped. Never counted as fired.

## Data sources (ok / fail calls)
- jupiter_price: 1 ok / 0 fail 
- dexscreener_profiles: 2 ok / 0 fail 
- dexscreener_boosts: 2 ok / 0 fail 
- geckoterminal: 7 ok / 1 fail - last error: err
- rugcheck_new_tokens: 0 ok / 2 fail - last error: 502
- dexscreener_tokens: 7 ok / 0 fail 
- rugcheck_report: 0 ok / 19 fail - last error: 502

Full log: smoke-out/trades.log
State: smoke-out/state.json
