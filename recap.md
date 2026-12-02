# Overnight paper-trading recap (SIMULATED - no real trades)

Generated 2026-12-02 07:00 CT. Session 2026-12-02 00:45:52 CT -> 2026-12-02T07:00:00 CT. Status: **FINISHED** 07:00 CT session end

## Balance
- Start balance: $70.00
- End balance (cash): $98.86
- End equity (incl. any open): $98.86
- Net P/L: $+28.86 (+41.2%)
- Peak equity: $98.86 | max drawdown from peak: -10.1%
- Drawdown pause triggered: no

## Trades
- Total trades (closed positions): 4 | wins 2 / losses 2 | win rate 50%
- Open positions at recap time: 0
- Best trade: ดุบ่ (9cR9ZDLUjFsgWUSV2sPniq86xcddXqxpWsm94qoxpump) $+23.00 (+151.6%), exit: SESSION_END 07:00 CT
- Worst trade: LAURA (7fpujBUuKvTumBnZFBVcf7ppEepaUAde2mbWXhzApump) $-4.64 (-33.1%), exit: HARD_STOP -32.9%
- Avg trade P/L: $+7.21; avg hold: n/a

## Top 3 coins by profit
1. ดุบ่ (9cR9ZDLUjFsgWUSV2sPniq86xcddXqxpWsm94qoxpump): $+19.49
2. Jellykit (As3rxG4S3zAfWiKfxdJmZNP2YERkif94yio9MZ7Jpump): $+14.00
3. LAURA (7fpujBUuKvTumBnZFBVcf7ppEepaUAde2mbWXhzApump): $-4.64

## Exit reasons
- HARD_STOP: 2
- LP_PULL/RUG: 1
- SESSION_END: 1

## All trades
| # | Coin | Entry (CT) | Cost | P/L $ | P/L % | Signals | Final exit |
|---|---|---|---|---|---|---|---|
| 1 | LAURA | 2026-12-02 01:04:39 CT | $14.00 | -4.64 | -33.1% | BUY_RATIO+HOLDER_GROWTH | HARD_STOP -32.9% |
| 2 | Jellykit | 2026-12-02 02:46:26 CT | $13.07 | +14.00 | +107.1% | NEW_PAIR+HOLDER_GROWTH | LP_PULL/RUG (rugged=False, LP locked 0%) |
| 3 | ดุบ่ | 2026-12-02 06:53:09 CT | $15.87 | -3.50 | -22.1% | NEW_PAIR+HOLDER_GROWTH | HARD_STOP -27.0% |
| 4 | ดุบ่ | 2026-12-02 06:54:55 CT | $15.17 | +23.00 | +151.6% | NEW_PAIR+HOLDER_GROWTH | SESSION_END 07:00 CT |

## Scanner / filter stats
- Scan cycles: 255 | unique tokens discovered: 5781 | pair evaluations: 115522 | filter hits: 115497 | errors: 0 | restarts: 1
- universe_liq: 94464
- universe_vol: 8645
- universe_dex: 4396
- universe_age: 3969
- universe_lp: 3632
- scanner_lt2: 331
- universe_holders: 18
- rugcheck_fail: 16
- rugcheck_unavailable: 15
- no_chase: 9
- session_end: 2

## Scan coverage
- Cycles: 255 | first: 2026-12-02 00:46:09 CT | last: 2026-12-02 07:00:01 CT | heartbeats: 25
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
- jupiter_price: 147 ok / 0 fail 
- dexscreener_profiles: 255 ok / 0 fail 
- dexscreener_boosts: 255 ok / 0 fail 
- geckoterminal: 913 ok / 107 fail - last error: err
- rugcheck_new_tokens: 255 ok / 0 fail 
- dexscreener_tokens: 7433 ok / 1 fail - last error: err
- rugcheck_report: 2140 ok / 15 fail - last error: 400
- jupiter_quote: 41 ok / 18 fail - last error: 400
- geckoterminal_ohlcv: 14 ok / 0 fail 

Full log: /home/runner/work/overnight-paper-trader/overnight-paper-trader/trades.log
State: /home/runner/work/overnight-paper-trader/overnight-paper-trader/state.json
