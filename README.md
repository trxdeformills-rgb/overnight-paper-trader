# Overnight Solana paper trader

**PAPER TRADING ONLY.** Simulated fills from live public quotes. No wallet, no keys, no signed or sent transactions, no secrets in this repo.

Runs on GitHub Actions (public repo = free minutes, and the runner does not sleep the way a Grok Bot computer does). The 23:00–07:00 America/Chicago night is split across two jobs because a GitHub-hosted job caps at 6 hours:

| Job | Window (CT) | Workflow | Cron (UTC) |
|---|---|---|---|
| First half | 23:00–04:30 | `night-first` | 04:40, 04:45, 04:50, 05:00 |
| Second half | 04:30–07:00 | `night-second` | 10:28, 10:30, 10:40, 11:00 |

`night-first` is scheduled 20 minutes early and the bot waits until 23:00 CT. It then exits cleanly at 04:30 CT, **leaves open positions in `state.json`**, and commits results. `night-second` checks out the latest `main` (not the stale trigger SHA) and resumes through 07:00 CT, when any still-open position is closed at the live quote.

Backup cron times exist because GitHub scheduled workflows can start late. A time-window gate plus a shared concurrency group makes extra or queued runs no-op instead of starting a second trader.

## Session rules (same as night 2 on the box)

- Start balance: **$70** simulated
- Liquidity floor: **$15,000**
- Age ≤ 6h, 5m volume ≥ $25k, ≥ 300 holders, mint/freeze/LP safety
- Take-profit ladder: 40% at 2x / 30% at 4x / 30% runner with 25% trail
- Stop −12%, time stop 25 min, −30% drawdown pause
- Data (read-only): DexScreener, GeckoTerminal, RugCheck, Jupiter lite-api

## Where morning results land

After each job (and at 07:00 CT on the second job) these files are committed to `main`:

- `state.json` — balance, open/closed trades, gaps, API ok/fail counts
- `trades.log` — full event log
- `recap.md` — morning recap
- `bot.stdout`, `session.json`, `runtime_cache.json`

## Manual / smoke

```bash
# short API + commit-back test (writes under smoke-out/, not tonight's state)
gh workflow run smoke --repo <owner>/overnight-paper-trader

# manual night job (only runs if the clock is inside that job's window)
gh workflow run night-first --repo <owner>/overnight-paper-trader
gh workflow run night-second --repo <owner>/overnight-paper-trader
```

Local smoke:

```bash
pip install -r requirements.txt
python bot.py --dry-run-cycles 2 --duration-minutes 8 --out-dir /tmp/paper-smoke
```
