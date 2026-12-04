# Overnight paper-trading recap (SIMULATED - no real trades)

Generated 2026-12-04 04:30 CT. Session 2026-12-02 00:45:52 CT -> 2026-12-02T07:00:00 CT. Status: **HANDOFF** force-end 2026-12-04T04:30:00 CT

## Balance
- Start balance: $70.00
- End balance (cash): $180.06
- End equity (incl. any open): $235.26
- Net P/L: $+165.26 (+236.1%)
- Peak equity: $243.86 | max drawdown from peak: -12.4%
- Drawdown pause triggered: no

## Trades
- Total trades (closed positions): 15 | wins 7 / losses 8 | win rate 47%
- Open positions at recap time: 1
- Best trade: Jesus (4nudep46jxo3zfFX17dtVGDSrw2PGGHuVioxXLbypump) $+60.82 (+225.8%), exit: RUNNER_TRAIL_STOP 25% off peak (x4.06)
- Worst trade: HI (FHDLdens5Yg4UEK4om7Do9jv3joSJ9NmsvPAD44Npump) $-9.09 (-23.6%), exit: HARD_STOP -20.7%
- Avg trade P/L: $+7.51; avg hold: n/a

## Top 3 coins by profit
1. Jesus (4nudep46jxo3zfFX17dtVGDSrw2PGGHuVioxXLbypump): $+60.82
2. q/acc (HZaqG2tQp82rWueMWVAAvsVdHZh1GUXzbKFqBAdLpump): $+39.50
3. DCTY (ae9Pkqg1WPT4xZLLYxULj2Ck41a5qQGj2yZiTjQpump): $+19.84

## Exit reasons
- HARD_STOP: 9
- TIME_STOP: 3
- LP_PULL/RUG: 1
- SESSION_END: 1
- RUNNER_TRAIL_STOP: 1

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
| 8 | ELON | 2026-12-04 00:06:28 CT | $27.23 | +0.39 | +1.4% | NEW_PAIR+HOLDER_GROWTH | HARD_STOP -17.2% |
| 9 | Jesus | 2026-12-04 00:00:09 CT | $26.94 | +60.82 | +225.8% | NEW_PAIR+HOLDER_GROWTH | RUNNER_TRAIL_STOP 25% off peak (x4.06) |
| 10 | Emmy | 2026-12-04 00:59:04 CT | $39.19 | -5.42 | -13.8% | VOLUME_SPIKE+HOLDER_GROWTH | HARD_STOP -14.5% |
| 11 | Emmy | 2026-12-04 01:00:05 CT | $38.10 | -5.52 | -14.5% | VOLUME_SPIKE+HOLDER_GROWTH | HARD_STOP -13.5% |
| 12 | Banger | 2026-12-04 01:30:30 CT | $20.49 | -4.22 | -20.6% | NEW_PAIR+HOLDER_GROWTH | HARD_STOP -16.3% |
| 13 | DCTY | 2026-12-04 01:07:04 CT | $18.50 | +19.84 | +107.2% | NEW_PAIR+BUY_RATIO | TIME_STOP 25 min (x2.11) |
| 14 | Banger | 2026-12-04 01:34:05 CT | $40.12 | -8.92 | -22.2% | NEW_PAIR+HOLDER_GROWTH | HARD_STOP -19.5% |
| 15 | HI | 2026-12-04 04:11:57 CT | $38.50 | -9.09 | -23.6% | NEW_PAIR+HOLDER_GROWTH | HARD_STOP -20.7% |

## Scanner / filter stats
- Scan cycles: 818 | unique tokens discovered: 19111 | pair evaluations: 396790 | filter hits: 396543 | errors: 0 | restarts: 4
- universe_liq: 329821
- universe_vol: 26000
- universe_age: 14583
- universe_dex: 13785
- universe_lp: 11563
- scanner_lt2: 592
- rugcheck_fail: 65
- rugcheck_unavailable: 62
- universe_holders: 58
- no_chase: 11
- session_end: 2
- executor_reject: 1

## Scan coverage
- Cycles: 818 | first: 2026-12-02 00:46:09 CT | last: 2026-12-04 04:29:54 CT | heartbeats: 75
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
- jupiter_price: 455 ok / 0 fail 
- dexscreener_profiles: 818 ok / 0 fail 
- dexscreener_boosts: 818 ok / 0 fail 
- geckoterminal: 2916 ok / 356 fail - last error: err
- rugcheck_new_tokens: 812 ok / 6 fail - last error: err
- dexscreener_tokens: 26779 ok / 1 fail - last error: err
- rugcheck_report: 6462 ok / 62 fail - last error: 502
- jupiter_quote: 171 ok / 18 fail - last error: 400
- geckoterminal_ohlcv: 19 ok / 0 fail 

Full log: /home/runner/work/overnight-paper-trader/overnight-paper-trader/trades.log
State: /home/runner/work/overnight-paper-trader/overnight-paper-trader/state.json
