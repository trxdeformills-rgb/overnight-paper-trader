# Overnight paper-trading recap (SIMULATED - no real trades)

Generated 2026-12-03 07:00 CT. Session 2026-12-02 00:45:52 CT -> 2026-12-02T07:00:00 CT. Status: **FINISHED** 07:00 CT session end

## Balance
- Start balance: $70.00
- End balance (cash): $134.71
- End equity (incl. any open): $134.71
- Net P/L: $+64.71 (+92.4%)
- Peak equity: $139.89 | max drawdown from peak: -10.1%
- Drawdown pause triggered: no

## Trades
- Total trades (closed positions): 7 | wins 4 / losses 3 | win rate 57%
- Open positions at recap time: 0
- Best trade: q/acc (HZaqG2tQp82rWueMWVAAvsVdHZh1GUXzbKFqBAdLpump) $+32.13 (+168.8%), exit: TIME_STOP 25 min (x3.07)
- Worst trade: LAURA (7fpujBUuKvTumBnZFBVcf7ppEepaUAde2mbWXhzApump) $-4.64 (-33.1%), exit: HARD_STOP -32.9%
- Avg trade P/L: $+9.24; avg hold: n/a

## Top 3 coins by profit
1. q/acc (HZaqG2tQp82rWueMWVAAvsVdHZh1GUXzbKFqBAdLpump): $+39.50
2. ดุบ่ (9cR9ZDLUjFsgWUSV2sPniq86xcddXqxpWsm94qoxpump): $+19.49
3. Jellykit (As3rxG4S3zAfWiKfxdJmZNP2YERkif94yio9MZ7Jpump): $+14.00

## Exit reasons
- HARD_STOP: 3
- TIME_STOP: 2
- LP_PULL/RUG: 1
- SESSION_END: 1

## All trades
| # | Coin | Entry (CT) | Cost | P/L $ | P/L % | Signals | Final exit |
|---|---|---|---|---|---|---|---|
| 1 | LAURA | 2026-12-02 01:04:39 CT | $14.00 | -4.64 | -33.1% | BUY_RATIO+HOLDER_GROWTH | HARD_STOP -32.9% |
| 2 | Jellykit | 2026-12-02 02:46:26 CT | $13.07 | +14.00 | +107.1% | NEW_PAIR+HOLDER_GROWTH | LP_PULL/RUG (rugged=False, LP locked 0%) |
| 3 | ดุบ่ | 2026-12-02 06:53:09 CT | $15.87 | -3.50 | -22.1% | NEW_PAIR+HOLDER_GROWTH | HARD_STOP -27.0% |
| 4 | ดุบ่ | 2026-12-02 06:54:55 CT | $15.17 | +23.00 | +151.6% | NEW_PAIR+HOLDER_GROWTH | SESSION_END 07:00 CT |
| 5 | SFC | 2026-12-03 01:09:24 CT | $19.77 | -3.64 | -18.4% | NEW_PAIR+HOLDER_GROWTH | HARD_STOP -13.7% |
| 6 | q/acc | 2026-12-03 02:03:47 CT | $19.04 | +32.13 | +168.8% | NEW_PAIR+HOLDER_GROWTH | TIME_STOP 25 min (x3.07) |
| 7 | q/acc | 2026-12-03 02:37:08 CT | $25.47 | +7.37 | +28.9% | NEW_PAIR+HOLDER_GROWTH | TIME_STOP 25 min (x1.32) |

## Scanner / filter stats
- Scan cycles: 498 | unique tokens discovered: 11785 | pair evaluations: 230592 | filter hits: 230508 | errors: 0 | restarts: 3
- universe_liq: 190837
- universe_vol: 15093
- universe_age: 8736
- universe_dex: 8512
- universe_lp: 6768
- scanner_lt2: 441
- rugcheck_unavailable: 62
- universe_holders: 24
- rugcheck_fail: 24
- no_chase: 9
- session_end: 2

## Scan coverage
- Cycles: 498 | first: 2026-12-02 00:46:09 CT | last: 2026-12-03 06:59:56 CT | heartbeats: 47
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
- jupiter_price: 282 ok / 0 fail 
- dexscreener_profiles: 498 ok / 0 fail 
- dexscreener_boosts: 498 ok / 0 fail 
- geckoterminal: 1791 ok / 201 fail - last error: err
- rugcheck_new_tokens: 493 ok / 5 fail - last error: 502
- dexscreener_tokens: 15646 ok / 1 fail - last error: err
- rugcheck_report: 3842 ok / 62 fail - last error: 502
- jupiter_quote: 72 ok / 18 fail - last error: 400
- geckoterminal_ohlcv: 15 ok / 0 fail 

Full log: /home/runner/work/overnight-paper-trader/overnight-paper-trader/trades.log
State: /home/runner/work/overnight-paper-trader/overnight-paper-trader/state.json
