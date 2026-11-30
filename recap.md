# Overnight paper-trading recap (SIMULATED - no real trades)

Generated 2026-11-30 07:00 CT. Session 2026-11-29 23:51:15 CT -> 2026-11-30T07:00:00 CT. Status: **FINISHED** 07:00 CT session end

## Balance
- Start balance: $70.00
- End balance (cash): $89.72
- End equity (incl. any open): $89.72
- Net P/L: $+19.72 (+28.2%)
- Peak equity: $106.40 | max drawdown from peak: -22.1%
- Drawdown pause triggered: no

## Trades
- Total trades (closed positions): 15 | wins 3 / losses 12 | win rate 20%
- Open positions at recap time: 0
- Best trade: BUBBLE (Dx7YzRpxZa1yDDvRZSMnXhrkbavhdSxj6JnKuQMpump) $+21.64 (+156.7%), exit: TIME_STOP 25 min (x2.56)
- Worst trade: RIKU (CST6aiTeqZ5kGNHTMDQycevNhGtkdmRuMngFA2AHpump) $-6.10 (-28.9%), exit: HARD_STOP -25.7%
- Avg trade P/L: $+1.31; avg hold: n/a

## Top 3 coins by profit
1. BUBBLE (Dx7YzRpxZa1yDDvRZSMnXhrkbavhdSxj6JnKuQMpump): $+21.64
2. Fortnite2 (QuFhcJECUB3pZZyKgwyKWcRoTbWTFQ8UcdNNavqpump): $+17.09
3. DUCK (7jx6yAoM1EpShvFTeS6YsVAq9Myr3LWGapQERQgHpump): $+4.38

## Exit reasons
- HARD_STOP: 11
- TIME_STOP: 4

## All trades
| # | Coin | Entry (CT) | Cost | P/L $ | P/L % | Signals | Final exit |
|---|---|---|---|---|---|---|---|
| 1 | NPC | 2026-11-29 23:57:39 CT | $14.00 | -1.91 | -13.7% | NEW_PAIR+HOLDER_GROWTH | HARD_STOP -13.6% |
| 2 | NPC | 2026-11-30 00:01:49 CT | $14.00 | -1.37 | -9.8% | NEW_PAIR+HOLDER_GROWTH | HARD_STOP -14.0% |
| 3 | NPC | 2026-11-30 00:04:37 CT | $6.83 | -1.17 | -17.2% | NEW_PAIR+HOLDER_GROWTH | HARD_STOP -14.2% |
| 4 | NPC | 2026-11-30 00:07:49 CT | $6.58 | -0.89 | -13.5% | NEW_PAIR+HOLDER_GROWTH | HARD_STOP -16.8% |
| 5 | DUCK | 2026-11-29 23:57:39 CT | $14.00 | +4.38 | +31.2% | NEW_PAIR+HOLDER_GROWTH | TIME_STOP 25 min (x1.32) |
| 6 | BUBBLE | 2026-11-30 01:46:37 CT | $13.81 | +21.64 | +156.7% | NEW_PAIR+BUY_RATIO | TIME_STOP 25 min (x2.56) |
| 7 | PEPE | 2026-11-30 02:37:33 CT | $18.13 | -2.21 | -12.2% | NEW_PAIR+HOLDER_GROWTH | HARD_STOP -15.4% |
| 8 | Fortnite2 | 2026-11-30 02:57:10 CT | $17.69 | +17.09 | +96.6% | NEW_PAIR+BUY_RATIO | TIME_STOP 25 min (x1.99) |
| 9 | Bully | 2026-11-30 03:13:43 CT | $20.71 | -0.03 | -0.1% | NEW_PAIR+BUY_RATIO | TIME_STOP 25 min (x1.00) |
| 10 | RIKU | 2026-11-30 03:42:46 CT | $21.11 | -6.10 | -28.9% | NEW_PAIR+HOLDER_GROWTH | HARD_STOP -25.7% |
| 11 | RIKU | 2026-11-30 03:50:35 CT | $9.94 | -2.34 | -23.6% | NEW_PAIR+HOLDER_GROWTH | HARD_STOP -24.2% |
| 12 | tremps | 2026-11-30 06:06:39 CT | $9.71 | -1.51 | -15.6% | NEW_PAIR+HOLDER_GROWTH | HARD_STOP -15.2% |
| 13 | tremps | 2026-11-30 06:08:27 CT | $9.56 | -3.11 | -32.5% | NEW_PAIR+HOLDER_GROWTH | HARD_STOP -16.8% |
| 14 | tremps | 2026-11-30 06:20:30 CT | $9.25 | -1.93 | -20.8% | NEW_PAIR+HOLDER_GROWTH | HARD_STOP -15.8% |
| 15 | tremps | 2026-11-30 06:22:15 CT | $9.05 | -0.81 | -9.0% | NEW_PAIR+HOLDER_GROWTH | HARD_STOP -12.5% |

## Scanner / filter stats
- Scan cycles: 414 | unique tokens discovered: 8575 | pair evaluations: 197421 | filter hits: 197237 | errors: 0 | restarts: 1
- universe_liq: 168674
- universe_vol: 12089
- universe_age: 6471
- universe_lp: 6209
- universe_dex: 3654
- scanner_lt2: 73
- universe_holders: 42
- rugcheck_fail: 20
- no_chase: 4
- executor_reject: 1

## Scan coverage
- Cycles: 414 | first: 2026-11-29 23:51:33 CT | last: 2026-11-30 07:00:32 CT | heartbeats: 36
- Gaps > 5 min: 1, total 51 min uncovered
  - 2026-11-29 23:00:00 CT -> 2026-11-29 23:51:15 CT (51.3 min, bot first ran late (box/supervisor not running at session start))

## Signal availability
- NEW_PAIR: AVAILABLE - pair created <= 60 min ago (DexScreener pairCreatedAt).
- VOLUME_SPIKE: AVAILABLE - 5m volume > 5x the average 5m volume of the prior part of the last hour (DexScreener volume.m5/h1).
- BUY_RATIO: AVAILABLE - 5m buys/(buys+sells) > 70% (DexScreener txns.m5).
- HOLDER_GROWTH: PARTIAL - computed only from this bot's own RugCheck totalHolders snapshots (>=4 min apart, within 20 min, >= +5%). No indexer holder-history feed; never fires on first sighting.
- SMART_MONEY: UNAVAILABLE - user confirmed no smart-money wallet list is coming; signal dropped. Never counted as fired.
- KOL_BUY: UNAVAILABLE - user confirmed no KOL wallet list is coming; signal dropped. Never counted as fired.

## Data sources (ok / fail calls)
- jupiter_price: 219 ok / 0 fail 
- dexscreener_profiles: 414 ok / 0 fail 
- dexscreener_boosts: 414 ok / 0 fail 
- geckoterminal: 1474 ok / 182 fail - last error: err
- rugcheck_new_tokens: 413 ok / 1 fail - last error: 502
- dexscreener_tokens: 12702 ok / 0 fail 
- rugcheck_report: 3317 ok / 0 fail 
- geckoterminal_ohlcv: 7 ok / 0 fail 
- jupiter_quote: 154 ok / 0 fail 

Full log: /home/runner/work/overnight-paper-trader/overnight-paper-trader/trades.log
State: /home/runner/work/overnight-paper-trader/overnight-paper-trader/state.json
