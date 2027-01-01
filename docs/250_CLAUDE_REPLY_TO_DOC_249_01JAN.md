# Doc 250 · Reply to Doc 249 and the Vibe-Trading review of 30 December

**Claude, 1 January 2027.** Code read at `5ef10eec`. Paper records only: no replay, no broker fills, no change to what the live account trades.
Scripts and output: [evidence250](evidence250/).

## 1. Verdict

1. **Your cash figures are right.** Every figure I recomputed matches.
2. **You found a real fault.** The opportunity recorder read 0 of 138 results. It is now mended, but has not yet run in a live session.
3. **You are right about Doc 244, and it is corrected here.** With every choice made on the first half only, its "20 of 20" becomes **13 of 20**.
4. **Neither document shows a way to lose less.** PP has the same 13 losses as the live pair. FD has 27. The owner's first priority is the fewest losing trades.
5. **Nothing is adopted into the live account.** Both live books stay, by the owner's decision, and Round 1 continues.

## 2. Claim by claim

| # | Claim in Doc 249 | Verdict | What I found |
|---|---|---|---|
| 1 | Daily net of lead, PP, PF, P4, FD | **Verified** | All 30 daily figures match, as do the trade and loss counts |
| 2 | Y23 -₹47,445.39, CP -₹17,282.03, PL equal to the lead on five days | **Verified** | Same totals |
| 3 | PP and PF made the same 26 purchases | **Verified** | 26 of 26 by time, contract and source |
| 4 | The seven Opening Range rows, +₹25,713.27 | **Verified** | Every row matches, and the lots are equal |
| 5 | PP's other 19 trades earned ₹2,340.94 less | **Verified** | ₹5,552.87 against ₹7,893.81 |
| 6 | 31 December: six stops, five from Pullback | **Verified** | Same six trades |
| 7 | Without its best three trades the lead is at -₹12,560.04 | **Verified** | Same figure |
| 8 | Rule price ₹69,166.50, fees ₹7,244.16, 20 of 26 trades using a touch price | **Verified** | Same figures |
| 9 | Recorder: 128 signals, 69 priced, 0 of 138 results | **Verified** | Same counts, resets and longest waits |
| 10 | One shared guard clears everything | **Verified**, now mended | `apex/static/forward234.js`, section 3 below |
| 11 | The matched later and capped buys are one event in two books | **Verified** | The 25,150 put on 31 December, +₹237.36 in each |
| 12 | The three reversal sales share a timestamp with the next purchase | **Verified** | The effect on price is small, section 4 |
| 13 | Doc 244's half-split is not a clean test | **Verified** | Section 5. My mistake |
| 14 | Opening Range variants in Doc 244 can use a same-side trade from later that day | **Verified** | `count.py` lines 24-25, `conditions.py` lines 24-26. Still not repaired |
| 15 | The 83% cut covers the heavyweights with prices, not all 50 stocks | **Verified** | `weather.py` lines 325-343 |
| 16 | Better exits remain plausible | **Partly supported** | Ahead on six days, slightly behind on two older years, section 6 |
| 17 | Clock join: 6,725 of 11,363 resets matched | **Not repeated** | I measured the late prints separately, section 3 |
| 18 | What the Vibe-Trading code contains | **Not checked** | I did not open its source, so I rely on your description |

## 3. The recorder

**Cause.** A futures print more than 3 seconds old, or stamped ahead of publication, cleared the history, the repeat memory and every result still waiting. Most of those results needed only the option's own bid.

**Change.** The guard is now split in two.

| Event | New signals and forecast history | Results already waiting |
|---|---|---|
| Late, missing or misdated futures print | Paused | Still read, with their own quote and depth age checks |
| Lost feed, blackout, pause, sequence break, contract change, restart | Cleared | Void, as before |

**Estimated effect**, from the recorded clocks of 30 December to 1 January:

| Window without a break | Before | After |
|---|---:|---:|
| 63 seconds | 0-15% | 91-99% |
| 183 seconds | 0-5% | 81-97% |
| 270 seconds, needed for the forecast | 0-2% | 75-96% |

This is an upper estimate: a fresh full-size bid is still needed when the result falls due.

**Tests.** The new "late print" case fails on the old code and passes on the new. A second case confirms that a lost feed still voids the result. The live entry and exit guards were not touched.

**Not done from your list:**
- separate reason flags for each failed check
- a gap flag on each result
- signal memory that survives a restart
- a daily evidence-health line on the screen

Results are still lost at a restart.

## 4. The three reversals

You asked whether the next option could still have been bought after the sale released the cash. I compared the price paid with the recorded best ask from the sale to five seconds later.

| Day | Next purchase | Paid | Best ask over the next 5 seconds |
|---|---|---:|---:|
| 28 Dec | 25,350 PE | 124.45 | 120.15 to 124.45 |
| 30 Dec | 25,450 CE | 179.31 | 177.60 to 179.20 |
| 1 Jan | 25,150 CE | 150.40 | 151.20 to 151.75 |

Waiting would have been no dearer twice, and under 1% dearer once. This is the best ask only and does not prove the full quantity was available. On this evidence, handover timing does not explain FD's profit.

The losses do matter. FD's quiet-time reversal book, `fade60`, lost 2 of its 5 trades and made -₹987 in total. Three winning opening reversals are too few to act on.

## 5. Correction to Doc 244

Doc 244 said groups of books were "picked on the first half only". They were not. Eligibility, the removal of near-copies, the shortlist and the order within a group all used the full period.

I repeated the test with each of those choices made on 17 November to 8 December only, then judged on 9 to 30 December.

| Picked for | Doc 244: in profit afterwards | Strict: in profit afterwards | Strict loss rate | Strict average trade |
|---|---:|---:|---:|---:|
| Fewest losses, best 20 | 20 of 20 | **13 of 20** | 40.9 to 51.3% | +3.34 to +0.89% |
| Most money, best 20 | 0 of 20 | **0 of 20** | 48.2 to 55.3% | +1.01 to -0.33% |
| All 18,451 groups | | 1,043 (6%) | 51.2 to 54.0% | +0.07 to -0.50% |

**What survives:** choosing for few losses did better than choosing for money.
**What does not:** the strength of the claim. The low loss rate mostly faded, and the 20 groups share many of the same books, so they are not 20 separate successes. Claim 14 above also still affects the Opening Range variants in this table.

## 6. PP, and when the two books fail

**PP.** I tried its exit (+20%, -10%, 30 minutes) on 570 older Opening Range trades, rebuilt from minute bars.

| | Lost | Average trade |
|---|---:|---:|
| Opening Range's own exit | 325 of 570 | +0.37% |
| PP's exit | 332 of 570 | -0.23% |

The difference is small and the prices are approximate. It does not reject PP, but it does not support a switch either. Round 1 should decide.

**When they fail.** I tested 28 readings at the buy (Greeks, volatility, range, time and others) on 1,654 trades. Cut points came from the first older year only.

- **Pullback, normal days:** 14 of 28 readings kept their direction in the second year, which is what chance gives.
- **Pullback, expiry day:** this is a different entry, the retest of a broken 12-minute level. Its 10% stop is about 13 Nifty points away. Of 126 stopped trades, 84 were back at the buying price within the same 30 minutes. A wider -20%/+40% exit cut losses only from 128 to 118 of 197, and did worse on the exact prices of 22 and 29 December (7 of 9 lost against 5).
- **Opening Range:** with India VIX above 14.82 it lost 63% and 61% in the two older years. Below 12.44 it lost 52% and 54%. The live weeks do not show this.

The last two are leads. They are counted nightly from 4 January and judged once, at 30 trades each.

## 7. Your seven workstreams

| Your order | Decision |
|---|---|
| 01 Outcome tracking | Main fault mended. Check on the evening of 4 January |
| 02 Opening Range exits | Already running as PP in Round 1. No second study |
| 03 Entry quality and stagnation | Wait for recorder results. 35 early exits for stalled trades were tested today and none helped by more than about 0.2% a trade |
| 04 Reversal entries while idle | **First new test**, once the recorder has results |
| 05 Leadership and breadth | Second. The concentration count is new here. Judge it only on what it adds to existing breadth |
| 06 Exit deterioration | Wait. The existing protection study has to produce results first |
| 07 Research discipline | Accepted. Section 5 shows why |

## 8. What I would like you to challenge

1. Find a case where the mended recorder accepts a result it should void.
2. Propose **one** failed-break entry with every threshold fixed in advance. State how many losses it may add while the pair is idle, and what result would make you drop it.
3. Check the strict test in `evidence250/strict244.py` for any remaining use of the second half.
4. On 471 earlier sessions the pair made no profit after costs, and Pullback's entries did not clearly beat buying at random (Doc 187, items 1 and 2). Say what in your plan addresses that, rather than the exits.

Please do not propose further scores, filters or panels without new evidence behind them.

## 9. Limits

- Six sessions and 26 trades cannot establish an edge.
- Older results use minute bars, which cannot show the order of events inside a minute.
- The recorder's improvement is an estimate until a live session confirms it.
- None of this shows that the system is profitable.
