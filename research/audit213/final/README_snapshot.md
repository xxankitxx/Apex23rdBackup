# ApexOptions

A standalone Nifty options dashboard for **live market data and paper trading**. It buys calls or puts on paper with an all-in, whole-lot account starting at ₹1,00,000. It does not submit orders to the broker.

## Snapshot of 28 December 2026

[Doc 214, audit of the work of 26 to 28 December and what was mended](docs/214_AUDIT_OF_DOCS_198_TO_213_AND_MENDS_28DEC.md) · [Doc 202, AVWAP confirmation audit](docs/202_AVWAP_CONFIRMATION_AUDIT_26DEC.md) · [Doc 201, current evidence grades and shutdown investigation](docs/201_EVIDENCE_GRADES_AND_24DEC_SHUTDOWN_26DEC.md) · [Doc 200, saved grades and S/R extremes](docs/200_SAVED_GRADES_AND_DAILY_EXTREMES_26DEC.md) · [Scoring redesign](docs/199_SCORING_REDESIGN_AND_DAILY_LEVELS_26DEC.md)

This snapshot includes the current application, tests, research source, documentation, trained model, learning state and selected daily summaries. From 28 December it also includes the default Breeze profile, by the owner's decision. Historical raw feeds, paper-account archives, generated work areas and large derived exports remain local. Some research links and offline audits require those original files. Use the session command below to renew the day's login.

## Start on Windows

Use a synchronized Windows clock and connect mains power. The lead, three trials and five comparison books are included. Keep the terminal open during the session. The optional trained Forecast Lab layer is disabled in this snapshot. Its historical model used a different scikit-learn release. The current startup path uses the saved state.

Use **64-bit Python 3.13** with the Windows `py` launcher. Clone or extract the **whole repository** into a short, writable folder. Keep the supplied `data` directory alongside `apex`. The accounts use the saved learning state, rules, probability model and prior-session summaries. Install **Node.js 20 or later** on PATH for the session observer. Keep `research/audits/doc210` for the optional 24-book comparison. No separate research process, replay or raw tick archive is required to launch.

In PowerShell, open the folder containing `ApexOptions.cmd` and run this once.

```powershell
.\ApexOptions.cmd setup
```

Setup creates a project-local `.venv`, installs the versions tested on Windows from [the constraints file](requirements-win313.txt), checks dependencies and runs local diagnostics. Internet access is required to install packages. To repeat just the offline diagnostics use `.\ApexOptions.cmd check`. **Installation OK** confirms the local setup only.

### Each trading day

```powershell
.\ApexOptions.cmd session
.\ApexOptions.cmd start
```

1. Complete Breeze login in the browser. Paste the new session value or the redirect URL into the hidden prompt in PowerShell. The default profile is `secrets\breeze.json`. No `p2` profile is needed. This repository tracks the default profile, so keep daily session changes local.
2. `start` runs the online preflight. It starts the app only if preflight succeeds. To check connectivity without launching use `.\ApexOptions.cmd preflight`. If you get **NO-GO**, read the failed line. An expired session requires a new login. A busy port can mean the app is already open.
3. Check [the local dashboard](http://127.0.0.1:8780/) for fresh data, the configured paper accounts and the actual symbol coverage. The independent stock candle feed can be unavailable even when index quotes work. Forecast Lab starts alongside the engine. Use Ctrl+C to stop and wait for the final save message.
4. The 24 live paper comparisons are **switched off unless you ask for them**. To have them for one session, set `APEX_SHADOW24=1` in the same window before the start (PowerShell: `$env:APEX_SHADOW24 = "1"`). Then open **Other books → Shadow books today → [Compare 24 after costs](http://127.0.0.1:8780/shadow-24)** and confirm the report is current, processed frames are increasing and the data guard is clear. The raised thread level for the engine and the feed is switched off in the same way and is asked for with `APEX_THREAD_BOOST=1`. Neither has run in a live session yet. See [Doc 214](docs/214_AUDIT_OF_DOCS_198_TO_213_AND_MENDS_28DEC.md) for why, [Doc 211](docs/211_LIVE_SHADOW_COMPARISON_28DEC.md) for the accounting and [Doc 212](docs/212_WINDOWS_LAUNCH_AND_SHADOW_CHECKS_28DEC.md) for the Windows checks.

| Paper account | Purpose |
| --- | --- |
| Conductor | From 24 December 2026 the lead uses Pullback first, then Opening range |
| Original Summit | Baseline |
| Exits + Pressure | Exit and pressure changes |
| Advanced Entry | Entry changes |

The pair configuration also registers its comparison books. See apex/config.py and run_apex.py for the active roster. These accounts evaluate alternative decisions on the same market. Their balances are separate. See [Doc 166](docs/166_FOUR_ACCOUNT_READINESS_AND_DOC165_CLOSEOUT_22DEC.md) for the gross and estimated net figures.

### Date-dependent checks

The calendar is verified through 2026. On 23 December the second weekly expiry reaches 2027. **Incomplete annual coverage is a warning only.** Preflight and the live supervisor report it at startup. Dates in the incomplete year remain provisional until the [NSE derivatives calendar](https://www.nseindia.com/resources/exchange-communication-holidays) is updated. Known holidays, weekends, failed authentication and missing required contracts still fail preflight. The offline installation check also works on weekends.

Previous-session inputs are dated. SIDE WATCH and other panels can withhold readings when the corresponding nightly files are stale. The launcher does not schedule the separate [nightly maintenance](research/nightly_all.py). A fresh checkout cannot supply future sessions' history.

### Direct Python commands

The wrapper uses `.venv\Scripts\python.exe run_apex.py` with `check`, `session`, `preflight` and `live`. For a separate profile append `--profile NAME` consistently to each of the last three commands. For a demonstration with generated prices and no broker login use `.\.venv\Scripts\python.exe run_apex.py sim`. Simulation uses a separate data folder and different defaults from the live launch.

## Dashboard reference from the original release

This section describes the original books and learning loop. Use the table above for the current live paper accounts.

- **Header** — clock, feed state, Nifty / futures / VIX / ATM IV (and its 5-min change), tick age, hot-path time per packet, messages per second, paper capital and the day's P&L.
- **Ladder** — the ten hero contracts (weekly ATM ± 2, CE and PE), updated on every tick: LTP (flashes green/red), bid/ask, Δ, IV, volume per second, OI change, standing **buyers** and **sellers** as quantity (the tug bar) AND as number of orders, each with its rate class — REFILLING, HOLDING, DRAIN-SLOW, DRAIN-FAST, **PULLED** (sellers leaving, not being eaten) — plus the contract's **book→price** score (does its book lead its price right now). The header shows the ATM straddle against its VWAP (premium being bought or sold).
- **Trigger** — futures impulse z, basket synchrony up/down against the thresholds, the current episode (who moved first, how many heavyweights crossed, how old, IV since onset), the exact reason the champion is or isn't trading, and five advisors' would-veto verdicts.
- **Heavyweights** — every tracked stock's 15-second move converted into Nifty points, its z-score and volume vs its own baseline; the first mover is outlined.
- **Pressure & force** — CE walls (resistance) and PE walls (support) from the chain, room to the next wall, and the force detector on the futures book at the nearest level (VACUUM / BREAK-IMMINENT / WEAKENING / HOLD-STRONG …).
- **Straddle watch** — a FIXED strike's CE+PE (the live ATM re-centres and makes the usual straddle chart jump): the straddle against the path theta alone would have given it, its VWAP, every spike (gold) and every ATM roll (blue). A spike is the straddle gaining more than theta allows in 5 minutes with one leg carrying it — that leg (rising delta, moving faster than theta) is the **gamma leg**, shown with its delta change, gamma and 1-minute acceleration. Today's spikes are listed with what the leg and the futures did afterwards; each one is also written to `data/paper/straddle_DAY.jsonl` with +1/+5/+10 min outcomes. Advisor `gamma_leg` and the paper book `straddle_spike` trade the idea on paper (D-060 / D-061).
- **Dealer gamma map** — under the open-interest map: whether option-dealer hedging should dampen or amplify moves (balance), the gamma flip level, the call and put gamma walls and max pain, from the chain's open interest. It assumes dealers are long calls and short puts, which may be wrong on Nifty, so it is evidence only: advisor `gex_room` is logged on every trade and earns a vote only through the learning loop (D-062).
- **Data gaps** — if the feed stalls or reconnects, the status line says "entries paused" and no book enters until 20 s of fresh data; an episode or straddle spike that started inside the gap is never traded, and exits wait for fresh quotes (D-063).
- **Control books** (shown in italics in the ladder, never champion): *futures only* (no basket), *random entry* and *premium momentum* (no theta model). The learning report says whether the champion beats each — if it can't, the trigger has not shown an edge (D-065).
- **Learning in %** — every trade is scored as its return on premium, days compound; a challenger needs a Bonferroni-strict t-test on 2 evenings running; an advisor becomes a gate only after its own gated book beats the champion (D-064, D-066, D-067).
- **Market state** — under the verdict: directional / breakout / range / compression / exhaustion / uncertain, from efficiency, breadth, VWAP stretch and activity, using only what is known at that second. Advisor `regime`; every trade carries its regime (D-069).
- **Candidate ledger** — every move the champion could have traded, taken or not, followed for 15 minutes and labelled (+1R before −1R?), in `data/paper/candidates_DAY.jsonl`. The evening report shows hit rates with confidence intervals by decision, rejection reason, regime and advisor verdict — so you can see whether a filter throws away good trades (D-070, D-071).
- How the system was strengthened after the external reviews, and what was deliberately not done: `docs/05_STRENGTHENING.md`. Version history: `CHANGELOG.md`.
- **Paper position, trades, capital** — live P&L of the open paper trade, the futures stop, every closed trade with its exit reason and the capital after it.
- **Self-learning** — the ten parallel paper books and the scoreboard. Sound on entries and exits (🔈 button).

## How it improves itself (decisions D-050 / D-051)

"Shadow testing" here means: ten paper books trade the same ticks at the same time — nine pre-registered variants of the trigger and RAW (the champion with no extra gates). The champion's book is your paper account. After every close the learning step:

1. runs the sequential test on the champion (GO / KILL lines),
2. replaces the champion only when a challenger beats it over ≥ 10 days with t ≥ 2.5 and survives leave-one-day-out, or when the champion hits KILL,
3. promotes an advisor to a hard gate only when removing the trades it would have vetoed improves results by ≥ 1 pt/trade without killing the big winners — and demotes it if that stops being true.

Changes take effect the next morning, never mid-session, and it never invents new numbers. The report is in `data\learning\report.md`.

## Layout

```
run_apex.py            supervisor and commands
apex/config.py         every tunable, the NSE calendar (holidays, expiry shifts)
apex/universe.py       heavyweights and index weights (NSE factsheets, 30 Sep 2026)
apex/feed_breeze.py    live Breeze feed (raw packets, recorder, VIX + chain polling)
apex/feed_sim.py       synthetic market        apex/feed_replay.py   recorded-day replay
apex/feed_core.py      the one packet parser    apex/table.py         shared-memory table
apex/engine_main.py    engine loop              apex/engine/          flow, domino, levels, paper, learning
apex/greeks.py         Black-76, IV, Greeks     apex/gateway.py + static/   dashboard
data/                  ticks, paper books, trades CSVs, learning state, logs
secrets/               Breeze profiles (the default profile is tracked)
docs/                  the design: master design, decision log (D-001…D-053), open questions, team memos
tests/test_core.py     offline checks:  python tests\test_core.py
```

## House rules
- Preflight scans project files for credentials outside the dedicated profiles folder.
- Sim results say the plumbing works — nothing about edge. Only live paper sessions count.
