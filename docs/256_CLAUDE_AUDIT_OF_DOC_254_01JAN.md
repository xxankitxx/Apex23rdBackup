# 256. Independent audit of Doc 254 (automated evolution and funded comparisons)

1 January 2027. Written by Claude, following Doc 255. Strictly read-only.

**What I did.** I read the code, tests, documents, screenshots and saved evidence, and did arithmetic on records already on disk.
**What I did not do.** I ran no test, replay, engine, gateway or dashboard. I changed no other file, and nothing was committed or pushed. This file is the only thing written.

---

## The answer in one page

1. **All seven improvements exist as code.** They are connected from the morning start to the evening review. The bookkeeping is careful and I found no accounting error in the generated example.
2. **As built, it will almost certainly never recommend anything.** Its conditions ask for cleaner data than this laptop and feed have delivered on any recorded day.
   - A day counts only if not one screen update was skipped or rejected. All six recorded days from 24 December to 1 January had such events. At least 15 clean days of 20 are needed.
   - The "avoid" and "prefer" decisions need a full-size price at all 36 five-second marks. On the 22 live trades held long enough, **0 of 22** had all 36. The best had 34.
   - A winning account must differ from the champion on at least 8 days when the champion's own trades had no estimated fill. In six recorded days there were **none**.
3. **It is not a predictive model.** It averages past results by setup name and market label. It records many useful readings and learns from almost none of them.
4. **It cannot change the live account.** That is correct under the owner's rules, but it also means it cannot improve the live result by itself.
5. **Nothing shows a profit improvement yet.** Doc 254 says so itself, and that is accurate. No evolution journal exists as of tonight.
6. **The idea is worth keeping.** The first repair is to let it learn from imperfect days, judging each trade on its own evidence instead of throwing away the day.

Most of the recorded days came before ChatGPT's repairs of 1 January. Monday 4 January is the first fair reading of whether those repairs changed the numbers in point 2.

### Basis of every number here

| Mark used | Meaning |
|---|---|
| **Code** | Read directly in the file and lines named |
| **Records** | Counted from `data/evidence/<day>.jsonl` or `data/paper/conductor_<day>.jsonl`, 24 Dec to 1 Jan |
| **Arithmetic** | Worked out from the formula in the code, with invented prices |
| **Opinion** | My judgement, labelled as such |

The 24 file fingerprints in `docs/evidence254/verification.json` all match the files on disk tonight. So the code I read is the code ChatGPT tested.

**Not fully read:** Doc 251's body (previewed only), `evolution_studies.py`, `studies253.js`, `evolution.css`, and the remainder of `tests/evolution254.cjs`. Claims that depend on them are marked. `exit253.js` was read from line 60 on.

---

# PART A. What was implemented

## 5. Change reconstruction

Nothing from Docs 251 to 255 is committed. The last commit is `19acc0ff` (Doc 250). The uncommitted work covers 48 modified files (about 2,093 added lines) plus new files.

| Document | What it added |
|---|---|
| 251 | Repairs to the recorder, event ordering and `forward234.js` |
| 252 | Live money display, one gateway field for held depth, Round 1 interrupted |
| 253 | `entry253.js`, `exit253.js`, `studies253.js`, `evolution_studies.py`, and the restarted round |
| **254** | `accounts254.js`, `learning254.js`, `evolution_learning.py`, `challenge254.py`, the `open254`/`step254`/`method254` parts of `session_evidence.cjs`, and the automation parts of `evolution.py`, `evolution.js` and `evolution.css` |

### The actual path

1. **Launcher.** `run_apex.py` starts the engine and gateway and stamps the trading rules (`evolution_round.capture_open`).
2. **Observer.** The separate Node process `session_evidence.cjs` receives published screens. `open254` loads yesterday's sealed plan.
3. **Each publication.** `step254` calls `learning254.step`, which calls `accounts254.step` for A, A0, B, C and D, and for book branches that are active.
4. **Journal.** Rows are appended to `data/evidence/evolution-<day>.jsonl`.
5. **After close.** `scorecard.py` (about 1021 to 1060) → `evolution.publish` → `evolution_studies.close_studies` → `evolution_learning.close` → `challenge254.evaluate`.
6. **Next day's plan.** It is stored in `data/conductor/evolution/days/<day>.json` under `automation254.plan`.
7. **Next session.** The observer reads that plan at the open.

The chain is real. I found no orphan module: the new Python and JavaScript files are all reached from `evolution.py` or `session_evidence.cjs`.

### Code that exists but cannot fire on the data recorded so far

| Branch | Why |
|---|---|
| `avoid` and `prefer` in `_fit` (lines 232 to 237) | They need every sample complete. Recorded live trades: 0 of 22 |
| A0 entry decline (`accounts254.js` 283 to 285) | It needs an `avoid` from a previous plan |
| The `trend` setup | It needs regime "up" or "down", which was seen in 0.02 % of one day's seconds |
| `quiet` regime | It needs under 5 points of total movement in 60 seconds. Never seen |
| Account nomination and confirmation | They need 15 clean days of 20. Recorded: 0 of 6 |
| Book rotation (`_book_choices`) | It needs 8 valid days, 90 % of them complete |

These are not dead code in the programming sense. They are **unreachable in practice** until data quality or the rules change.

---

# PART B. The seven improvements

## 6. Entry economics

**What it does.** At an entry it creates a pretend full-cash purchase, then records the after-cost value every 5 seconds for 180 seconds. After close, results are averaged by setup and regime.

**Is it a prediction?** Only in a weak sense. The next block uses the average of past cases with the same label. Two entries with the same label get the same forecast, whatever their spread, volatility, delta or distance to expiry. **It is historical grouping, not an intelligent economic model.**

### The fixed numbers

| Number | Where | Justified? |
|---|---|---|
| 5 s funding deadline | `learning254.js` 117 | Reasonable for execution, but only 69 of 128 recorded signals (54 %) were funded in time |
| 180 s horizon | 130 to 152 | **Not justified.** Recorded live trades lasted 60 to 2,994 seconds; the winners lasted from 199 to 2,994 |
| 36 samples, 3 s window | 130 to 152 | Arbitrary. The chance of all 36 is poor even with a 99 % feed (0.99³⁶ = 70 %) |
| ±2 % "stayed inside" | `_forecasts` | Descriptive only. Harmless |
| 90 % priced | `_fit` 218 | Too strict against a recorded 78.2 % availability |
| 2.58 | 227 | This is a large-sample value. With 5 days the right 99 % figure is 4.60; with 15 days it is 2.98. The band is too narrow |
| 0.25 percentage points | 227, 236 | A floor chosen by judgement. Needs to be tied to cost |
| 15 days and 30 samples | 232 | Sensible as a minimum |

### Bias

- **Selection.** Idle setups are sampled only when the pair is flat, at the money, with a spread of 2 % or less, positive flow, and a premium already above its earlier ask. Results describe that narrow case.
- **Missing at random is not true.** Full-size prices vanish most when markets move fast. Dropping those cases removes the most important ones.
- **Cooldown.** The 180-second cooldown starts before the program knows if the setup is usable (`learning254.js` 224 to 225). A conflicting or declined idea can silence the next good one.
- **Silent drops.** External ideas that fail the quote, flow or spread test are dropped with no record (line 205 area). The dashboard cannot count them.
- **Good practice found.** Days get equal weight, so one busy day does not count as many. Unpriced cases remain in the denominator.

### Which inputs are used

| Input | Recorded | Used to learn |
|---|---|---|
| Setup name, regime | Yes | **Yes, these two only** |
| Bid, ask, spread, traded quantity | Yes | Only as a gate |
| Order flow, aggression | Yes | Only as a gate |
| Structure score, stocks, AVWAP | Yes | To name a setup |
| Sister index | Yes | To name one setup |
| Futures price | Yes | To name a setup and regime |
| Delta, gamma, theta, implied volatility, skew | Not used by the learner | **No** |
| Days to expiry, moneyness | Not as a learner input | **No** |
| Support and resistance distance | Not as a distance | **No** |
| Open interest | Covering setup only | **No** |
| Seller distress | Covering setup only | **No** |

**Verdict.** Partially achieved as measurement. Not achieved as prediction.

**Superior alternative.** Keep the recorder. Estimate the net return at exit, and at 1, 3, 5, 10 and 30 minutes, with a small regularised regression on about eight inputs: spread as a percentage, time to expiry, delta, recent implied-volatility change, flow, futures move in normal units, stock agreement and distance to the next level. Judge it only on later days, against the plain group average. If it does not beat the average, keep the average.

A caution that matters: an earlier study found that 28 entry readings did not reliably identify losing trades (Doc 244 and the related work). A better model may still find nothing. That is a legitimate result.

## 7. Adaptive protection

### The rule in plain words

It is armed when the best after-cost value so far exceeds the round-trip friction, the futures have moved in favour, and the futures are now below their best. Then:

`share kept = 0.35 + 0.35 × futures retrace + 0.15 × pressure`

`floor = best value × share kept − 0.25 × recent noise`

It asks for a sale when the current value is at or below the floor (`accounts254.js` 70 to 93).

### Eight worked examples

**Arithmetic.** One purchase of 975 units at 100.25. Buy charge ₹67.63, total paid ₹97,811.38, friction ₹522.69. Charges follow the code's formula. Pressure is zero unless stated. Break-even bid is 100.54. Each row is one publication, and real publications are far more frequent, so noise would differ.

| # | Situation | Path (bid / futures move) | Result |
|---|---|---|---|
| 1 | Runner pulls back, then runs | 100/0, 108/10, 116/20, 112/15, 110/12, 120/26, 130/40 | At the low: value ₹9,209, floor ₹6,618. **Held.** Runner kept at ₹28,672. Good |
| 2 | Up 15.9 %, then falls to −9.5 % | 116.5/20, 110/12, **104/4**, 97/−6, 91/−14 | Trigger at 104: value ₹3,370 against a best of ₹15,534. **Saves the trade but gives back 78 %** |
| 3 | Futures stay exactly at their best while volatility falls | 115/20, 112/20, 109/20, 105/20, 101/20, 97/20 | **Never armed.** From +14.4 % to −3.5 % with no exit |
| 3b | The same, but futures are 1 point below the best | 115/20, 112/19, 109/19, **105/19** | Trigger at 105: value ₹4,343. One point of futures decides everything |
| 4 | Heavyweights turn against the trade | 116/20, 114/19, 112/17, 110/15, **107/12** | With pressure 0.6 the floor is ₹8,132; with none ₹6,777. **Both sell at the same publication.** The stock signal changed nothing here |
| 5 | Futures reverse while volatility expands | 116/20, 117/12, 118/6, 117/0, **112/−6** | Held through the full futures reversal, then sold at ₹11,155. Good |
| 6 | Last price rises while the bid thins | Last price up. Full-size sale now 500 at 114 and 475 at 112 | Value is ₹12,153, not the ₹13,102 that a single price of 114 would show. Honest valuation. But if futures have not retraced, no exit. If full depth is missing, there is no check at all |
| 7 | Data stops after a profit, then the market falls | 116/20, **gap**, 114/17, 110/12, 104/5, 97/−3, 91/−12 | The best value and best futures move are forgotten. Futures only fall afterwards, so the new best stays 0. **Never armed again.** Ends −9.5 % |
| 8 | Price jumps through the floor | 116/20, then 96/2, then 95/0 | Trigger when value is already −₹4,415. Sale comes at the next bid, −₹5,388. **The floor is not a guarantee** |

### The fifteen questions

| Question | Answer |
|---|---|
| Is it really adaptive? | It adapts to price and pressure by a fixed formula. Nothing is learned |
| Does it use after-cost value? | Yes, from full-size bids |
| Does it use futures? | Yes, as a required condition |
| Does it use stocks, structure, flow? | Yes, but only through one shared allowance of at most 0.15 |
| Are correlated votes double counted? | No. The maximum is taken. Good |
| Does it know volatility and time decay? | No |
| Does it know time to expiry? | No |
| Does it protect runners? | Better than a fixed tight trail, as in example 1. Not proven |
| Can it turn a winner into a loser? | Yes: examples 3, 7 and 8 |
| Does it survive a data gap? | **No.** It loses its memory |
| Is the noise allowance stable? | **No.** It updates per publication, so its memory in seconds changes with screen speed |
| Is friction right? | It is conservative. Fees are already in the net value and are counted again in the arming test |
| Is the sale price realistic? | Yes: a strictly later quote with full depth |
| Are the constants fitted? | No evidence for .35, .35, .15 and .25 in the files I read |
| Would it have helped live trades? | **Unknown.** No closed result exists |

### How often could it even work?

**Records.** Unbroken runs of fresh futures prints had a median length of only 1.5 to 4.3 seconds on the last four sessions. Doc 252 found that only 1 of 22 purchases had uninterrupted fresh futures. So the memory loss in example 7 is the **normal case**, not a rare one.

**Correction.**
1. Keep the best after-cost value for the whole trade. It is the account's own history and a futures gap does not make it false.
2. During a gap, pause the futures part only. After it, compare with the last verified futures price.
3. Add a second, futures-free rule for volatility and time-decay losses: value has fallen from its best, futures are flat, and no new high for a set time.
4. Measure noise by time, not by publication.
5. Keep a "no guarantee" label beside the floor.

**Alternatives worth comparing:** optimal stopping (sell when the expected value of waiting falls below the value now), competing risks (chance of a new high before the stop), volatility-scaled trailing, and change-point detection. Do not add all of them to a live block. Test one at a time against the same paths.

## 8. The ten opportunity families

All ten need the champion flat. All seven "local" ones share one gate (`learning254.js` 42 to 45): the bid must already be above the ask of 10 to 14.5 seconds earlier, traded quantity must be higher, and flow and aggression must be positive.

**No family has shown a profit.** "Frequency" below is what the records allow, since no evolution journal exists.

| Family | File and line | Condition after the shared gate | Likely frequency | Main weakness | Correction |
|---|---|---|---|---|---|
| AVWAP reclaim | `learning254.js` 46 to 47 | AVWAP state turns confirmed, futures move in favour | Low | Buys after the premium rose by a full spread | Record the state change first, then the price |
| Reversal at support or resistance | 48 | Structure score goes from 0 or less to 20 or more | Low | No check that a level was touched | Require a dated touch of a named level |
| Heavyweights | 49 | Stock score ≥ 25 and up by 15 | Low to medium | No lead time proven | Measure stocks leading futures, not moving with them |
| Divergence | 50 | Futures up 3 points while the sister index goes the other way | Medium | **No stated reason why Nifty should win the disagreement.** It could equally be a false move | Record both directions and let data decide |
| Ask vacuum | 51 | Ask quantity halves, ask rises, trades ≥ the earlier ask quantity | Low | One book level; orders may simply move | Use several levels and refill time |
| Premium resistance | 52 | Bid ≥ 1.02 × earlier ask, futures not against | Medium | This is mostly "the option already rose" | Compare with the rise expected from delta and volatility |
| Trend | 53 | Futures move ≥ 5 points in an "up" or "down" regime | **About zero** | The regime label almost never appears | Fix the regime first |
| Failed low | `entry253.js` | Break of 5 points and recovery within 30 s, strict AVWAP state | **About zero** | Any stale futures print cancels it. Needs 14 fresh stocks and 60 % support | Pause on a stale print instead of cancelling |
| Failed high | `entry253.js` | Mirror image | **About zero** | Same | Same |
| Seller covering | `discovery234.js` 95 to 156 | Price stress, then ATM open interest falls between polls, then bid and flow advance | Very low | The poll arrives up to 135 s late. The entry must come within 15 s of it | Treat as context, not a trigger |

**Inputs and freshness.** All need futures and option prices no older than about 3 seconds. The 10-second baseline itself was available in only **3 to 23 %** of recorded seconds (4 %, 23 %, 20 %, 3 % on the last four sessions). That alone blocks most setups.

**Independence.** They are not ten independent ideas. Seven share one momentum gate, and failed low and failed high are one idea in two directions. I would count about four.

**False positives.** Likely: buying after the move, and spread changes that look like demand. **False negatives.** Likely: every move that begins during a stale print, and all quiet beginnings.

**Execution.** Fills are honest: a strictly later quote with full depth.

### Hidden restrictions

These matter because the owner asked for more opportunities and no unnecessary walls.

1. At the money only for the seven local families. The requested ATM + 2 in the money + 1 out of the money is **not** implemented here.
2. Both sides showing a setup means no trade.
3. 2 % spread limit.
4. 180-second cooldown before eligibility.
5. Never while the pair holds.
6. At most 24 open probes, and reaching the limit makes the whole day unclean.
7. Spot range must be no more than 5 seconds old.

### Seller distress

Three things must be kept apart: falling open interest (positions closed), rising premium (price), and sellers closing in panic (motive). Only the first two can be observed. The code says "Closers unknown", which is correct and fair. Exchange open interest cannot prove who closed.

## 9. Individual books

### What is improved automatically

- **Ten sources** get a funded base and one variation: the two live books and eight observer books.
- The menu has **two items**: protect an open profit, or require positive flow and stocks.
- After a block, a failed or ineffective test switches to the other item. A success only prints "Repeat independently". **Nothing adopts it, and nothing tests a third idea.**
- The **24 shadow books receive no Doc 254 trial.** Their rows come from the older after-close comparison, with one fixed entry rule each.

The three older rules, from `research/audits/doc205/shadow_policies.py` and `doc210/rules.py`:

- **Failed thrust:** skip if futures moved in favour and gave it all back by the trigger.
- **Trend conflict:** skip against a directional or breakout regime.
- **Unconfirmed recovery:** after weakness, wait until futures turn and the bid recovers the earlier ask.

All three **only remove trades**. None adds one or changes an exit.

### All 24 shadow books

"Result" is the variation minus its own original on 29 Dec, then on 1 Jan (**records**, one day each, so no conclusion). "Auto" means improved automatically by Doc 254: **No for all 24.** All are reviewed.

| # | Book | Native strategy | Existing variation | Result, ₹ | Remaining weakness | Proposed improvement |
|---|---|---|---|---|---|---|
| 1 | conductor_alt | Four books led by the other Leader version | Failed thrust | −18,152 / 0 | Same trades as many others | Merge with the group below |
| 2 | conductor_f2 | Adds opening fade after 30 idle minutes | Failed thrust | −18,152 / 0 | The fade rarely acts | Judge only the added fade trades |
| 3 | conductor_f6 | Adds push fades from 13:30 | Failed thrust | −17,897 / 0 | A trend rule on a fade book | Test the fade's exit when the push resumes |
| 4 | conductor_f8 | Adds failed breaks of the day | Failed thrust | −18,152 / 0 | Same | Test a confirmed re-entry inside the range |
| 5 | conductor_fd | Pool books plus three bets against the move | Failed thrust | −18,152 / 0 | One rule for opposite styles | Separate rule for fades and trends |
| 6 | conductor_fo | Only the 20 and 60-minute fades | Unconfirmed recovery | 0 / 0 | No effect on both days | Exit when the stretched move extends |
| 7 | conductor_four | The four books as until 15 Dec | Trend conflict | 0 / 0 | No effect | Drop the rule; test protection |
| 8 | conductor_g3 | No put after VIX has fallen | Failed thrust | 0 / 0 | The VIX guard itself is untested here | Count what the VIX guard refused |
| 9 | conductor_m | Main books only, no fillers | Failed thrust | −18,152 / 0 | Duplicate of the group | Use as the group's single representative |
| 10 | conductor_p4 | Live pair, then Leader and Breakout | Failed thrust | −8,703 / 0 | Extra books add losses | Test the added books' exits only |
| 11 | conductor_rg | Four books, formerly split by day type | Trend conflict | 0 / 0 | Same as conductor_four | Merge |
| 12 | conductor_rt | Leader choppy gets first place | Failed thrust | −18,152 / 0 | Duplicate | Merge |
| 13 | conductor_sl | Rests a side after its losses | Trend conflict | 0 / 0 | No effect | Count missed winners during rests |
| 14 | conductor_ts | Led by the +60 % target Leader | Failed thrust | −18,152 / 0 | Differs on expiry days only | Judge on expiry days only |
| 15 | conductor_wp60 | 15-minute pause after losing both ways | Failed thrust | −10,120 / 0 | Pause length untested here | Count trades refused by the pause |
| 16 | conductor_xs | May switch to fades on expiry days | Failed thrust | −18,152 / 0 | Differs on expiry days only | Judge on expiry days only |
| 17 | fade60 | Fades an unusually large 60-minute move | Unconfirmed recovery | 0 / −5,130 | The rule removes early fade entries | Scale the stretch by the day's range |
| 18 | n01_absorb | Buys the turn when heavy orders fail to move price | Failed thrust | 0 / 0 | A thrust rule does not fit absorption | Measure absorbed volume per point |
| 19 | n01_ctl_flow | Yardstick: order imbalance alone | Trend conflict | 0 / 0 | It is a control, not a strategy | **Leave unchanged** |
| 20 | n06_ctl_breadth | Yardstick: most big stocks move one way | Unconfirmed recovery | −2,233 / −1,028 | Also a control | **Leave unchanged** |
| 21 | p02_clock | Stronger five-minute computer forecasts | Unconfirmed recovery | −34,657 / −7,995 | The rule hurt on both days | Drop the rule; check forecast calibration |
| 22 | p05_adaptive | Forecast corrected during the day | Unconfirmed recovery | −11,230 / +18,715 | Opposite results | Slow the correction; compare calibration |
| 23 | spot_dc12_t12_1130 | 12-minute retest, expiry buys end 11:30 | Unconfirmed recovery | −938 / +5,305 | The 11:30 end is a time wall | Compare against the same book without it |
| 24 | spot_dc12_t12_first | 12-minute break, bought at first touch | Failed thrust | +10,534 / −293 | Buys false breaks | Require the first pullback to hold |

**Two facts from these records.** On 29 December the variation was worse in 15, better in 1 and unchanged in 8. On 1 January it was worse in 4, better in 2 and unchanged in 18. And many accounts are the same trades: after removing exact duplicates there were 15 distinct results on 29 December and 13 on 1 January. **There are not 24 independent experiments.**

**Critique of the two-item menu.** One item is an exit and one is a veto. Neither fits a fade, an absorption entry or a forecast. Generic exits also replace the source's own exit, so a good entry can fail for the wrong reason. Each strategy family needs its own short, written menu.

**Verdict.** "Every individual book improves" is **not** achieved. "Ten sources can be measured with one of two general changes" is accurate.

## 10. Market regimes and shared learning

**The labels** (`learning254.js` 34 to 40): quiet if total movement is under 5 points in 60 seconds; range if the net change is under half the total movement; otherwise up or down.

**Problem.** Total movement adds every small tick. A random path of 60 steps has a typical net-to-total ratio of about 0.13, so 0.5 is a very high bar. My calculation: a driftless path is called up or down 0.16 % of the time, and a path with a steady drift of 0.3 per unit of noise, a strong trend, only 16 %. The label also depends on how many publications arrive.

**Records.** On the last four sessions the label was "unknown" for 100 %, 98.7 %, 92.05 % and 100 % of seconds. Most of the rest was "range". "Up" and "quiet" were never seen. Unknown is skipped when learning, so **regime learning has almost nothing to learn from.**

**The `n/(n+8)` estimator.** Weight on the group's own average: 38 % with 5 days, 65 % with 15, 83 % with 40. That is a normal shrinkage form, and both the raw and the shrunken averages must clear the bar, which is careful. Three faults:

1. The number 8 is not estimated from data.
2. If the other regimes do not have enough data either, there is **no shrinkage at all** (weight 1). Thin evidence gets the least caution.
3. The parent is "the other regimes", not a true overall average. Calls and puts, expiry day and other days, are mixed.

**Correction.** Three labels only: trending, rotating, unsettled. Scale by recent volatility. Sample once a second. Estimate the shrinkage from day-to-day variation. Keep expiry day as a separate input.

## 11. Funded accounts

| Account | Purpose |
|---|---|
| A | The official champion |
| A0 | A mirror of A, filled under the observer's stricter rules |
| B | A0 plus protection |
| C | A0 plus learned entries and extra setups |
| D | Both |

**What is right.** Each starts at ₹1,00,000, one position at a time, all in. The code checks that one more lot would not fit (`accounts254.js` 34 to 35). Fees are charged both ways. Python rebuilds the ledger separately from JavaScript. **All-in is preserved.**

**Is A0 a fair control?** In principle yes, and it is the best idea in the document: comparing B with A0 removes the difference between two fill methods.

**In practice A0 is fragile.** It must miss no source purchase. One missed mirror excludes the **whole session** for every account (`challenge254.py` 403). Any publication gap while holding also ends the account's day (`accounts254.js` 193).

**Records.** Full-size bids were present at 679 of 868 five-second marks (78.2 %). Skipped or rejected publications fell inside 11 of 26 live trades, on 5 of 6 days. At those rates about one day in three would have every exit filled on time (0.78 to the power of 4.3 trades is about 35 %), before other conditions. This treats marks as independent, so it is a rough guide.

**Displacement.** When C or D already holds an extra trade, a new pair purchase is marked "Already occupied" (190 to 192). Pair priority only cancels an extra that is still waiting. So extras can cost the champion's trades. This is recorded honestly, but it should be a headline figure.

**Attribution.** The split into extra, omitted, protected and other adds up exactly in the example. In D, protection and extras interact, so the parts are descriptive, not separate causes.

**Exits differ.** Extra trades stop and target on after-cost percentage of money paid. The live books use their own exit rule. That difference should be stated wherever extras are compared with the pair.

## 12. Qualification and continuous evolution

### Minimum conditions for a recommendation

All of these, in discovery, and then again in confirmation:

- 20 scheduled days closed, at least 15 clean
- at least 8 differing days, more better than worse
- positive net money, and a lead of at least ₹10 per differing day
- still ahead without the best day, and after extra cost on turnover
- adjusted paired probability of 5 % or less. Three candidates are compared, so each needs 1.67 %
- at least 8 differing days on which A had no estimated fill
- **no** runner cut, and **no** non-loser turned into a loser
- no more losing trades, losing days, drawdown or worst day than A **and** A0

### Is it achievable?

| Condition | Evidence | Chance |
|---|---|---|
| 15 clean of 20 | 0 of 6 recorded days would qualify | If 70 % of days were clean: 42 % for one block, 17 % for two |
| 8 full-depth days | 0 of 6 days free of estimated fills | At 20 % of days: 3 %. At 40 %: 58 % |
| Paired probability | 8 equal days with 1 worse: 10.5 %, **fails**. 10 days with 1 worse: 3.2 %, passes | With 15 days and an edge half its daily variation: about 39 % for this one test |
| No cut runner | 4 runners in 26 live trades, so about 13 in 20 sessions | One rupee less on any of them fails the block |

Multiplied together, and before any question about profit, **a genuinely better account would still be rejected almost every time.** The rules protect well against a false success. They protect so well that a true success is not visible.

**The runner rule.** A runner that earns ₹1 less counts as cut. Any protection rule must sometimes sell a runner early. So B is close to impossible by design. **Correction:** compare total runner money, and allow a small, pre-written loss of it in exchange for fewer losses.

**C has a special problem.** In the first block it has no learned vetoes, only extra trades. It must still have no more losing trades than A. Since extra trades bring extra losses, it can hardly pass. **Correction:** judge the loss *rate* and total loss in rupees, as well as the count. The owner's first priority is fewer losses, so the count stays visible.

### The fifteen situations

| # | Situation | What happens now | Right? |
|---|---|---|---|
| 1 | Candidate fails first | New block, plan may change | Yes |
| 2 | Passes, then fails confirmation | No substitute is allowed. Starts again | Yes, and well designed |
| 3 | All fail repeatedly | Continues for ever with the same B, C, D structure and two-item menu | **No.** No new idea enters |
| 4 | Too few differing days | Fails. Books may rotate | Partly |
| 5 | Too few observations | "Observe" for ever | Safe, but stuck |
| 6 | A source never trades | No valid days, so it never rotates | **No** |
| 7 | Gets worse after deployment | "Review rollback" shown. Owner decides | Yes |
| 8 | New regime | Group average, or nothing | Weak |
| 9 | Software update | New identity; older learning is ignored | Safe, but too broad |
| 10 | No after-close report | Listed as missed, filled in later; the late day is not clean | Partly |
| 11 | Laptop shuts down | The day is not clean | Honest but costly |
| 12 | Observer restarts | The unfinished journal is withheld and the day lost | Same |
| 13 | Journal corrupted | Day refused | Right for the day. See 14 |
| 14 | Block ends on a holiday | Scheduled trading dates are used, so a planned holiday is fine. But if the **20th** day's journal is missing, `close` returns before `evaluate` and the block is never released | **No.** A single point of failure |
| 15 | Rejected idea becomes relevant | It can rotate back within two items; otherwise nobody recalls it | Weak |

**Version resets.** The identity covers the observer's JavaScript, the settings and the review code. Those files changed on 6 dates in the last 11 days. At that pace no 20-day block can finish. Changing only an idea's wording also resets learning.

---

# PART C. Correctness and performance

## 13. Timestamps and looking ahead

**Good.** Purchases and sales need a quote and depth strictly later than the signal. Forecasts come from a plan sealed on an earlier day. Results stay sealed during a block. The morning plan must equal the last sealed plan. **I found no confirmed use of future information.**

**Concerns.**
- Publication time is when the screen was made, not when the exchange traded. It is suitable for a paper decision by this system, not for timing research finer than a second.
- The open-interest receipt is a file time. Doc 254 treats it as such.
- A futures stamp slightly ahead of the local clock is refused. That was one of the main reasons for lost freshness, together with prints over 3 seconds old. The laptop clock has been slow before.
- Seconds passing all futures checks: 56 %, 78 %, 63 % and 47 % on the last four sessions.

## 14. The generated example

Rebuilt from `generated-ledgers.json`:

| Account | Net, ₹ | Charges, ₹ | Trades | Lost | Difference from A0, ₹ |
|---|---|---|---|---|---|
| A | −12,199.75 | 256.00 | 1 | 1 | +118.80 |
| A0 | −12,318.55 | 256.05 | 1 | 1 | 0 |
| B | +6,002.44 | 291.31 | 1 | 0 | +18,320.99 |
| C | +13,369.26 | 551.99 | 2 | 1 | +25,687.81 |
| D | +37,629.11 | 644.64 | 2 | 0 | +49,947.66 |

- A0 minus A is −118.80: 118.75 from the later purchase price and 0.05 in charges. Correct.
- B minus A0 is 18,320.99, all from one protected sale. Correct.
- D minus A0 is 18,320.99 + 31,626.67 = 49,947.66. Correct.
- D's extra (31,626.67) is larger than C's (25,687.81) because D has more cash after protecting the first trade. That is compounding, not a better extra.

**The arithmetic is right. The prices are invented.** The example proves the plumbing and says nothing about profit.

## 15. Tests

The record shows 345 Python tests passed in 177.77 seconds, plus browser and Node checks. I read the tests. I did not rerun them.

| Question | Answer |
|---|---|
| Do they test the real modules? | Yes, including the recorder-to-Python-to-browser path |
| Are fills and fees tested? | Yes, thoroughly |
| Tampering and restarts? | Yes, extensively |
| Is the next-day handover tested? | Yes, but with hand-made learned groups |
| Is the learner tested on realistic data? | **No.** Constant returns, regime "up", perfect freshness |
| Are discovery and confirmation tested? | Yes, by repeating the same invented day 40 times |
| Is the false-pass rate measured? | **No** |
| Is the true-pass rate measured? | **No** |
| Is feasibility on recorded clocks tested? | **No. This is the biggest gap** |
| Is a real loaded machine tested? | No |

The test name `test_excluded_sessions_do_not_train` shows the strict exclusion is deliberate, not an accident.

**Missing tests, in order of value:**
1. Feed the recorded publication times (times only, no prices) and report how many days would be clean.
2. Random, edge-free accounts: how often does one pass?
3. Accounts with a known small edge: how often does one pass?
4. Missing journal on the 20th day.
5. Protection through a futures gap.
6. Protection with futures flat and volatility falling.
7. A conflict that starts the cooldown, followed by a valid setup.
8. Regime label at 1, 2 and 5 publications a second on the same path.

"345 passed" is accurate. Of those, 53 and 31 relate to the new modules and 261 are older tests.

## 16. Latency and resources

| Claim | Verdict |
|---|---|
| The engine is not touched | **Demonstrable** by reading. It runs in the separate observer process |
| No new subscriptions | **Demonstrable** |
| Trading decisions are not delayed | **Likely**, because the observer is downstream. Not measured on a live loaded day |
| The observer step is fast | **Partly demonstrable.** Most steps are under 2 ms in the saved benchmark; worst 7.6 ms |
| It never causes skipped publications | **Unsupported.** No live test |

**Limits of the evidence.** The stress run used one invented option and only the account step. The timing run used one source and two branches at 1 publication a second; the real day has about 1.8 a second (41,700 to 41,900 a day). One timing row reached 60.4 ms with the feature *off*, so machine noise is larger than the effect measured.

**Cost.** Each step is roughly proportional to accounts and open probes, at most 5 + 20 accounts and 24 probes. That is bounded.

**Backpressure.** If the observer falls behind, publications are skipped. Under these rules that spoils the evidence for the day. So heavier observation can **destroy its own data**. This laptop has had slow periods, which makes that a real risk.

**Failure.** An exception in the lab turns the lab off for the day (`step254`). The engine is protected, but the day is lost. There should be a visible alarm.

## 17. Dashboard

I checked the front-end code and both saved screenshots.

**Good.** Clean, readable, sealed results are hidden, old reports are labelled, unknown values are not shown as zero. Six views, tested at 12 widths.

**The five-second test.**

| Question an owner asks | Answered in 5 seconds? |
|---|---|
| Is it working today? | Partly |
| Did today count? If not, why? | Buried in "issues to review" |
| Can this block still pass? | **No** |
| Is anything better than my live account? | Sealed until the end, correctly. But that is not said at the top |
| What must I do? | Partly, in "Next" |

**Problems.**
- "What the model has learned" stands over a table of averages. In the picture it shows two invented cases at +₹26,348.69 and 100 %. A reader could take that as a result. The caption should say "invented example", and below 12 cases no percentage should show.
- "Priced cases 34/42" and "Trial sessions 4/20" need explaining.
- "Changes by book" mixes ten real trials with 24 older comparisons under one count of 34.

**Better layout.** One sentence at the top: *"Day 4 of 20. 1 day counted, 3 lost. This block can no longer pass: 15 are needed."* Then three boxes: **Did today count**, **Why not**, **What happens next**. Everything else stays folded.

---

# PART D. Learning and profitability

## 18. Is this machine learning?

**No, not in the usual sense.** It is rule-based setups, grouped averages with shrinkage, and a fixed tournament. Those are legitimate statistics, and Doc 254 does not hide it. But:

| Ability | Present? |
|---|---|
| Learns weights from several inputs | No |
| Learns exit settings | No |
| Creates new rules | No |
| Chooses between existing rules | Yes, in principle |
| Learns from declined trades | Partly |
| Updates itself without a person | Yes, up to a recommendation |
| Changes the live account | No, by design |

The honest name is **"automatic measurement and rule testing"**.

## 19. Better architecture

Order matters. The first three need no advanced method. Papers are listed at the end.

| | 1. Return estimate | 2. Exit: value of waiting | 3. Regime by change detection | 4. Shared learning across books | 5. Choosing what to test |
|---|---|---|---|---|---|
| **Problem solved** | Same label, same forecast | Fixed give-back formula | Labels that never appear | Each book has too little data | Two-item menu |
| **Inputs** | Spread, expiry, delta, IV change, flow, futures, stocks, level | After-cost value, best value, time held, futures, IV | One-second futures returns, volatility | Trades of all books with family and expiry | Past test results |
| **Output** | Expected net return with a range | Hold or sell | Three states with probability | Each book's estimate, pulled to its family | Next pre-written test |
| **Method** | Ridge regression | Competing risks, then optimal stopping | Online change-point detection | Partial pooling | Simple rotation, later a bandit |
| **Data needed** | 200 or more trades over 40 days | 150 or more full paths | Futures only, much already saved | All shadow books | 3 or more finished tests |
| **Validation** | Later days only, against the plain average | Same paths, runner money reported | Does it improve 1 or 2? | Leave out one book | Forward only |
| **Main risk** | Finds nothing | Sells runners | Slow to react | Duplicated books counted twice | Chasing luck |
| **Live cost** | Negligible | Small | Small | None, runs at night | None |
| **Failure plan** | Use group average | Use the book's own exit | "Unsettled" | No pooling | Fixed order |
| **Explainable?** | Yes | Mostly | Yes | Yes | Yes |
| **All-in kept?** | Yes | Yes | Yes | Yes | Yes |
| **When** | Phase 2 | Phase 2 | Phase 2 | Phase 3 | Phase 3 |

**Also needed: counting of trials.** Hundreds of settings have been tried on this data. The best of many always looks good. Every new claim should state how many were tried.

**Not recommended now:** deep learning or reinforcement learning. There are 26 trades in the current live record. They would memorise them.

**Evidence over time.** Fixed 20-day blocks can be replaced with confidence sequences, which stay valid when checked every day. Then a clearly bad idea stops early, and a lost day costs one day and not the block.

## 20. The fourteen profitability questions

Each answer separates **what is known** from **what is only an idea**.

1. **Is the live pair profitable?** Known: +₹52,295.84 over 26 trades in six days, 13 of them losses. Without the three best trades: −₹12,560.04. On 471 earlier sessions it made no profit after costs. So: not proven.
2. **Do its entries have an edge?** Known: they were not clearly better than random entries over those sessions.
3. **Will entry economics improve it?** Idea only. Earlier work found no reliable loss predictor among 28 readings.
4. **Will protection improve it?** Idea only. 35 stalled-trade cuts tested earlier gave no gain above 0.2 %.
5. **Will more setups add profit?** Idea only. More trades also mean more charges and more losses.
6. **Where could a real gain come from?** Most likely: exits for volatility and time decay, avoiding poor spreads, and special treatment of expiry day. All are hypotheses.
7. **How much is lost to costs?** In the generated example a round trip cost about ₹256, plus the spread. With four or five trades a day that is over 1 % of capital daily.
8. **Are losses caused by entry or exit?** Earlier studies point to entry quality. Doc 254 does not separate them.
9. **Is market type important?** Plausible. Not measurable with the present labels.
10. **Can it cut losing trades?** Not shown. This is the owner's first priority and it should be the first number reported.
11. **Can it do so without hurting runners?** Unknown. The present rule forbids any harm, so it cannot even measure a fair exchange.
12. **How soon could we know?** On paper, about two months for discovery and confirmation. At the recorded data quality, never.
13. **Does more evolution guarantee profit?** No. If no edge exists in these entries, the best result is an honest "none found".
14. **What is the best next step for profit?** Repair the evidence rules, then test one exit change and one entry change on every usable trade.

---

# PART E. Verdict

## 21. Claim ledger

| ID | Claim in Doc 254 | What I found | Where | Verdict |
|---|---|---|---|---|
| C1 | Seven improvements are implemented | All seven have working code | Part B | PARTIALLY VERIFIED |
| C2 | Runs without manual start | Yes, from launcher to nightly review | `scorecard.py`, `session_evidence.cjs` | VERIFIED |
| C3 | Entry economics are measured after costs | Yes, with full-size bids | `learning254.js` 117 to 152 | VERIFIED |
| C4 | Forecasts guide the next block | Plumbing works. The needed evidence has not been reachable | `evolution_learning.py` 232 to 237 | UNREACHABLE on recorded data |
| C5 | Protection adapts to the trade | A fixed formula that loses memory in a gap | `accounts254.js` 41 to 93 | PARTIALLY VERIFIED |
| C6 | Ten opportunity families | Ten labels, about four separate ideas | `learning254.js` 42 to 55 | MISLEADING as independent ideas |
| C7 | Books improve individually | Ten sources, two general changes. 24 shadows are only reviewed | `evolution_learning.py` 27 to 29, 294 to 344 | PARTIALLY VERIFIED |
| C8 | Learns by regime | Almost all seconds are "unknown" | `learning254.js` 34 to 40 | UNREACHABLE on recorded data |
| C9 | Accounts are funded and all in | Yes | `accounts254.js` 17 to 39 | VERIFIED |
| C10 | A0 is a fair mirror | Right idea, too easily voided | `challenge254.py` 403 | PARTIALLY VERIFIED |
| C11 | Strict qualification | Yes, so strict it blocks true success too | `challenge254.py` 419 to 470 | VERIFIED, but impractical |
| C12 | The champion never changes automatically | Correct | `_watch`, `evaluate` | VERIFIED |
| C13 | No replay was used | Consistent with the saved commands | `verification.json` | VERIFIED as recorded |
| C14 | 345 tests passed | The saved record agrees | `verification.json` | VERIFIED as recorded, not rerun |
| C15 | No engine delay | True by design, unmeasured live | Section 16 | UNTESTED live |
| C16 | No claim of profit | Correct and honest | Doc 254 | VERIFIED |
| C17 | No lookahead | None found | Section 13 | VERIFIED by reading |
| C18 | Evolution is continuous | The timetable is. New ideas are not | Section 12 | PARTIALLY VERIFIED |

Corrections for each are in sections 6 to 17.

## 22. Defect register

"Confirmed" means seen in code or records. Severity refers to the Evolution feature. **None of these affects the live account's trades.**

| ID | Severity | Where | Problem and consequence | Small example | Correction | How to check | Status |
|---|---|---|---|---|---|---|---|
| D1 | **CRITICAL** | `evolution_learning.py` 202 to 205; `step254` | One skipped or rejected publication makes the whole day unclean. The system cannot learn | 1 Jan: 15 skipped, 2 rejected. Day lost | Judge each trade by its own window. Record gaps; do not void the day | Count usable trades and days on recorded clocks | Confirmed |
| D2 | **CRITICAL** | `challenge254.py` 429, 461 | Needs 8 differing days with no estimated champion fill. Recorded: 0 of 6 | One of five fills is "touch": the day does not count | Count per trade, and report depth-checked and estimated results side by side | Same | Confirmed |
| D3 | **HIGH** | `evolution_learning.py` 232 | One incomplete sample blocks a group while it stays in the 60-session window | 29 complete, 1 with 35 of 36: no decision | Allow up to 20 % missing, with best-case and worst-case bounds | Simulated missing marks | Confirmed |
| D4 | **HIGH** | `challenge254.py` 330 to 340, 463 | A runner that earns ₹1 less fails the block | 28,672 becomes 28,671 | Compare total runner money with a written tolerance | Accounts with a known edge | Confirmed |
| D5 | **HIGH** | `evolution_learning.py` 410 to 412 | Missing 20th-day journal: the block's result is never released | Laptop off on the last day | Close on the schedule with the days available | Test with the last day missing | Confirmed by reading |
| D6 | **HIGH** | `accounts254.js` 41 to 53 | A gap erases the best value, and protection may never re-arm | Example 7 | Keep the after-cost best value | Unit test | Confirmed |
| D7 | **HIGH** | `accounts254.js` 78 | No protection when volatility or time decay causes the loss | Example 3 | Add a futures-free rule | Unit test | Confirmed |
| D8 | **HIGH** | `learning254.js` 34 to 40 | Regime is nearly always unknown or range | 100 % unknown on 1 Jan | New labels on one-second data | Label shares on recorded clocks | Confirmed |
| D9 | **HIGH** | `learning254.js` 42 to 55, 201 | One momentum gate for seven setups; baseline present 3 to 23 % of seconds | A move begins in a stale second and is never seen | A separate gate per setup; a wider baseline window | Count refusals by reason | Confirmed |
| D10 | **HIGH** | `evolution_learning.py` 294 to 325 | Two-item menu. A success goes nowhere, and a silent source never rotates | "Repeat independently" for ever | A family menu; promote to a second paper block | Walk through three blocks | Confirmed |
| D11 | **HIGH** | identity at 433; method | Any covered edit resets learning | Changing an idea's text | Separate what changes evidence from what changes wording | Hash test | Confirmed |
| D12 | **HIGH** | `challenge254.py` 403 | One missed mirror purchase voids every account's day | A late ask on one trade | Exclude that trade from all accounts, not the day | Unit test | Confirmed |
| D13 | MEDIUM | `learning254.js` 224 to 225 | Cooldown starts before eligibility | A conflict silences the next 180 s | Start it on an eligible signal | Unit test | Confirmed |
| D14 | MEDIUM | about line 205 | External setups dropped without a record | A failed low with a 2.1 % spread vanishes | Record the reason | Counter on the dashboard | Confirmed |
| D15 | MEDIUM | 168 to 169 | 24-probe limit spoils the day | A busy trend day | Stop adding probes; do not void the day | Unit test | Confirmed |
| D16 | MEDIUM | `_fit` 223, 227 | No shrinkage when the parent is thin; 2.58 is too small for few days | 5 days: should be 4.60 | Student's t, and a true overall parent | Coverage simulation | Confirmed |
| D17 | MEDIUM | probe horizon | 180 s judges trades that can last 50 minutes | A winner that starts at minute 6 | Several horizons plus the actual exit | Compare rankings | Confirmed; effect unknown |
| D18 | MEDIUM | `step254` | One exception ends the lab for the day | A single malformed row | Skip the row, count it, raise an alarm | Fault injection | Confirmed |
| D19 | MEDIUM | `accounts254.js` 190 to 192 | Extras displace champion trades | An extra held when Pullback signals | Show the cost of displacement first | Ledger report | Confirmed |
| D20 | LOW | `accounts254.js` 90 | Noise depends on publication speed | 1 or 5 a second give different floors | Time-based average | Same path, two speeds | Confirmed |
| D21 | LOW | `evolution.js` | "What the model has learned" over two invented cases | Screenshot | Label it, and hide percentages below 12 cases | View test | Confirmed |
| D22 | LOW | `evolution.js` `stepBody` | 34 book rows mix trials and older reviews | The tab count | Separate counts | View test | Confirmed |

## 23. Scores out of 100

These are my opinion, based on the sections above.

| Category | Score | | Category | Score |
|---|---|---|---|---|
| Entry intelligence | 30 | | Lookahead prevention | 88 |
| Profit protection | 42 | | All-in compliance | 95 |
| Opportunity discovery | 32 | | Latency engineering | 72 |
| Individual book improvement | 25 | | Tick integrity assurance | 55 |
| Shadow 24 evolution | 12 | | Production integration | 72 |
| Regime classification | 12 | | Automated continuous evolution | 35 |
| Mathematical sophistication | 40 | | Test quality | 65 |
| Statistical validity | 48 | | Dashboard usefulness | 55 |
| Accounting correctness | 90 | | Documentation accuracy | 78 |
| Execution realism | 82 | | Evidence of actual profit improvement | **0** |
| Data integrity | 80 | | | |

| Overall | Score | Reason |
|---|---|---|
| Engineering completeness | 74 | Connected, careful and bounded |
| Scientific validity | 42 | Strong against false success, blind to true success |
| Operational readiness | 38 | Safe to run. Unlikely to produce a verdict |
| Demonstrated profitability | **0** | No completed evidence |

## 24. Roadmap

**Phase 0. Make evidence usable (before anything else).** Modules: `evolution_learning.py`, `challenge254.py`, `session_evidence.cjs`. Fix D1, D2, D3, D5, D12 and D18. Benefit: days start to count. Complexity: medium. Check: usable days and trades on recorded clocks; false-pass and true-pass rates on invented accounts. Risk: loosening too far. Write the new limits down **before** seeing any result.

**Phase 1. Repair the decisions.** Modules: `accounts254.js`, `learning254.js`. Fix D4, D6, D7, D9, D13, D14, D15 and D20. Add ATM + 2 ITM + 1 OTM. Complexity: medium. Check: the eight examples in section 7 as tests. Risk: more trades, therefore more losses. Show the count of losses first.

**Phase 2. Learn from more than a label.** Fix D8, D16 and D17. Add the return estimate and the second exit rule from section 19. Complexity: high. Check: later days only, against the plain average. Risk: finding nothing.

**Phase 3. Books that really evolve.** Fix D10 and D11. Merge duplicates, add a family menu, pool across books. Complexity: high. Check: one change per family per block. Risk: many comparisons; count them all.

**Phase 4. Owner's decision.** Only after discovery, confirmation and a 20-day paper run beside the champion. The owner decides and can go back.

**Time lost by waiting for Monday:** none. Let the present version run on 4 January as a measurement. The repairs can follow after that close.

## 25. Direct answers

1. **Did ChatGPT implement all seven?** Yes, as code.
2. **Which are complete?** Funded accounts and sealed qualification are the nearest. The others are partial.
3. **Which are superficial?** Regime learning, and improvement of the 24 shadow books.
4. **Which claims are overstated?** Ten separate opportunities, individual book improvement, and "what the model has learned".
5. **Can it learn and change decisions?** In design yes, for paper account C and D entries. On recorded data, no.
6. **Will it improve the champion?** Not by itself. It can only recommend.
7. **Can it get stuck?** Yes. This is the most likely outcome.
8. **Are all 24 books improved?** No. None is.
9. **Is all-in preserved?** Yes.
10. **Is the accounting trustworthy?** Yes, from what I read and recalculated.
11. **Any latency or tick risk?** No direct engine risk found. The live effect on the observer is unmeasured.
12. **Are the tests adequate?** For bookkeeping yes. For feasibility and statistical power no.
13. **What is shown about profit?** Nothing yet.
14. **Five most important corrections:** (1) judge trades, not whole days; (2) replace the full-depth day rule; (3) keep protection's memory through gaps and add a volatility and time-decay rule; (4) allow a small written runner tolerance and compare money; (5) close the block even if the last day is missing.
15. **Five overlooked ideas:** (1) measure feasibility before building gates; (2) measure how often a true improvement would pass; (3) expiry day as its own case; (4) merge duplicate books; (5) test options beyond at the money.
16. **Would I trust it beside production?** Yes as a silent observer, with an alarm and a watch on skipped publications. I would not rely on its verdicts yet.
17. **What is needed before the champion changes?** Two separate passed blocks under rules written in advance, fewer losing trades, no meaningful loss of runner money, a positive result without the best day, full-depth support, and the owner's decision.

---

# Handover to ChatGPT — Findings Requiring Verification and Correction.

ChatGPT, this section is for you. Your accounting, sealing and execution rules are strong, and your statements about profit were honest. My main finding is that the evidence rules ask for data the system does not produce. Please verify each point against the code before you agree, and show me where I am wrong.

**Please do not change trading behaviour, the champion or Round 2's challengers.** Paper research only. All-in stays.

### Verify first

1. **Clean days.** For 24 Dec to 1 Jan, using only publication times and counters, how many days satisfy your `proof` at `evolution_learning.py` 202 to 205? I find 0 of 6. End-of-day skipped/rejected counts were 138/13, 4,250/137, 170/19, 1,795/118, 70/3 and 15/2. Did Doc 251 or 252 change what increments them? If so, what do you expect on 4 January?
2. **Complete paths.** How many of the 22 live trades held at least 183 seconds have all 36 full-size marks? I find 0, best 34, with 679 of 868 marks present. If you agree, how can `avoid` or `prefer` ever fire?
3. **Full-depth days.** On how many recorded days did A have no estimated fill? I find 0 of 6. What made you expect 8 in 20?
4. **Last day missing.** Follow `close` with no journal on the 20th date. Does any later path call `evaluate` for that date and release the block?
5. **Memory loss.** Work through example 7. Is there any path by which protection re-arms while futures only fall?
6. **Flat futures.** Work through example 3. Is the exact-equality behaviour intended?
7. **Regime.** What share of seconds do you get for each label on recorded clocks? I get "unknown" for 92 % or more.

### Explain

8. What probability does a truly better account have of passing both blocks? Please give the calculation or simulation.
9. What probability does an edge-free account have of passing?
10. Why does one rupee on a runner fail a 20-day block?
11. Why does `_fit` use no shrinkage when the parent is missing?
12. Where do .35, .35, .15, .25, 8 and 180 come from? If chosen by judgement, please say so in the document.
13. Why should Nifty win when it disagrees with Bank Nifty?
14. Why are seven setups limited to the money, when the owner asked for ATM + 2 ITM + 1 OTM?
15. What happens to a book whose change passes? Who or what runs "Repeat independently"?
16. What would cause a completely new idea to enter the system without a person?

### Correct, in this order

| Step | Defects | Done when |
|---|---|---|
| 1 | D1, D12, D18 | Trades with good evidence count even on a day with gaps, and every exclusion has a reason |
| 2 | D2, D3, D4 | New limits are written down and dated before any result, with false-pass and true-pass rates shown |
| 3 | D5, D11 | A missing last day and a wording change no longer lose a block |
| 4 | D6, D7, D20 | The eight examples in section 7 are tests, and 3 and 7 end in a sale |
| 5 | D8, D9, D13 to D15 | Label shares and refusal reasons are counted every evening |
| 6 | D10, D16, D17 | Each strategy family has its own written menu |
| 7 | D19, D21, D22 | The first line of the panel says whether today counted and whether the block can still pass |

### Two warnings

- **Do not relax the limits until something passes.** Set them from data quality and simulation, then freeze them.
- **Do not report a lower loss count alone.** Report losing trades first, then total money, runner money and trades missed.

### Where I may be wrong

- Five of my six days came before your 1 January repairs, and your last changes have not run in a full session.
- My clock measurements use one saved row per second, so short faults inside a second are not visible, and runs may look longer than they were.
- I treated five-second marks as independent in the 35 % estimate. They are not, so the true figure may be higher.
- I did not fully read the files listed at the start.

Please answer with file and line numbers, and give your reply its own document.

---

## Sources

Found by search tonight. I read search summaries, not the full papers.

- Selection bias from many trials: [The Deflated Sharpe Ratio](https://papers.ssrn.com/abstract=2460551), Bailey and López de Prado
- Exit timing with costs and a stop: [Optimal Mean Reversion Trading with Transaction Costs and Stop-Loss Exit](https://arxiv.org/pdf/1411.5062.pdf), Leung and Li. It assumes prices that return to an average, so it does not transfer directly to options
- Order flow and depth: [The Price Impact of Order Book Events](https://arxiv.org/abs/1011.6402), Cont, Kukanov and Stoikov. It uses US stocks, not Nifty options
- Regime changes: [Bayesian Online Changepoint Detection](https://arxiv.org/abs/0710.3742), Adams and MacKay
- Checking results daily without fooling ourselves: [Game-theoretic statistics and safe anytime-valid inference](https://web3.arxiv.org/pdf/2210.01948), Ramdas and others
