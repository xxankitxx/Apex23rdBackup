# 210 · What changed in 24 shadow books and why the live lead stayed the same

28 December 2026 · ApexOptions · Decision record and verification

> **Launch update** · [Doc 211](211_LIVE_SHADOW_COMPARISON_28DEC.md) supersedes the launch and dashboard statements below. A normal live paper session now starts the comparison in a separate process. The lead pair and the original accounts are unchanged.

**I implemented the 24 changes as separate paper variants. The live launcher still selects the original pair.** No replays ran during this work. No variant has traded a new session. Starting the normal application will neither start these variants nor add them to the dashboard.

The strongest reason to keep the changes isolated is what happened on later dates. All 24 variants improved relative to their own original orders in both periods. Only 15 had positive overall net, only two had positive later net, and **zero had both**. Against the existing pair on each book’s own comparable dates, 14 finished ahead overall, two finished ahead later, and **zero led in both comparisons**. One measure asks whether a book is worth improving. The other asks whether it deserves the live seat.

[Engine comparison](208_ENGINE_REPLAY_AND_DAILY_RESULTS.md) · [Book findings](209_SHADOW_BOOK_FINDINGS.md) · [Original selection protocol](207_SHADOW_BOOK_PROTOCOL_27DEC.md) · [Implementation](../research/audits/doc210/isolated.py) · [Reconciliation](../research/audits/doc210/check_evidence.py)

## 1. What the evidence supports

The previous investigation produced two types of evidence. The first table comes from the completed full-engine runs. The second uses the original orders with alternative entry decisions and a recalculated cash balance. The latter cannot measure the opportunities a freed slot would receive. The new implementation allows that behavior in an isolated engine. **There is no new profit figure for the implementation itself.**

### The live decision

The figures below are from the [existing daily engine file](../data/replay/batch/doc205/tables/results_daily.csv). Of 46 recorded dates, the known defective 19 October recording is excluded. Each session starts with ₹100,000 and uses all affordable 65-unit lots. P&L includes the modeled fees and execution assumptions of that study. The sums describe independent daily starts. The final four dates overlap the later 23, which overlap the full 45. Counts refer to the full 45 days.

| Engine account | Net ₹ · 45 days | Net ₹ · later 23 | Net ₹ · 21–24 Dec | Trades | Losses | Red days | ≥20% wins |
|---|---:|---:|---:|---:|---:|---:|---:|
| `conductor` | 219,076.16 | -28,796.86 | -34,443.60 | 167 | 85 | 19 | 10 |
| `trial_summit` | 1,234,698.28 | 266,619.22 | -64,986.30 | 244 | 95 | 16 | 24 |
| `trial_plan_pressure` | 1,270,481.19 | 294,472.55 | -64,986.30 | 244 | 95 | 16 | 25 |
| `regime` | 236,965.72 | -17,816.84 | -44,809.69 | 153 | 76 | 18 | 9 |
| `combined` | -9,731.14 | -101,300.86 | -21,593.55 | 133 | 95 | 22 | 5 |

- **Summit has a real historical advantage in these records.** It beat the pair by ₹1,015,622.12. Excluding its two best incremental dates still leaves ₹510,884.34. Its loss rate fell to 38.9% versus 50.9% for the pair. It also made ten more losing trades because it took 77 more trades. The result deserves weight even though the [Summit source](../apex/engine/summit.py) documents selection in hindsight over much of this history.
- **Plan + Pressure was the highest earner here.** Its ₹35,782.91 edge over Summit came from just six different daily outcomes. After removing the best two incremental dates it trails by ₹1,577.43. It had exactly the same number of losing trades and red days as Summit. [Doc 150](150_SUMMIT_THREE_CHANGES_FULL_ENGINE_20DEC.md) had already studied those policies through 18 December. On the four subsequent recorded dates both lost on all four days and trailed the pair in aggregate by ₹30,542.70. Four days cannot settle which is best. They do weaken the case for switching on historical totals alone.
- **The five earlier pair changes together failed.** The combined account earned ₹228,807.30 less than the pair, with 34 fewer trades, ten more losses and five fewer large wins. The promising regime change alone gained ₹17,889.56 and cut nine losses, but sacrificed a large winner. Its gain becomes a ₹5,488.17 deficit after removing the two strongest incremental days. This earlier regime experiment differs from the opposing-direction filter below.
- **The decision is conditional on evidence.** The existing pair also lost money over the later 23 days. I cannot establish that a proposed replacement will perform better prospectively. I left `conductor`, the two sources, account priority, existing shadows, capital, exits and time windows unchanged. [Launcher](../run_apex.py), [configuration](../apex/config.py), [startup checks](../apex/engine/summit_readiness.py) and [account factory](../apex/engine/conductor.py) select `apex_edge` first and `spot_orb45` second under the current paper configuration.

### Why these 24

[Doc 207](207_SHADOW_BOOK_PROTOCOL_27DEC.md) permitted one nomination per book. Across 171 originals and six individual tests, the first 22 dates through 20 November selected the highest qualifying net gain, with a lexical tie-break. The later 23 began 23 November. Both periods required enough priced dates, at least three changed dates, higher net after ordinary and stressed costs, fewer losses, no additional red days, and preservation of the large-winner count. The later gain also had to survive removing its best date and remain positive on the stricter recording subset. These dates had been examined in prior research.

I independently reconstructed the nominations from the [saved comparisons](../data/replay/batch/doc205/tables/results_shadow_comparison.csv) and checked them against the [choices](../data/replay/batch/doc205/tables/results_shadow_choices.csv). Each book uses exactly its `selected` rule. The separate ideas in the `change`, `risk` and `check` fields were not tested by that nomination. In particular, the attractive recovery result for `fade20` emerged after looking at all alternatives. Its earlier nomination failed. It is outside the 24.

## 2. Three changes at the entry trigger

The [fixed mapping and logic](../research/audits/doc210/rules.py) take no performance inputs. For calls let d = +1 and for puts d = −1. Let F₀, F₁ and F₂ be Nifty futures last prices 60 seconds before, 30 seconds before and at the trigger. B and A are the intended option’s bid and ask at those same instants.

**T · Fully retraced move · 14 books.** Decline when d × (F₁ − F₀) > 0 and d × (F₂ − F₀) ≤ 0. An initially favorable move has given back its entire advance. A call with 25,000 → 25,010 → 25,000 fails. At 25,001 it passes this test. This helps distinguish a failed push from a partial pullback. It can still miss a fast second attempt. Applying this same rule across Summit would have cost ₹83,998.40 and one large win in the earlier fixed-order study.

**R · Recovery after joint weakness · 6 books.** Only when d × (F₁ − F₀) < 0 and B₁ < B₀ do we require both d × (F₂ − F₁) > 0 and B₂ ≥ A₁. An initial adverse move in both markets needs a turn in futures and a bid strong enough to cover the prior offer. For a put, falling futures are favorable. Its premium still needs to recover upward. If the prior offer was ₹101 and the current bid is ₹100.95, a futures turn alone is insufficient. This can skip early reversals. No purchase at an unavailable earlier price is assumed.

**D · Direct trend conflict · 4 books.** Decline only when the trigger reports DIRECTIONAL or BREAKOUT and its direction is exactly −d. A contrary move classified as RANGE does not activate this rule. The account reads the source’s trigger photograph even if market direction changes before a fill. The risk is missing profitable reversals during trend transitions.

All three checks are one-way refusals. Passing a check never authorizes a trade on its own. An unknown input leaves the original rules in force and records `unknown`. No new time-of-day block, sizing rule, averaging, source replacement or forced sale was added.

## 3. Book-by-book evidence after costs

The following estimates are from the completed [daily order comparisons](../data/replay/batch/doc205/tables/results_shadow_daily.csv). Each row compares a book only with itself, using the same priced dates. Prices were reconstructed with available depth or best quotes, with charges and later affordable quantities recalculated. Dates with unpriceable orders for the book were omitted. A skipped trade could not create an additional order in that calculation.

**Reading the table.** Days show overall/later coverage. The next three monetary columns cover the entire priced sample. Later net is the filtered result on the later dates alone. Arrows show original → filtered counts over the entire sample. Wins skipped counts original profitable orders refused directly. The final column is the count of wins netting at least 20% of premium, unchanged in each row. All monetary values are rupees. The rows overlap heavily and must never be added together.

| Book | Rule | Days | Original net | Filtered net | Gain | Later net | Trades | Losses | Red days | Wins skipped | ≥20% |
|---|:---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `conductor_alt` | T | 44/22 | 208,340.40 | 302,069.72 | +93,729.32 | -272,179.18 | 418→392 | 205→189 | 25→22 | 10 | 30 |
| `conductor_f2` | T | 44/22 | 208,340.40 | 302,069.72 | +93,729.32 | -272,179.18 | 418→392 | 205→189 | 25→22 | 10 | 30 |
| `conductor_f6` | T | 44/22 | 192,959.67 | 299,847.11 | +106,887.44 | -280,594.66 | 475→439 | 232→210 | 25→21 | 14 | 30 |
| `conductor_f8` | T | 44/22 | 250,586.54 | 340,514.83 | +89,928.29 | -229,232.25 | 432→407 | 210→195 | 23→22 | 10 | 33 |
| `conductor_fd` | T | 43/21 | 116,157.24 | 231,591.47 | +115,434.23 | -269,865.17 | 458→426 | 229→209 | 25→23 | 12 | 32 |
| `conductor_g3` | T | 44/22 | 462,593.79 | 489,483.18 | +26,889.39 | -191,793.94 | 331→315 | 153→143 | 21→20 | 6 | 27 |
| `conductor_m` | T | 44/22 | 208,340.40 | 302,069.72 | +93,729.32 | -272,179.18 | 418→392 | 205→189 | 25→22 | 10 | 30 |
| `conductor_p4` | T | 44/22 | 383,905.82 | 485,518.76 | +101,612.94 | -115,643.58 | 301→277 | 145→129 | 22→21 | 8 | 21 |
| `conductor_rt` | T | 44/22 | 208,340.40 | 302,069.72 | +93,729.32 | -272,179.18 | 418→392 | 205→189 | 25→22 | 10 | 30 |
| `conductor_ts` | T | 44/22 | 208,340.40 | 302,069.72 | +93,729.32 | -272,179.18 | 418→392 | 205→189 | 25→22 | 10 | 30 |
| `conductor_wp60` | T | 44/22 | 238,999.33 | 329,974.72 | +90,975.39 | -271,655.18 | 389→364 | 189→173 | 25→22 | 9 | 29 |
| `conductor_xs` | T | 44/22 | 87,760.36 | 181,489.68 | +93,729.32 | -272,179.18 | 403→377 | 202→186 | 26→23 | 10 | 27 |
| `n01_absorb` | T | 45/23 | -120,974.39 | -84,897.75 | +36,076.64 | -40,521.56 | 78→65 | 55→43 | 26→24 | 1 | 1 |
| `spot_dc12_t12_first` | T | 44/22 | -209,616.17 | -139,076.89 | +70,539.28 | -296,929.43 | 1830→1784 | 1177→1141 | 32→29 | 10 | 43 |
| `conductor_four` | D | 44/22 | 291,425.50 | 400,668.30 | +109,242.80 | -137,566.83 | 338→285 | 160→129 | 26→24 | 22 | 23 |
| `conductor_rg` | D | 44/22 | 291,425.50 | 400,668.30 | +109,242.80 | -137,566.83 | 338→285 | 160→129 | 26→24 | 22 | 23 |
| `conductor_sl` | D | 44/22 | 173,938.95 | 311,714.96 | +137,776.01 | -236,347.29 | 315→262 | 154→121 | 26→25 | 20 | 23 |
| `n01_ctl_flow` | D | 44/22 | -484,706.43 | -442,916.61 | +41,789.82 | -210,106.61 | 777→750 | 439→424 | 37→35 | 12 | 3 |
| `conductor_fo` | R | 43/21 | -137,431.60 | -22,623.49 | +114,808.11 | 56,873.14 | 53→25 | 34→15 | 20→9 | 9 | 2 |
| `fade60` | R | 44/22 | -104,310.25 | -31,156.67 | +73,153.58 | 21,865.05 | 39→17 | 25→11 | 19→9 | 8 | 1 |
| `n06_ctl_breadth` | R | 43/21 | -1,723,951.91 | -1,656,443.65 | +67,508.26 | -858,056.02 | 3115→2974 | 1653→1582 | 41→39 | 70 | 12 |
| `p02_clock` | R | 44/22 | -630,067.42 | -596,368.63 | +33,698.79 | -360,463.83 | 1540→1218 | 813→658 | 30→30 | 168 | 1 |
| `p05_adaptive` | R | 44/22 | -654,178.28 | -563,651.43 | +90,526.85 | -329,041.57 | 1377→1047 | 763→590 | 32→32 | 157 | 0 |
| `spot_dc12_t12_1130` | R | 44/22 | -497,644.31 | -421,064.24 | +76,580.07 | -279,383.57 | 818→726 | 562→500 | 32→30 | 30 | 8 |

### What the lower loss counts hide

1. **Fewer losers can still mean lower accuracy.** Six loss rates increased. They belong to `fade60`, `n01_ctl_flow`, `n06_ctl_breadth`, `p02_clock`, `p05_adaptive` and `spot_dc12_t12_1130`. For example, `p02_clock` directly avoided 154 losses and refused 168 wins. The net count of losses fell by 155 after subsequent cash effects. The loss rate rose from 52.79% to 54.02% and red days stayed at 30. That book still lost ₹596,368.63.
2. **The strongest relative result remains risky.** The opposing-direction check improved `conductor_sl` by ₹137,776.01 while giving up 20 winners. Its later net was −₹236,347.29. On `conductor_p4`, ₹83,830.31 came directly from refusals and ₹17,782.63 from changed subsequent quantities. The later result improved by ₹46,029.17 yet remained −₹115,643.58.
3. **The two later winners share exposure.** `conductor_fo` uses the original `fade20` and `fade60`. Its positive later result and that of `fade60` cannot be treated as two independent discoveries. Both still lost overall. Across all 24 books there are only 18 distinct dated sequences of later daily changes.
4. **Execution quality matters.** Only four books had positive aggregate improvement on dates where neither side needed a best-quote fallback. They were `fade60`, `conductor_fo`, `conductor_rg` and `conductor_four`. For many accounts, this leaves just one or two complete-depth dates, sometimes with no trades. This narrower test cannot establish the realizable gain. The original protocol’s stricter recording subset is a different test.
5. **The two performance tables use different accounting paths.** The fixed-order pair net was ₹219,063.19 across all 45 dates, ₹12.97 below the native pair total. Each of the 24 is compared against the fixed-order pair on its own dates for the 14/2/0 comparison. I have kept that small difference visible. A better historical refusal count cannot guarantee preservation of any future runner.

## 4. What is implemented and what is isolated

- [Isolated engine](../research/audits/doc210/isolated.py) creates eight private signal books and 16 private accounts outside the application’s book registry. All eight originals contribute to the [Summit voter set](../apex/engine/summit.py). Editing them in place would change the comparison. The variants have independent cash, positions, pending orders and histories. Forecast signals remain shared inputs. Private fills cannot write forecast links into the baseline, add to its fire counters or update its weather trigger history.
- **Seven regular sources** use the existing [entry and contract selection](../apex/engine_main.py) and [paper fills and exits](../apex/engine/paper.py). A refusal clears the private setup and forecast contract. Repeated presentations of one rejected generated signal ID cannot slip through on the next poll. Fresh signal IDs remain eligible. Spot breakout and retest logic retain their original rearming behavior.
- **The eighth source, fade60,** uses a separate [council adapter](../apex/engine/council/__init__.py) and strategy state. Only a newly created next-print request that passed the adapter’s constraints is checked. Older pending fills, the fade strategy’s clock and SELL decisions remain native.
- **The 16 Conductors** keep their own original policy, pool order, guards and priority. Each filters new source triggers before ownership, pending handover or takeover. A second eligible proposal can therefore win the slot. Each reads the full original book map. For example, a private refusal by `fade60` cannot silently become a second rule on `conductor_fo`. A proposal can come in while a slot is occupied or fail other guards. Never count every recorded veto as an avoided purchase.
- [Observation history](../research/audits/doc210/observations.py) uses the raw futures row in the original entry snapshot. It avoids substitution of the Nifty index or the engine’s smoothed midpoint. Recovery checks use the exact option key including expiry, strike and right. Each required receipt must be at or before its sample and at most five seconds old. Prices must be finite and positive and bids must not exceed asks. The 60-second window is bounded at 650 snapshots. The native 100 ms cadence requires 601. A repeated clock replaces only that instant. A backwards clock, gap above five seconds, blackout, risk-only period or instrument registry reset discards the history.
- **Missing data and later actions.** If an exact sample is missing, the variant records `unknown` and defers to the original decision. A later fill never supplies an earlier sample. A data blackout still invokes the isolated council and account risk paths even when no corresponding baseline position is open. No pending decision is re-screened using fill-time prices.
- **Audit output.** `comparison()` returns a snapshot with observed step counts and times, per-proposal decisions and inputs, original and private ledgers, holdings and pending keys. Native signal-book cash is gross. Conductor ledgers include account fill prices, fees, net and execution-quality flags where present. The snapshot refuses empty runs and detected engine or variant faults. It does not certify a completed day or manufacture missing exit prices.

### Scope of activation

The implementation is an opt-in engine class for a private, single-session paper process. No production module imports it. No process was scheduled. The normal launch path incurs no extra branch, history buffer, strategy loop or panel update from this change. No production latency or tick-loss measurement was attempted.

For a code review, `preflight(mode)` validates offline mode, paper-only settings, next-print fills, a non-default port, headless configuration and private directories. The run directory must be under a folder named `doc210` outside the normal data tree, with research and account outputs underneath the run. Preflight supplies separate table and state names for a harness. `IsolatedEngine` verifies their pairing, rejects saved day state and checks every original book for existing activity. There is no automatic launch, resume or promotion. The private ledgers live in memory until a caller retrieves the snapshot.

## 5. Verification performed without replay

Two clean temporary setups initialized the paper day of 28 December with **zero engine steps**. The default registry created 166 originals including RAW, and the parallel-account configuration created 171. Each created the same 24 private books. I verified the two-source lead, forecast availability and original membership and guards for all 16 account variants. Startup used named placeholders for shared memory. The check blocked worker launches and the engine step method. No market feed was opened.

The same **28 tests passed in each configuration**. Direct method fixtures exercise calls and puts, approvals and refusals for every profile, repeated signal IDs, distinct option expiries, malformed values, stale or future receipts, clock discontinuities, a private pending order during a blackout, a second candidate taking the slot, delayed all-in fills, an account exit with charges and separation from original state. The council fixture supplies a BUY proposal to exercise the real adapter. It does not prove that the upstream strategy would have generated that proposal in a market session. A truth-table check matched 17,496 individual Boolean decisions on constructed inputs against the original [study functions](../research/audits/doc205/shadow_policies.py).

The commands below perform the checks only. They do not launch a replay. The last command requires the saved Doc 205 summary CSVs. It independently selects one earlier nominee per book, checks the later conditions, reconciles the 24 rows to daily results, and verifies the five engine rows in this document.

```powershell
py -3.13 -B -X utf8 -m research.audits.doc210.verify
py -3.13 -B -X utf8 -m research.audits.doc210.verify --parallel-accounts
py -3.13 -B -X utf8 -m research.audits.doc210.check_evidence
```

**What remains unproved.** There is no new day-by-day result for the 24 running under changed ownership, cooldowns, signal repetition, capital paths and competing orders. The historical table holds future orders fixed. The tests establish that the intended decisions and isolation work on controlled inputs. They cannot establish a new daily profit, lower live loss rate, faster engine or guaranteed preservation of profitable trades.
