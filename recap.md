# Overnight paper-trading recap (SIMULATED - no real trades)

Generated 2026-12-02 04:30 CT. Session 2026-12-02 00:45:52 CT -> 2026-12-02T07:00:00 CT. Status: **HANDOFF** force-end 2026-12-02T04:30:00 CT

## Balance
- Start balance: $70.00
- End balance (cash): $79.36
- End equity (incl. any open): $79.36
- Net P/L: $+9.36 (+13.4%)
- Peak equity: $79.36 | max drawdown from peak: -10.1%
- Drawdown pause triggered: no

## Trades
- Total trades (closed positions): 2 | wins 1 / losses 1 | win rate 50%
- Open positions at recap time: 0
- Best trade: Jellykit (As3rxG4S3zAfWiKfxdJmZNP2YERkif94yio9MZ7Jpump) $+14.00 (+107.1%), exit: LP_PULL/RUG (rugged=False, LP locked 0%)
- Worst trade: LAURA (7fpujBUuKvTumBnZFBVcf7ppEepaUAde2mbWXhzApump) $-4.64 (-33.1%), exit: HARD_STOP -32.9%
- Avg trade P/L: $+4.68; avg hold: n/a

## Top 3 coins by profit
1. Jellykit (As3rxG4S3zAfWiKfxdJmZNP2YERkif94yio9MZ7Jpump): $+14.00
2. LAURA (7fpujBUuKvTumBnZFBVcf7ppEepaUAde2mbWXhzApump): $-4.64

## Exit reasons
- HARD_STOP: 1
- LP_PULL/RUG: 1

## All trades
| # | Coin | Entry (CT) | Cost | P/L $ | P/L % | Signals | Final exit |
|---|---|---|---|---|---|---|---|
| 1 | LAURA | 2026-12-02 01:04:39 CT | $14.00 | -4.64 | -33.1% | BUY_RATIO+HOLDER_GROWTH | HARD_STOP -32.9% |
| 2 | Jellykit | 2026-12-02 02:46:26 CT | $13.07 | +14.00 | +107.1% | NEW_PAIR+HOLDER_GROWTH | LP_PULL/RUG (rugged=False, LP locked 0%) |

## Scanner / filter stats
- Scan cycles: 229 | unique tokens discovered: 5087 | pair evaluations: 105303 | filter hits: 105286 | errors: 0 | restarts: 0
- universe_liq: 86304
- universe_vol: 8087
- universe_age: 3614
- universe_dex: 3582
- universe_lp: 3333
- scanner_lt2: 310
- universe_holders: 18
- rugcheck_fail: 15
- rugcheck_unavailable: 15
- no_chase: 8

## Scan coverage
- Cycles: 229 | first: 2026-12-02 00:46:09 CT | last: 2026-12-02 04:29:48 CT | heartbeats: 22
- Gaps > 5 min: 1, total 106 min uncovered
  - 2026-12-01 23:00:00 CT -> 2026-12-02 00:45:52 CT (105.9 min, bot first ran late (box/supervisor not running at session start))

## Signal availability
- NEW_PAIR: AVAILABLE - pair created <= 60 min ago (DexScreener pairCreatedAt).
- VOLUME_SPIKE: AVAILABLE - 5m volume > 5x the average 5m volume of the prior part of the last hour (DexScreener volume.m5/h1).
- BUY_RATIO: AVAILABLE - 5m buys/(buys+sells) > 70% (DexScreener txns.m5).
- HOLDER_GROWTH: PARTIAL - computed only from this bot's own RugCheck totalHolders snapshots (>=4 min apart, within 20 min, >= +5%). No indexer holder-history feed; never fires on first sighting.
- SMART_MONEY: UNAVAILABLE - user confirmed no smart-money wallet list is coming; signal dropped. Never counted as fired.
- KOL_BUY: UNAVAILABLE - user confirmed no KOL wallet list is coming; signal dropped. Never counted as fired.

## Data sources (ok / fail calls)
- jupiter_price: 131 ok / 0 fail 
- dexscreener_profiles: 229 ok / 0 fail 
- dexscreener_boosts: 229 ok / 0 fail 
- geckoterminal: 825 ok / 91 fail - last error: err
- rugcheck_new_tokens: 229 ok / 0 fail 
- dexscreener_tokens: 6418 ok / 1 fail - last error: err
- rugcheck_report: 1966 ok / 15 fail - last error: 400
- jupiter_quote: 20 ok / 18 fail - last error: 400
- geckoterminal_ohlcv: 11 ok / 0 fail 

Full log: /home/runner/work/overnight-paper-trader/overnight-paper-trader/trades.log
State: /home/runner/work/overnight-paper-trader/overnight-paper-trader/state.json
