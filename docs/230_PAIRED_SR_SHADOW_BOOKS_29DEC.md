# 230 · Raw and coverage-weighted S/R shadow books

**29 December 2026 · pre-market release · independent all-in paper accounts**

## What starts today

Use the normal live launcher before 09:15 IST. The existing evidence observer starts **both** books by default. The two cards are in **S/R extremes · Shadow**, immediately below the S/R rankings. Expand either card for the setup, balances, charges and latest ten closes. The ranking selector changes the table you see. It cannot change which book runs. Both keep working with the browser closed while the gateway and observer are running.

The books are outside Shadow 24 and the live conductor. Neither sends orders, affects the champion, changes capital allocation or votes on a live trade. They share the same publications and market observations. Each starts with its own ₹100,000 paper balance. Adding their P&Ls together would count the capital twice.

## The experiment

| Decision | Raw score | Coverage-weighted |
| --- | --- | --- |
| Ranking measure | Signed Nifty S/R score from −100 to +100 | 15 × signed score × coverage fraction ÷ 100, from −15 to +15 |
| Daily positive and negative lists | `support` and `resistance` | `supportPoints` and `resistancePoints` |
| Paper account | `srPaper` | `srPaperWeighted` |
| Local journal in `data/evidence` | `sr-paper-YYYY-MM-DD.jsonl` | `sr-paper-weighted-YYYY-MM-DD.jsonl` |

Both lists admit observations with at least 20% coverage, strictly after 09:15 and before 15:00. Each keeps five distinct values per side at two displayed decimals. The first observation wins a tie. The weighted ranking considers **all eligible readings**, including those outside the raw top five. A raw +95 at 20% coverage contributes +2.85 points. A raw +50 at 90% contributes +6.75. The former ranks higher by raw score, the latter by weighted contribution. Coverage is the amount of available evidence, not a win probability.

A fresh insertion can generate a signal while flat in the buying window. As in the original book, the resulting list on that side must have five entries and the fresh one must outrank the weakest. A qualifying positive arms the ATM call and a negative arms the ATM put. The strike and expiry are fixed at that observation. An existing arm or pending buy must remain in its **own** top five. An extreme alone is insufficient to buy.

The common rules come from `Recorder.observer_env` and `apex/static/sr-paper.js`. At release the following apply.

* Buys start at 09:25. New entries end at 14:45 on the contract's expiry day and at 15:00 otherwise. These are existing paper rules. The ranking window stays the same.
* Within 15 seconds the futures price must move in the indicated direction and a new option bid must clear the original ask. The book then waits up to five seconds for **later** quotes and depth. Missing, stale or insufficient full-size depth cannot justify a smaller fill. A pending exit can remain unresolved if a full bid never appears.
* The shared quote resolver uses visible depth and the largest whole-lot position funded by that account including the buy charge. The next trade uses that account's own booked balance. The two books are separate hypothetical alternatives and can each use the same displayed liquidity. This does not establish that both positions could execute together.
* The common exit logic uses full-size bid proceeds after charges. Triggers include a 10% net stop, a 20% net target, returning half the peak after the specified 10% gain, an opposing level with futures reversal, the 1,800-second holding limit and session flattening at 15:00 on expiry or 15:40 otherwise. A later usable bid is required to book the sale. A trigger price is never substituted for a fill.

## How to check a quiet or interrupted session

The observer records an initial account row even if no signal occurs. Look for the same session day, timestamp and distinct ranking tags in `data/evidence/current.json`. Both cards show their own as-of time, position state, booked result and separate open estimate. The shared header shows how many readings passed ranking eligibility and the last eligible time. This count includes repeated values that cannot displace an extreme. A book with no trades, a feed with no eligible readings, a missing journal and an unresolved position are different outcomes.

The observer updates both accounts on a shared frozen ranking snapshot before writing either account's events. It appends an opening checkpoint, changes of state and a terminal event. Closing receipts can refresh the dashboard without adding a second of market coverage. The normal snapshot size limit still applies. An oversized optional dashboard copy can be omitted while the journal continues. Each account has its own recovery identity. A torn tail fails closed for that account. Restarts cancel unfinished buy intentions, retain an open position with a coverage warning and make the comparison provisional. In a recovery the observer checks the bounded tail and account state. The report reads the complete journals.

## After the close

Keep the app running through the closing publication at 15:45 IST. A one-time 16:05 IST follow-up in this chat is scheduled on the operator's machine. It requires Codex and the machine to be available. The repository contains the local report command and Evolution integration. The local Codex schedule is separate from Git.

```powershell
.\.venv\Scripts\python.exe -B -X utf8 -m apex.conductor.evolution_sr 2026-12-29 --data data
```

Add `--json` for the two ledgers, individual closes and diagnostics. The command reads the journals without executing the strategy. The daily Evolution evidence section and W-sr summary also use the comparison. **Delta = weighted booked net minus raw booked net** in rupees. A positive difference can mean that both lost money and weighted lost less. The report shows signals, skips, purchases, sales, wins, losses, flat trades, gross proceeds less cost of purchase, modeled charges, booked net and maximum peak-to-trough decline in cumulative booked net from a starting P&L of zero. This drawdown excludes open losses. A signal includes a new list insertion subsequently rejected. It is not synonymous with an order or a trade.

The reader checks revisions, policy and build identity, contemporaneous quote and depth clocks, quantities, buys and sales, fees, cash and aggregate results. It withholds a pair delta for missing or inconsistent records, an incomplete close, mismatched accounts or unresolved positions. Matched closed results with coverage warnings are labelled provisional. Report the individual booked figures alongside any caveats. An observer publication gap and an exchange tick loss are different measurements. Review the engine performance windows, recorder backlog and dropped counters, packet errors, reconnects, guard pauses and observer health separately. A one-day lead does not establish durable profitability.

## Verification and review boundaries

* The trading engine, strategy files, feed, gateway, launcher, live policy, configuration and sizing remain unchanged. The additional account runs inside the existing detached Node observer. There is no additional market subscription, browser polling loop, trading thread or second score calculation. Shared CPU, memory, serialization and disk costs remain possible.
* `node research/audits/sr_pair_cost230.cjs` used 10,000 timed generated holding observations after warm-up on this laptop. Weighted processing alone took 26.0 / 35.6 / 144.4 / 1,517.4 µs at median / p95 / p99 / maximum. Both accounts together took 52.2 / 73.9 / 295.1 / 1,619.0 µs. These are elapsed measurements of account work on a simple quote. They exclude disk writes, calculation of the shared ranking, browser work and the trading engine. They cannot guarantee live latency or tick completeness.
* `node tests/sr_book_230.cjs` checks opposite selections for calls and puts, rank displacement, common fills, later funded sizing, expiry cutoffs, absent weighted inputs and account isolation. `node tests/observer187.cjs` covers the observer including same-second closes, both damage directions and continuity. `node tests/sr_paper_view_222.cjs` checks role, clock, warnings and replacement of stale values. The existing history, quote, adverse-flow and ranking-view scripts were run too.
* `py -3.13 -B -m pytest -q -p no:cacheprovider tests/test_sr_pair230.py tests/test_sr_compare230.py tests/test_evolution_evidence_223.py` checks observer-to-Python reconciliation and negative cases. A generated factor fixture produced two different 910-unit fills, one loss, one gain and two intentional observation breaks. The reader reconciled to the paise and flagged the difference as provisional. No generated P&L is presented as market performance.
* `py -3.13 -B research/audits/boundary229.py 7ddcf9e7` checked the operating tree against its pre-change commit including 72 whole-lot boundaries. Use `973b90b1` as the base in the ApexOptionsLatest repository. The broader offline suite passed 266 tests and 24 subtests. Test group counts overlap.
* The normal checkout and the separate release tree reported the same build ID `21e74c7c` and both passed `run_apex.py check` with the app virtual environment. The test runner uses Python 3.13 with pytest installed separately. The release tree passed 37 focused tests and 16 subtests. The final page and layout run passed 99 tests. An earlier run caught a test import incompatible with three existing fixtures and a source-string assertion about closing records. The latter now checks the saved row and sample count directly. The paired close is also tested with the paper books enabled.
* The pre-market work used generated unit inputs, browser fixtures and offline launcher checks. No historical replay, market connection or broker action was used. The actual session comparison remains due after close.
