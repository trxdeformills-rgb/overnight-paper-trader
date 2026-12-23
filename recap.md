# Overnight paper-trading recap (SIMULATED - no real trades)

Generated 2026-12-23 04:30 CT. Session 2026-12-15 23:17:04 CT -> 2026-12-16T07:00:00 CT. Status: **HANDOFF** force-end 2026-12-23T04:30:00 CT

## Balance
- Start balance: $70.00
- End balance (cash): $47.29
- End equity (incl. any open): $47.29
- Net P/L: $-22.71 (-32.4%)
- Peak equity: $75.77 | max drawdown from peak: -37.6%
- Drawdown pause triggered: YES - force-end 2026-12-23T04:30:00 CT

## Trades
- Total trades (closed positions): 5 | wins 1 / losses 4 | win rate 20%
- Open positions at recap time: 0
- Best trade: SONNY (5Lb4LYNjtpzgagrcKR6vxvkMfwjs4wovt4XX8podpump) $+3.85 (+60.8%), exit: LP_PULL/RUG (rugged=False, LP locked 55%)
- Worst trade: ZERO (FEB24gXFQgv88RZB49dSGLR4g6yBohaYpKkRBvp9pump) $-19.95 (-98.9%), exit: HARD_STOP -98.7%
- Avg trade P/L: $-4.54; avg hold: n/a

## Top 3 coins by profit
1. SONNY (5Lb4LYNjtpzgagrcKR6vxvkMfwjs4wovt4XX8podpump): $-0.14
2. TOPPURR (iXyj67sxgH4VKwFSRH9CE5wm4eXhTsxTMhq9jDdpump): $-2.62
3. ZERO (FEB24gXFQgv88RZB49dSGLR4g6yBohaYpKkRBvp9pump): $-19.95

## Exit reasons
- HARD_STOP: 3
- DEV_SELL: 1
- LP_PULL/RUG: 1

## All trades
| # | Coin | Entry (CT) | Cost | P/L $ | P/L % | Signals | Final exit |
|---|---|---|---|---|---|---|---|
| 1 | TOPPURR | 2026-12-16 00:42:04 CT | $14.00 | -2.62 | -18.7% | NEW_PAIR+BUY_RATIO | HARD_STOP -18.6% |
| 2 | SONNY | 2026-12-16 00:42:57 CT | $20.49 | -2.06 | -10.1% | NEW_PAIR+BUY_RATIO+HOLDER_GROWTH | DEV_SELL (creator balance 9590554691989 -> 0) |
| 3 | SONNY | 2026-12-16 00:45:56 CT | $9.80 | -1.93 | -19.7% | NEW_PAIR+BUY_RATIO+HOLDER_GROWTH | HARD_STOP -20.0% |
| 4 | SONNY | 2026-12-16 00:48:57 CT | $6.34 | +3.85 | +60.8% | NEW_PAIR+HOLDER_GROWTH | LP_PULL/RUG (rugged=False, LP locked 55%) |
| 5 | ZERO | 2026-12-16 02:21:53 CT | $20.17 | -19.95 | -98.9% | NEW_PAIR+BUY_RATIO+HOLDER_GROWTH | HARD_STOP -98.7% |

## Scanner / filter stats
- Scan cycles: 3674 | unique tokens discovered: 93118 | pair evaluations: 2097239 | filter hits: 2097194 | errors: 0 | restarts: 14
- universe_liq: 1852917
- universe_vol: 118506
- universe_age: 61887
- universe_lp: 33825
- universe_dex: 28013
- scanner_lt2: 850
- dd_pause: 434
- rugcheck_fail: 215
- rugcheck_unavailable: 204
- universe_holders: 202
- no_chase: 130
- universe_freeze: 11

## Scan coverage
- Cycles: 3674 | first: 2026-12-15 23:17:16 CT | last: 2026-12-23 04:30:08 CT | heartbeats: 325
- Gaps > 5 min: 1, total 17 min uncovered
  - 2026-12-15 23:00:00 CT -> 2026-12-15 23:17:04 CT (17.1 min, bot first ran late (box/supervisor not running at session start))

## Signal availability
- NEW_PAIR: AVAILABLE - pair created <= 60 min ago (DexScreener pairCreatedAt).
- VOLUME_SPIKE: AVAILABLE - 5m volume > 5x the average 5m volume of the prior part of the last hour (DexScreener volume.m5/h1).
- BUY_RATIO: AVAILABLE - 5m buys/(buys+sells) > 70% (DexScreener txns.m5).
- HOLDER_GROWTH: PARTIAL - computed only from this bot's own RugCheck totalHolders snapshots (>=4 min apart, within 20 min, >= +5%). No indexer holder-history feed; never fires on first sighting.
- SMART_MONEY: UNAVAILABLE - user confirmed no smart-money wallet list is coming; signal dropped. Never counted as fired.
- KOL_BUY: UNAVAILABLE - user confirmed no KOL wallet list is coming; signal dropped. Never counted as fired.

## Data sources (ok / fail calls)
- jupiter_price: 1905 ok / 0 fail 
- dexscreener_profiles: 3674 ok / 0 fail 
- dexscreener_boosts: 3674 ok / 0 fail 
- geckoterminal: 12590 ok / 2106 fail - last error: err
- rugcheck_new_tokens: 3674 ok / 0 fail 
- dexscreener_tokens: 131248 ok / 0 fail 
- rugcheck_report: 18308 ok / 204 fail - last error: 400
- jupiter_quote: 51 ok / 0 fail 
- geckoterminal_ohlcv: 269 ok / 13 fail - last error: err

Full log: /home/runner/work/overnight-paper-trader/overnight-paper-trader/trades.log
State: /home/runner/work/overnight-paper-trader/overnight-paper-trader/state.json
