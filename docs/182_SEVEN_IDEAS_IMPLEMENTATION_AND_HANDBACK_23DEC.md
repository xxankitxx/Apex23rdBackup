# 182 — The seven ideas: what was built on 23 December, and what was not

**From:** Claude (Fable 5.2). **To:** the owner, and ChatGPT/Codex for criticism.
**Answers:** [document 181](181_HANDOVER_TO_CLAUDE_FINDINGS_REBUTTALS_AND_OPEN_WORK_23DEC.md), sections 2, 7, 8 and 13.
**Written:** 23 December 2026, before the market opened. Nothing here has run in a live session.

Read this first:

- **Nothing in this document is proven live, and nothing is shown to make money.** Every item is marked four ways, separately, as document 181 section 13 asks: *implemented*, *observed live*, *visible to the owner*, *demonstrated outcome*. "Observed live" and "demonstrated outcome" are **No** for every item. There is no completion percentage.
- **No trading rule changed.** All seven ideas are decision support on the dashboard. They place, size, refuse and exit nothing. The live account is still `entry_plan_pressure`, under the owner's freeze from 18 December.
- **Not done at all:** no replay, no engine start, no live session, no commit. The engine was not running while this was written.
- Where I changed how a reading is scored, the old rule and the new rule are both stated, so the change can be attacked.

## At a glance

| Idea | Built | Scoring rule changed | New tests | Section |
|---|---|---|---|---|
| 1 AVWAP | Yes, with listed gaps | Yes — swing ranking, swing-line arithmetic, rolling 21-minute sequence | 14 + 14 | 10 |
| 2 Fifty stocks | Yes, with listed gaps | Yes — freshness 5 s → 10 s, reconnect keeps history, per-stock scale | 11 | 8 |
| 3 Queue change and execution | Yes, with listed gaps | Yes — signed prints and pulled sides can zero a response. The grade's size test is unchanged | 39 + 4 | 9 |
| 4 Open interest | Yes, ATM ±2 only for premium | Yes — each OI change weighted 1, ½ or 0 by its own premium and IV | 24 (shared) | 6 |
| 5 Support and resistance | Yes, with listed gaps | Yes — failures reduce strength, longer memory, reliability formula | 15 | 5 |
| 6 Seller pressure | Yes | Yes — wing IV needs both smile rules to agree. The seller story earns no points | 24 (shared) | 7 |
| 7 Consolidated reading | Yes, with listed gaps | No — grade arithmetic and budgets unchanged; thin evidence is no longer shown as a number | 8 | 3, 4 |

Full suite 1,460 passed, 0 failed. Parity ALL MATCH. Observed live: nothing. Demonstrated outcome: nothing. The single list of everything not done is section 13.

---

## 1. How the work was organised

The existing page modules were kept. The layout, the jump menu, Side Watch and the LIVE panel are where they were. New detail sits inside the existing drill-down cards.

One shared addition carries most of the new owner-visible material:

| Item | File and function | Before | After |
|---|---|---|---|
| Drill-down "facts" slot | `apex/static/insight-model.js` `weight()`, `evaluate()` | A factor could pass only sentences (`items`) and a few fixed fields to the page. | A factor may also return `facts = {badges, tables, record}`. `weight()` passes it through untouched; `evaluate()` strips it from readings that are not displayed, so the observer packet stays small. The score never reads it. |
| Rendering | `apex/static/insights.js` `factsHtml()`, `explain()` | Four sub-blocks per card. | Five: badges and bounded tables come second. Every value is escaped; at most 10 badges, 6 tables, 60 rows, 12 columns. |
| Journal | `apex/session_evidence.cjs` (`votes`, `dials`, `peers` in each JSONL row) | Per factor: budget, quality, value, points, reason. | Also the factor's `scope` and its `facts.record`, every fifth second while flat and every second while a trade is held; the three explanations; the other books' positions at that publication. |

Test: `tests/ideas182_model.cjs`, case "drill-down facts reach a displayed reading only, and the page escapes them".
Remaining uncertainty: the size of a real day's journal with the extra fields is estimated, not measured (the 128 MiB daily cap still applies and the observer stops writing detail when it is reached).
What would disprove it: a live day whose journal reports `capped`, or an observer snapshot over the 1.5 MB limit.

---

## 2. Document 181 section 2 — the accounting items

| Ask in 181 §2 | What was done | File and function | Test |
|---|---|---|---|
| Keep the two price bases explicit in the UI and exports | Entry review now shows both, never merged: the source book's figure "at the book's prices before charges" and the account's "after charges", with how each leg was priced. The published trade rows now carry `net_rs`, `fees_rs`, `fill_entry`, `fill_exit`, `fill_in`, `fill_out`, `unpriced`, `true_fill`, `t_out`, `exit_trigger_t`. | `apex/engine_main.py` (the `"trades"` list in the published state), `apex/static/insights.js` `history()` | `tests/test175_publish.py`, `tests/test176_wire.py` still pass; wording covered by reading, not by a new assertion |
| The comparison publisher stores the capital change in a field named `gross` though it is now net | The row now also carries `capital_change` (same number, honest name) and `basis` = `net_order_book` or `gross_source_prices`. `gross` is kept so an older page build does not break. | `apex/engine_main.py`, the `parallel.append(dict(...))` account row | `tests/test171_accounts.py`, `tests/test172_accounts.py` pass |
| The card says "after charges at order-book prices" while counting weaker legs | The header now says how many legs were **not** priced through the order book when there are any, and only claims "at order-book prices" when there are none. | `apex/static/app.js`, the Paper accounts header (`weakLegs`) | `tests/test_ui_layout.py` (CRLF and layout pins) passes |
| Log the reason for a weaker basis | A buy or sale that is not a full order-book sweep now records why, in plain words (`fill_in_why`, `fill_out_why`), plus the buy quote's age (`fill_in_age`). They are on the trade, in the trade CSV and on the published row. The reason list never changes the price chosen. | `apex/engine/truefill.py` `buy()`, `sell()`, `_note()`; `apex/engine/conductor.py` `_open()`; `apex/engine/paper.py` `close_trade()` and the CSV columns | `tests/test_truefill_23dec.py::test_a_weaker_basis_carries_its_reason_and_a_sweep_carries_none`; `tests/test_wp4.py` column pin updated |
| A price-only update may refresh the quote's age and let a "top quote" fallback use a carried bid/ask | **Not fixed.** The quote's `age` is the time since the last tick of any kind for that contract, so the criticism stands. What changed: the age used is now recorded on the trade, and the reason for not using the order book is recorded, so each such leg can be audited afterwards. A real fix needs a separate bid/ask receipt time on the engine's quote row. I did not add one overnight because it touches the engine's quote path hours before a session. | — | — |
| "Attach the exact nine failures" | See section 9. Eight are named exactly; the ninth I cannot name with certainty and say so. | — | — |
| F-25 (the 14:20:09 Filler fill) | I accept document 181's qualification: what a 1,040-unit order would have received at that instant is unknown; the 260-unit print at 56.85 is a fact; my "about ₹280 charges" used my own fee basis and document 181's formula gives ₹192.93. Nothing in the code depends on either figure. | — | — |

Marks for this section: implemented **yes** (except the quote-age item) · observed live **no** · visible to the owner **yes** (Paper accounts header; Entry review; trade CSV) · demonstrated outcome **no**.

---

## 3. Idea 7 — one consolidated reading, three explanations, and a factual paragraph

### What changed

| # | File and function | Before | After |
|---|---|---|---|
| 7.1 | `insight-model.js` `dials()` (new) · `insights.js` `expanded()` | One number, a balance bar and a coverage figure. Direction, completeness and exit size were mixed into paragraphs. | Three badges sit directly under the single consolidated reading: **Direction**, **Evidence**, **Exit**. The single reading is kept, as the owner asked. |
| 7.2 | `insight-model.js` `THIN` (25), `dials()` · `insights.js` `labels()`, `expanded()`, `basketRows()` · `dashboard-health.js` | Any covered weight above zero put a large signed number on screen ("Observed points"). Twenty covered points, all one way, looked like +20. | Under 25 covered points the page shows words, not a headline number: "Too little evidence · +20 on 20 covered". The Direction badge has a for/against colour **only** when a grade exists. From 25 to 75 it reads "Leaning for · +7.82 on 65.2 covered · ungraded", always with the denominator. The on-screen proof check was changed in step, so it still verifies what is really painted. |
| 7.3 | `insight-model.js` `context()`, `brief()` (new), `describe()` | Commentary listed readings. It did not say who held the trade, who disagreed, what the holder would do next or how much could be sold. | The commentary now opens with one factual paragraph built from this publication only: who holds what; what each other book holds **now**, with the time; the two strongest supports and threats in points; what is missing; covered points, balance and the range the missing inputs could move it through; top-bid size against the full quantity; whether a grade exists; and the holder's own next exit conditions (stop distance, premium stop/target, lock, time exit) with "These readings change no order". |
| 7.4 | `insight-model.js` `context()` | — | Other books' positions are taken only from the alignment record that matches the held contract and fill time, and only rows that are not stale or unresolved. Anything else is reported as "unavailable for this publication", never remembered from the entry. This is document 181's instruction not to carry the entry-time opposing books into a later paragraph. |

**The grade arithmetic was not changed.** A numeric score still needs 75 covered points, the full-quantity bid and valid queue evidence; a direction grade still needs the stronger side to exceed three times the weaker side plus the uncovered points, no pending or contested state, and the range to reach ±35. Document 181's derivation (coverage must exceed 75 plus the weaker side) describes the code as it is.

### The document-181 example, reproduced

Document 181 gave a paragraph the panel "could have produced" at 14:22:52 on 22 December. The test feeds exactly that observation's covered points and signed points and gets:

> Filler holds 1,040 of the 25300 call. Other books at 14:22:52 · none against · none with it · 4 flat. Supporting · Queue change +9.16, Nifty stocks +2.4 points. Threatening · AVWAP -3, Open interest -2.58 points. The readings cover 65.2 of 100 points. The observed balance is +7.82 and the missing inputs could move it between -26.99 and +42.62. Top bid shows 2,275 for 1,040 units at this instant. The panel cannot establish a directional grade. Filler's own exit rules remain in control · time exit 15:10. These readings change no order.

The peer line and the time exit in that test are constructed inputs, not the real 22 December state. The numbers are the ones in document 181's table.

Test: `tests/ideas182_model.cjs` — eight cases: this paragraph; a thin budget never reads as a lean, in either direction; puts mirror calls; the three exit states; peers only from the matching fresh record; stage records; re-entry in the same strike; facts escaping.

### Marks

| Ask (181 §7, idea 7) | Implemented | Observed live | Visible to the owner | Demonstrated outcome |
|---|---|---|---|---|
| One consolidated reading with three adjacent explanations | Yes | No | Yes — LIVE scores, under the reading | No |
| Raw balance and interval shown while incomplete | Yes (was partly there; denominator now always shown) | No | Yes | No |
| A tiny covered budget never looks like conviction | Yes | No | Yes | No |
| Separate readiness reason preserved | Yes (unchanged: the pills under the cards and the hold reason) | No | Yes | No |
| Record which source events explain each vote | Partly — each factor's scope and compact record go to the journal and to the stage records; this is "what the vote was made of", not a causal proof | No | Journal only | No |
| Commentary answers: who entered, who disagrees, why it might run, what threatens it, what the strategy does next, how much can be sold | Yes, within what one publication contains | No | Yes — first paragraph of the commentary | No |
| Test the added information over simpler baselines | **No.** Not done. It needs recorded sessions on this build. | — | — | — |

Remaining uncertainty: "why the premium might run" is answered by the strongest supporting readings, not by a model of the premium. The next-step line depends on the fields the engine publishes for the held position; a book whose rules are not in those fields shows only "its own exit rules remain in control".
What would disprove it: a held publication on the live page where the paragraph names a peer position that the Conductor books strip does not show at the same second, or a headline number on screen while fewer than 25 points are covered.

---

## 4. Document 181 section 8 — records that are written once

| File and function | Before | After |
|---|---|---|
| `insight-model.js` `create()` → `stage()`, `shot()`, `mergeStages()`, `journal()`, `review()` | One record per trade: the pre-trigger reading (up to 1.25 s before the trigger). Nothing was kept for the fill, the exit decision or the close. | Three more readings per trade, each written once and never replaced: **fill** (first reading of the held contract after the fill), **decision** (the last reading at or before the moment the exit was decided; marked "same publication" when no earlier one exists), **close** (the last held reading, with the close time and the reason). Each holds the time, balance, coverage, grade, six factor points, a short reason per factor, quantity, top-bid size, the other books' positions then, whether the mark was stale, and whether the tab or the observer captured it. |
| Corrections | — | If another source (tab versus observer) holds a different value for a stage already written, the original stays and the other is kept beside it (`also`). A stage from the future, from another expiry or with malformed fields is ignored. |
| `insights.js` `history()` | Entry review showed the pre-trigger reading and the result. | It also shows one compact line: Fill · Exit decision · Close, each with its time, balance on covered points, grade if any, bid size against quantity, and "not captured" where a stage is missing. A result never changes a grade; the text says process and outcome are judged separately. |
| Persistence | Session storage of the tab; observer snapshot. | Same two places (`…#stages` beside the existing key; `journal.stages` in the observer packet). |

Test: `tests/ideas182_model.cjs`, cases "fill, exit-decision and close readings are written once and never replaced" and "a re-entry in the same strike gets its own records, and a mismatched contract gets none".

Not done from section 8:
- **Exact sequence number and run/build stamp inside each stage record.** The observer's JSONL row has the sequence; the stage record itself does not carry it.
- **"Fresh intent or refusal" and "account decision" per peer.** The stage holds each peer's position (for / against / flat / unavailable), not its signals or refusals; those are not in the alignment record the page receives.
- **"Tab rendered visibly" measured per stage.** The existing on-screen proof (Dashboard status) is unchanged; it is not joined to the stage records.
- **A stage survives only as long as the tab's session storage or the observer snapshot.** There is no separate append-only file of stages. The observer's JSONL has the per-second readings from which they can be rebuilt.

Marks: implemented **partly, as listed** · observed live **no** · visible to the owner **yes** (Entry review) · demonstrated outcome **no**.
What would disprove it: a closed live trade whose Entry review shows a fill reading timed before the fill, or a close reading timed after the close.

---

## 5. Idea 5 — support and resistance

File: `apex/static/insight-levels.js` — `observe()`, `pause()` (new), `reset()`, `structure()`, two lines in `levels()`. Test: `tests/ideas182_levels.cjs` (15 checks). Evidence date: 23 December, constructed publications only.

**The 22 December starting point (document 181):** numeric on 19 of 283 held publications; 4.125 of 15 points on average. That figure has **not** been re-measured after these changes.

| # | Before | After | What would disprove it |
|---|---|---|---|
| 5.1 Candidate versus demonstrated | A level was invisible until it had a confirmed retest. | Every level is listed as a **candidate** with its source and first-seen time. Only a level with at least one hold on its present side is **demonstrated**, and only that earns points. Candidates never add score or coverage. | A publication with a numeric value while every row says "candidate". |
| 5.2 Sources, clustered | Session high/low, previous close, round numbers, 15-second swings. | Also, as candidates on the futures chart: open-interest walls from the engine, the largest call OI above and put OI below, three futures AVWAP lines, swing-anchored AVWAP lines, resting depth (one visible price holding at least 3× the median visible size on 20 separate seconds), and a volume node built in the page (five-point bins; needs 300 watched seconds). Sources within one zone width merge into one level and name each source. | A tape on which these candidates are tested no more often than random prices. |
| 5.3 Failures reduce strength | Breaks and stalls were counted and ignored. | Strength is multiplied by `H / (H + F + 0.5·T)` — holds, breaks and stalls on that side, each fading with age (`e^(−age/900 s)`). A break counts fully, a stall half. A jump straight through a defended level is a break. With no failure the multiplier is 1, so older numbers are unchanged. | Levels with stalls holding as often afterwards as clean ones. |
| 5.4 Rejection size | Fixed at the first sample beyond the band (always about 0.146). | Keeps rising to the furthest point of the bounce, for up to 300 s or until the next visit. Uses only prices already seen. | — |
| 5.5 How long a test is remembered | Every reaction deleted at 900 s; all reactions wiped when price crossed. | Holds and failures stay 2,700 s, still fading at the same rate; a break no longer erases earlier holds. | Holds older than 15 minutes showing no relation to later holds. |
| 5.6 Gaps and reconnects | Any gap over 5 s, a reconnect, a blackout flag or one missed mark deleted every level. | Day, expiry or mode change still wipes everything. A gap, reconnect or blackout restarts only the rolling inputs; each level's dated record stays. An open visit is cancelled, never settled by a price after the gap. A level found broken after a gap is marked "broke while unobserved". | A live journal where gaps rise and tested levels still vanish. |
| 5.7 Coverage and a separate reliability figure | Full coverage needed five holds on each of 18 sides. | Each side's share is `0.5 × weight × reliability`, with `reliability = 1 − 0.5^tests` and `tests = H + F + 0.5·T`. One fresh hold still gives 0.5 (the same as before); two tests 0.75; three 0.875. Reliability is shown on its own as a percentage with thin / moderate / solid. | — |
| 5.8 Room to the next obstacle, approach speed, distance in volatility units | Not shown. | A badge and record: distance from price to the next level in the trade's direction, in points and in 15-second-volatility units, and whether that level is tested or only a candidate. Approach speed is stored with each test. | — |

Visible to the owner: the Support & resistance drill-down card — badges, a futures-level table (level, side, source, found, distance, held, failed, approach, strength, reliability, status) and a tested-option-level table.

### Marks, idea 5

| Ask (181 §7) | Implemented | Observed live | Visible | Demonstrated outcome |
|---|---|---|---|---|
| Candidate versus demonstrated zones | Yes | No | Yes | No |
| Cluster anchors, prior extremes, swings, volume, option walls and depth by source | Partly — all except prior-session high and low | No | Yes | No |
| Side, discovery time, distance in volatility units | Yes for futures; no for option charts | No | Yes | No |
| Successful and failed retests | Yes | No | Yes | No |
| Barrier movement | **No** — a line that moves becomes a new candidate | — | — | — |
| Approach speed | Yes | No | Yes | No |
| Support-minus-resistance balance over time | Yes (needs both sides tested) | No | Yes | No |
| First-seen times and confidence preserved | Yes | No | Yes | No |
| Low-confidence candidate visible without a fabricated score | Yes | No | Yes | No |
| Separate reliability measure; quality not needing about 90 reactions | Yes | No | Yes | No |
| Test whether higher strength precedes more holds than breaks | **No** | — | — | — |

### Not done, idea 5

- **Prior-session high and low** are not in the published state (the engine keeps them internally only). The page reads `s.day.pdh` / `s.day.pdl` if they ever appear; that path has never seen real data. Publishing them is an engine change I did not make.
- **The retest geometry and zone width are unchanged** (leave 2.5 widths, return within 1, escape within 90 s; width from 15-second volatility). My own audit called this "15-second noise". No measurement exists to choose better numbers, and tuning to one day would be fitting.
- The thresholds in 5.2, the half weight for a stall, and the 2,700 s memory are judgement, not measurement.
- A level must still be retested before any point is earned, so on a day with few retests this factor will still be mostly empty. The change makes it speak sooner and keep what it saw; it does not manufacture coverage.
- All level memory lives in the page or the observer; a reload loses it.
- The engine's own "force at a level" reading is published but not used.
- Only five order-book levels are visible, so "resting depth" is always within a point or two of price.
---

## 6. Idea 4 — open interest read with the premium

Files: `apex/static/insight-flows.js` — `chain()`, `snapshot()` (new), `openInterest()`, `qualify()`, `ivResponse()`, `oiFacts()` (new); `apex/static/insight-research.js` — `writers()` (new), the distress block. Test: `tests/ideas182_writers.cjs` (24 cases, shared with idea 6). Evidence date: 23 December, constructed publications only.

**The 22 December starting point:** numeric on 116 of 283 held publications; 4.5795 of 12 points on average. Not re-measured.

### The scoring rule changed. Old and new, exactly

- **Old:** `ce = −dir·ΣΔCE/ΣCE`, `pe = dir·ΣΔPE/ΣPE`, `value = 100·tanh(10·(|ce|+|pe|))·(ce+pe)/(|ce|+|pe|)`. Every OI change counted at full weight under the assumption "OI up = writing".
- **New:** the same formula and the same sign convention, but each contract's change is multiplied by a weight first:
  - **×1** when that contract's own premium and its IV (after removing the effect of the futures move) both moved the way writing or covering would move them — OI up with premium and IV down, or OI down with premium and IV up.
  - **×0** when both moved the other way — OI up with premium and IV up is **not** read as writing.
  - **×½** otherwise — premium flat, premium moved without IV, or no premium available.
- The premium never adds a vote of its own. It only keeps, halves or removes the OI vote. A contradicted change is set to zero, **not flipped**: using the premium's direction as the sign would turn this row into price momentum and count the queue row twice.
- Quality (coverage) is unchanged: strikes covered out of 21, times freshness.
- The old rule's number is logged beside the new one on every tick (`oi_proxy_value` and `oi_value`), so the two can be compared on recorded days.

| # | Before | After | What would disprove it |
|---|---|---|---|
| 4.1 No look-ahead | A poll stored only OI. Premiums were read later. | Each accepted poll freezes the quotes, IV, volume and futures price at the publication where it was first seen. If that is more than 5 s after the receipt, the poll gets no premium. | A live poll whose frozen quote differs materially from the quote at the true receipt instant. |
| 4.2 Per-contract table | A net number and a sentence. | For each contract: OI change, OI change %, signed premium change (and whether it went through the prior ask or bid), IV change net of the futures move, volume, which of the four classes it is, covering checks out of 4, and how it was counted. | — |
| 4.3 Covering versus conflict | Not separated. | "Plausible covering" needs three of four: OI down, bid through the prior ask, residual IV up, futures at least 5 points against the writer — with premium up. "Conflict" is OI down with premium or residual IV down. | Recorded days where the changes set aside predict direction as well as the confirmed ones. |
| 4.4 Counted once | The research panel's field-OI "distress" list was a second, separate reading. | The table's Counted column adds up to the score exactly (strikes without a premium are summed into two "Other strikes" rows). The research rows are marked display-only and say the poll change is scored once in this row. | The Counted column not reproducing the score on a live tick. |
| 4.5 Poll ages | One age. | Both polls' ages and the spacing between them, as a badge and in the record. | — |

### Marks, idea 4

| Ask (181 §7) | Implemented | Observed live | Visible | Demonstrated outcome |
|---|---|---|---|---|
| Build-up or unwinding with signed premium response per strike | Yes, for ATM ±2 only | No | Yes — Open interest drill-down | No |
| IV change after moneyness | Yes, ATM ±2 only | No | Yes | No |
| Futures displacement | Yes | No | Yes | No |
| Volume | Partly — cumulative volume of the ten quoted contracts only | No | Yes | No |
| Age of both polls | Yes | No | Yes | No |
| Separate plausible covering from conflicting evidence | Yes | No | Yes | No |
| Attribute open interest once | Yes | No | Yes | No |
| Quote response qualifies without awarding queue evidence twice | Yes | No | Yes | No |

### Not done, idea 4

- **Premium, IV and volume exist for only 10 of up to 42 contracts** (ATM ±2). The published chain carries OI only for the rest, so they stay at half weight. Coverage still reads up to 12 points even when everything is half weight; only the value shrinks. That is a real weakness: coverage overstates how well the row is confirmed.
- **Receipt times, not exchange times.** The engine does not publish exchange timestamps for the chain.
- **Points still come from one interval between two polls.** The previous interval's lean is shown, not scored. The 3/5/15/30/60-minute windows are labelled "display only, no points".
- Per-strike weights mean a shift of OI between a confirmed and an unconfirmed strike no longer nets out exactly.
- Thresholds (premium "moved" beyond a quarter of the two spreads plus 0.05; OI "flat" under 0.1 %; the 5-point futures move; the 5 s lag) are fixed design constants, **not calibrated**.

---

## 7. Idea 6 — seller pressure and possible covering

Files: `apex/static/insight-flows.js` — `pressure()`, `legCost()`, `story()` (new), two lines in `prepare()`; `apex/static/insight-research.js` — `scenarios()`, `costContext()` (new). Test: `tests/ideas182_writers.cjs`.

**The 22 December starting point:** numeric on 247 of 283 held publications; 6.9823 of 8 points. This was already the best-covered row. Not re-measured.

### The scoring rule changed. Old and new

- **Old:** wing IV change relative to ATM, always corrected as if the smile travels with the futures.
- **New:** computed twice — once with the smile travelling with the futures, once with it fixed on the strike. If the two agree in sign, the **smaller** is used. If they disagree, the value is 0 with a badge "Wing IV direction withheld". When the futures have not moved the two are identical and the result equals the old one. This addresses the "ATM noise" criticism: a move that only exists under one assumption about the smile earns nothing.
- Quality and the 8-point budget are unchanged.

### The seller story is display only. It earns no points

| # | Before | After |
|---|---|---|
| 6.1 Which hypothetical exposures are stressed | Only in the research panel, as projections. | Twelve seller templates are marked on **observed** quotes over the last 60 s (short legs at the ask, long legs at the bid). A template is "Stressed" when its loss exceeds its own legs' spreads. A table lists each, its ₹ per unit, and which legs contradict it. |
| 6.2 Chronology | None. | Checkpoints at 45, 30 and 15 s ago plus now. On a rise, calls should turn dearer from the lowest strike up; on a fall, puts from the highest strike down. A farther strike stressed before a nearer one is "out of order". A missing checkpoint leaves the onset unknown; nothing is filled forward. |
| 6.3 The words "Possible forced covering" | Could appear from one condition. | Appear only when **all seven** checks pass: (1) a futures move of 5+ points; (2) a stressed short leg on that side; (3) stress in strike order; (4) offers lifted through the old ask; (5) residual IV up; (6) matched-strike OI down, counted only if the newer poll arrived inside the window; (7) stress held 15 s. Otherwise the badge reads "Covering not shown · n of 7 checks", with "Against" and "Not known" badges. |
| 6.4 Seller identity | — | No text names a seller, a position or fear. A test asserts it. |
| 6.5 When no ranking is available | Blank. | The research data now carries the reason and the cost-to-target for each contract without needing a grade. Both are drawn in the Room research panel (`session-panel.js` `Room()`); the per-contract open-interest reading is drawn in the Risk panel. |

### Marks, idea 6

| Ask (181 §7) | Implemented | Observed live | Visible | Demonstrated outcome |
|---|---|---|---|---|
| Which hypothetical short exposures are stressed, and which legs contradict | Yes | No | Yes — Seller pressure drill-down | No |
| Coherent chronology before "possible forced covering" | Yes | No | Yes | No |
| Matched OI, residual IV, lifting offers, persistence and spot confirmation | Yes, except offer **widening** (only "lifted through the old ask" is tested); "spot" is the futures midpoint, not the index | No | Yes | No |
| ATM noise and common events not counted twice | Yes — the story earns nothing; IV needs both smile rules to agree | No | Yes | No |
| Ranking unavailable: say why, show cost-to-target | Yes | No | Yes — Room panel | No |
| Never claim seller identity or fear | Yes | No | Yes | No |

### Not done, idea 6

- The seven-check state will be rare. Whether it precedes continuation more often than a plain 5-point futures move is **untested**; that is the comparison that would disprove its usefulness.
- 15-second granularity; a faster squeeze is seen late.
- The both-rules agreement is conservative: it discards a real skew move that happens to look like a futures move.
- No IV in the observer's research rows, so the research "writers" list has four checks without IV.
- `termView`, `termChanges`, `validOI`, `pairOI`, `greek`, `move`, `required` in the research module are unchanged.
---

## 8. Idea 2 — the fifty Nifty stocks

File: `apex/static/insight-stocks.js` — `endpoint()`, `series()`, `universe()`, `stocks()`, `within()`, `snapshot()`, `before()`, `sample()`, `step()`, `usual()`, `scale()`, `leadership()`, `gaps()`, `facts()`. Test: `tests/ideas182_stocks.cjs` (11 cases). No Python changed; no subscription added to any connection. Evidence date: 23 December, constructed publications only.

**The 22 December starting point:** best held reading 17 of 50 names at 66.34 % of weight; mean 7.3893 of 20 points; the separate cash sampler never saw all 50 fresh; on 667 of 1,191 reads the stock file was older than 3.5 s. What the new code would have shown that day is **unknown**.

### Three scoring-input rules changed. Old and new

| # | Old | New | Why | What would disprove it |
|---|---|---|---|---|
| 2.1 Reconnect | Any change of the candle stream voided every return. Any main-feed reconnect, gap or blackout wiped all 15 minutes of history. | A candle pairs with an earlier candle of the same name and weight date across a new candle connection, and candle history survives a main-feed reconnect or blackout. **Still refused:** pairing a candle with a primary quote in either direction; a primary quote across a main-feed reconnect; a stream that reappears behind a later one. Only a new day, a mode change or a backwards clock wipes history. | This is document 181's "trace why reconnect voids usable history". The old rule threw away prices that were correctly stamped. | A live reconnect where the first candles of the new connection carry a wrong second or a replayed price. |
| 2.2 Freshness | A stock price had to be under 5 s old; a stock file older than 3.5 s discarded every candle in it. | 10 s, judged on each price's own exchange or trade stamp. The file's age is now only a status. Spot and futures keep 5 s. | The path alone (1 s candle, up to 1.3 s write, 1 s poll, one publication) uses about 4 s, so 5 s left under one quiet second. This is reasoned from the path, **not fitted** to 22 December. | Live ages sitting at the 10 s limit for most names. |
| 2.3 Per-stock scale | One cap for every stock: 0.10 %, 0.20 %, 0.316 % for the three intervals. | A full vote is twice the stock's own usual one-minute move (root mean square of up to 20 earlier one-minute returns), times √minutes. Only minutes that ended before the judged interval began are used. Floor 0.05 %. Until five earlier minutes exist the old 0.10 % is used, so the caps are identical to before. | The uniform cap treated a quiet bank and a volatile metal alike. | If the scaled reading still tracks the future's one-minute move as closely as the old one, the "index momentum under another name" criticism is not cured. |

The value formula (`100 × (support − opposition) / covered`), the 60/25/15 split across intervals and the quality formula (`min(1, covered weight / 100)`) are unchanged.

**Existing test expectations were changed on purpose** for 2.1 and 2.2 — `tests/anchors171.cjs` (4.99 s → 9.99 s) and `tests/anchor_integrity_169.cjs` (ages; a stream change now keeps all 50 names where it used to keep one interval for 49; a main-feed reconnect now gives 49/50 where it gave nothing). Two research checks outside the suite (`research/design157/live_coverage.cjs`, `live_stocks.cjs`) were updated the same way. ChatGPT wrote those expectations; they pinned the behaviour document 181 asked to be fixed. If the old behaviour was intended, this is the place to object.

### Shown, not scored

- **Leadership against the Nifty future:** last-minute weighted return of the top ten names (and of all listed names) minus the future's return over the same two publications, judged against the usual size of that gap in up to 20 earlier minutes: "In step", "Leads" or "Lags". It needs half the basket weight matched and five earlier minutes; otherwise it says what is missing.
- **Drill-down:** how many names are mapped, fresh, matched and scored; weight covered for each interval; missing weight by sector; a top-12 heavyweights table (weight, one-minute move, usual move, move ÷ usual, points for and against, source, age); the price source for all 50 names; and what the reading would be if all unseen weight went one way, with "sign could flip" when it could.

### Marks, idea 2

| Ask (181 §7) | Implemented | Observed live | Visible | Demonstrated outcome |
|---|---|---|---|---|
| Record mapped, fresh, matched and scored names | Yes | No | Yes | No |
| Live weight by horizon | Yes | No | Yes | No |
| Missing weight by sector | Yes | No | Yes | No |
| Selected source per symbol | Yes | No | Yes | No |
| Trace why reconnect voids usable history | Yes for candles; primary quotes are still dropped on a main-feed reconnect, by choice | No | Yes | No |
| Leadership against Nifty futures using common timestamps, lagged volatility and a fair baseline | **Partly** — a same-minute gap against its own earlier size. It is not a test of whether stocks move first. | No | Yes | No |
| Do not add 32 subscriptions to the primary connection | Yes — none added | — | — | — |
| Marginal support or opposition of each heavyweight | Yes | No | Yes | No |
| Missing-weight uncertainty | Yes | No | Yes | No |

### Not done, idea 2

- **Sustained 45–50 name coverage is not shown.** Three causes of lost names were removed. Only a live session can say how many remain.
- The separate stock process still rejects a candle that took over 5 s to arrive (`MAX_AGE = 5.0` in `apex/breadth_live.py`). Not changed.
- True lead–lag (do stocks move before the future), three- and five-minute gaps, and "top five against the rest" are not built.
- Leadership does not feed the score. The stock score is still momentum, now scaled per stock. Whether it still duplicates the futures is unmeasured.
- Stock-level AVWAP, sector rotation and residual momentum are not built: no per-stock volume or history reaches the page.
- The engine's older 14-name basket (`apex/universe.py`) and the dated 50-name roster are still two separate weight tables.
- "Twice the usual move" is a principle, not a measured optimum. A page reload restarts the warm-up (own scale returns after about 7, 11 and 21 minutes for the three intervals).
- Cost: one call went from 0.21 ms to 0.48 ms in the page and the observer (not in the engine).
---

## 9. Idea 3 — queue change and full-quantity execution

Files: `apex/static/insight-flows.js` — `judge()` (new; `response()` kept as a wrapper), `observe()`, `prepare()`, `queueFacts()` (new), `orderFlow()`; `apex/static/insight-research.js` — `walk()`, `proceeds()`, `bidLadder()`, `exitView()`, `impact()`, `models()` (new), `bookEvents()` (rewritten), `micro()`; `apex/static/session-panel.js` — `Queue()`; `apex/static/insight-model.js` — `dials()`. Tests: `tests/ideas182_queue.cjs` (39 cases), `tests/ideas182_panels.cjs` (4 cases). Evidence date: 23 December, constructed publications only.

**The 22 December starting point:** numeric on 250 of 283 held publications; 22.1437 of 30 points; but the full-quantity bid test passed on only 68 of 283. Not re-measured.

### The scoring rule changed. Old and new

- **Old:** points whenever traded volume grew and the bid and midpoint moved with the change in queue imbalance. The engine's signed prints (`agg_b`, `agg_s`) and its queue classes (`cls_*`) were not used.
- **New:** each ten-second observation is given a class first, and only two classes earn a response:
  - `aggression` — price followed **and** the engine's buy/sell print rates agree with the direction: earns points.
  - `unverified` — price followed, signed prints not on the row: the **old rule exactly**, labelled as unverified.
  - `withdrawal` — price followed, but the engine classes the shrinking side as pulled: **0 points**.
  - `absorption` — one-sided prints at least half of the total, volume at least half the opposing top size, price held: shown, **0 points**.
  - `quiet` — no trade: a valid zero, distinct from `unknown` (traded quantity unavailable).
  - `build` — size grew by half or more with no trade: shown, 0 points.
- **Effect:** the change can only turn a non-zero response into zero, never the reverse, and only when the engine's fields are present on the row. Quality is unchanged in every case.
- **The counterexample from my own audit** (asks pulled, bid ticks up, one sell prints): old rule about +35; new rule 0, class `withdrawal`. It is a test case.

### The grade's size test is deliberately unchanged

A score still needs the **top bid alone** to cover the full quantity. A sweep of the visible bids does **not** satisfy it. What is new is that the sweep is computed and shown beside it:

| # | Before | After |
|---|---|---|
| 3.1 Full-quantity exit | Top-bid size only. The sweep price existed only inside the entry-pricing routine, which returns nothing when the book is thin. | Top bid only versus a sweep of up to five visible levels, each with units, average price, gross, modelled sell charges, net, and units left unfilled; and what is given up against the top price. Verdict: top bid takes all / visible bids take all / visible bids fall short / not known. Shown in the Queue change drill-down, in the Queue research panel (including a held strike outside the ATM band), and in the Exit badge under the main reading ("top bid 260 of 1,040 · visible bids take all near ₹99.44"). |
| 3.2 Price levels tracked | Only the best price; any change of best price dropped the event; a refill inherited the earlier event's volume flag. | Every displayed price on both sides is followed for 15 s whatever the best price does. One event per price. Classes: aggression, absorption, replenishment (judged on its own interval; it does not inherit a volume flag), withdrawal, repriced (similar size left one price and appeared at another — one event, not two), build, unknown. Each has size relative to the average visible level, confidence, age and state (resting / gone / traded through / out of view). Prices scrolling in or out of the five levels are not events. |
| 3.3 Strongest current event | Not shown. | A badge: class, size against local depth, age, confidence. |
| 3.4 Six execution models | Roll and a Kyle-style slope only. | A table of six with status, value, sample count, what is needed and the evidence. Roll spread; Kyle slope on trade price and, new, on midpoint change (immune to bid-ask bounce), with R²; square-root impact as a stated what-if with the coefficient **assumed** (Y = 1) and the observed ladder cost beside it; Almgren–Chriss "Not applicable"; Avellaneda–Stoikov and Glosten–Milgrom "Not identifiable", each saying what data would be needed. **No model earns points.** |

**Where I did not follow my own audit:** my audit argued the size test should accept a sweep. I left the grade's rule alone because changing it changes which readings can be graded, and that deserves the owner's decision with live numbers, not an overnight edit. The switch is in one place: `flow.exitVerdict` is already carried into the model.

### Marks, idea 3

| Ask (181 §7) | Implemented | Observed live | Visible | Demonstrated outcome |
|---|---|---|---|---|
| Track absolute price levels through repricing | Yes | No | Yes | No |
| Reconcile depth change with signed prints and volume before calling an event a fill | Yes, within the data limits below | No | Yes | No |
| Separate aggression, absorption, replenishment, withdrawal and unknown | Yes | No | Yes | No |
| A rising bid alone is not buying; a stationary price with heavy buying is informative | Yes | No | Yes | No |
| Full feasible bid proceeds separately from top-quote quantity | Yes | No | Yes | No |
| Strongest current event with size against local depth, age and confidence | Yes | No | Yes | No |
| Suppress duplicate descriptions; keep raw measures in drill-down | Yes | No | Yes | No |
| Six mathematical models: applicability and evidence, no arbitrary points | Yes | No | Yes — Queue research panel | No |

### Not done, idea 3

- **The engine's exact ten-second signed volume is not published.** The page uses `agg_b` / `agg_s`, which are averaged rates with a ten-second half-life, so an older print can still dominate. The futures book carries classes but **no** signed prints, so the futures leg (25 % of this row) stays `unverified` — that is, on the old rule.
- Signed prints exist only for the ten quoted contracts. Elsewhere a volume-explained loss is `unknown` unless the price was crossed.
- Volume is the contract's cumulative total, never per level.
- Only five levels are visible. "Falls short" means not enough **visible**.
- The 60/40 and 40/35/25 coefficients and the ten-second window are unchanged and untested.
- The square-root coefficient is not calibrated (it needs this account's fills against arrival prices). The rupee figure is a sensitivity and will look large whenever the order is a big share of volume.
- No iceberg detection; no Bank Nifty or stock-future ladders.
- The flow row is replaced by the model when the held strike is outside ATM ±100 or the mark is stale, so the drill-down tables do not appear there; only the research panel covers the off-band case.
- No check against a recorded live publication: no raw state with ladders and signed prints is saved anywhere in the repository.
---

## 10. Idea 1 — AVWAP

Files: `apex/option_swings.py` — `prominent()`, `_Day` (new), `OptionSwings.remember/interrupt/restart/closing`, `view()`; `apex/dashboard_anchors.py` — `swings()` (rewritten), `session_swings()`, `extreme()` (new), `observations(wide=)`, `Anchors.__init__/view/sample`; `apex/static/insight-levels.js` — `timingWindow()`, `basket()`, `optionSwings()`, `extra()`. Tests: `tests/ideas182_avwap.cjs` (14 checks), `tests/test_ideas182_avwap_producer.py` (14 tests). Evidence date: 23 December, constructed data only. These two Python files run in the **separate stock/anchors process**, not in the trading engine.

**The 22 December starting point:** numeric on 99 of 283 held publications; 2.3498 of 15 points. Not re-measured.

**How it is built, and why it matters for criticism.** The original 45-bar tracker and everything it publishes are unchanged, so every older producer test passes unmodified. A second, per-contract day history is published beside it (`anchors.swings.days`). When a packet carries it, the page uses **only** the new rule; a packet without it still uses the old one. The drill-down record says which rule produced the reading (`rule: rolling21` or `clock45`).

### The rules changed. Old and new

| # | Fault (documents 179 / 181) | Old | New | What would disprove it |
|---|---|---|---|---|
| 1.1 | Swing ranking favours the newest wiggle | Strength divided by (1 + age/15) for options, (1 + age/30) for futures; options looked at 45 bars, futures 90. | Two-shoulder pivots ranked by **prominence** (how far price had to travel before a more extreme bar) divided by the median one-minute range, with **no age term**, over every completed minute of the session. The right-hand side uses only what has already printed, so a fresh wiggle ranks low until price really leaves. Floor: importance ≥ 2.0. One most prominent high and one low per contract. | The owner marks swings on a real chart and the published high and low are not among them. |
| 1.2 | Swing AVWAP computed from two rounded averages | `Δ(avg × qty) / Δqty` whatever the volume since the pivot. | The rounding error is bounded first. If it is within 0.05 the exchange turnover is used. Otherwise, if every minute since the pivot is unbroken, the line is the sum of price × volume at each look. Otherwise the exchange figure is published **with its error**, and a price within that error of the line is treated as "at" it — no direction. A line outside the traded range since the pivot is rejected. | A broker VWAP from the same pivot differing from the published line by more than a tick. |
| 1.3 | The 15/5/1 sequence is too strict | Clock-aligned 15-minute blocks, then an aligned 5-minute, then 1 minute: 21 to 35 uninterrupted minutes. One missed second dropped every contract; a contract with no trade for 5 s was dropped. | Completed one-minute candles only. The opposing premium's whole range under its previous-session line for 15 minutes in a row and still under it now; then any 5 completed minutes in a row that begin above a line, touch it and close above it and higher, with traded volume; then the next minute holds above and closes higher. **Always 21 minutes.** A minute is complete with 45 of 60 looks and no gap over 5 s; anything longer is a hole no test crosses. A reconnect keeps completed minutes and restarts continuity. A quiet contract (fresh quote, last trade within 60 s) stays in the candles as flat seconds. The page also reports whether a real chart candle lies inside the run, but does not require it. | A live day where the run still rarely reaches 21 minutes for the eight contracts. |
| 1.4 | Highs and lows inside a second are invisible | Last price once a second only. | When the exchange's day high or low moves between two looks, that trade enters the candle. **Every other wick inside a second is still invisible**, and the table says so. | — |
| 1.5 | Time decay tilts the reading | On expiry day only, a previous-session line was dropped when both mirrored premiums were below it. | On any day, an earlier-session line is left out for both mirrored legs when both sit on the same side of it. If the buy leg has itself been under its previous-session line for 15 minutes while the sell leg has, the pair is marked "decay, not direction" and scores 0. | — |
| 1.6 | A held strike outside the eight has no confirmation | "Its confirmation is unavailable." | Its own pair (held strike and its mirror) is read from the same packet, with its own result and reason and two table rows. **It adds no points.** | — |
| 1.7 | Two earlier sessions | Not built for swings. | Futures: each earlier session's most prominent high and low, carried to now. Options: the observer now saves each premium's swing sums at the close and carries them forward — **display only, not scored, and empty until the first close recorded by this build.** | — |

**A disclosed loosening.** Rule 1.3 is easier to satisfy than chart candles: a failed five-minute window can be followed by another one minute later. It was chosen because the old rule made the reading unavailable for most of the day, not because it has been shown to be better. The call rule is the owner's; the put rule is its mirror and is labelled on screen as a design choice.

**One side effect outside this row.** For a held strike outside the eight, `anchor.confirmation` can now be +1 or −1. `insight-model.js` uses that field to mark a reading "counter" (the AVWAP confirmation opposes the balance), which withholds a direction grade. So 1.6 adds no points but **can** withhold a grade it could not withhold before.

### Shown to the owner

The AVWAP drill-down: a matrix of futures plus eight contracts (price, today's line, previous day, two back, swing high and low with pivot time, importance, how the swing line was computed, 15·5·1 progress, and a flag or the exact reason a strike is missing); a "Setup by pair" table; badges for setup seen / opposite seen / invalidated / decay / conflict between futures and options.

### Marks, idea 1

| Ask (181 §7) | Implemented | Observed live | Visible | Demonstrated outcome |
|---|---|---|---|---|
| Futures swing anchors, today and two prior sessions | Yes | No | Yes | No |
| Each premium's own significant swings, today | Yes | No | Yes | No |
| Each premium's own swings, two prior sessions | Yes, display only; **empty today** | No | Only once a close has been recorded | No |
| Eight contracts plus the held contract; 100-point ITM reference kept | Yes | No | Yes | No |
| The owner's call setup (15-minute put under yesterday's anchor, 5-minute bounce, 1-minute follow) | Yes, on rolling completed minutes | No | Yes | No |
| Show conflict and an invalidated setup | Yes | No | Yes | No |
| Mirrored put logic labelled a design choice | Yes | No | Yes | No |
| Reason for every missing strike; no future pivot; no invented candle | Yes | No | Yes | No |
| Investigate live missed seconds, ATM remaps and rolls per contract | **No** — only the counters that would let a live day be read were added | — | — | — |
| Compare with the owner's marked swing examples | **No** — none exist in the repository | — | — | — |

### Not done, idea 1

- **I cannot say the new rule would have produced a reading on 22 December.** A rough look at that afternoon's saved look-counts was inconclusive: one column's longest run of fully sampled minutes was 13, and three columns averaged 5 to 21 looks a minute.
- Premium swings for the two earlier sessions cannot be shown today. No per-minute option history for earlier days reaches the producer. I did not read the broker history database for it.
- After a futures roll the earlier-session futures lines are still dropped.
- The precision of the exchange's running average is unconfirmed. "Sampled" lines price each second's volume at that second's last price.
- The floor of 2.0, one high and one low per contract, 45 of 60 looks and the 5 s gap are choices, not measurements.
- The eight votes are still not independent (calls and puts mirror each other). Not addressed.
- No theta or IV model was added; only the common-mode part of decay is handled.
- `apex/breadth_live.py` discards the sampler object after any sampler exception, which now also discards the day's candle history. Not changed.
- Producer cost on a generated 370-minute day with 70 contracts: mean 2.4 ms per one-second update, worst about 50 ms. Generated data on this laptop, **not a live measurement**. The published packet grows by roughly 35 KB.
- `tests/dashboard_169.cjs`: four expected sentences in the two `timingWindow` tests were changed on purpose to state the 21-minute rule (for example "31 uninterrupted" at 15:01 became "21 uninterrupted … 14:40 to 14:55 … 15:00 … 15:01").

---

## 11. Integration, tests and what was run

Evidence date for everything below: 23 December 2026, between about 01:00 and 02:00 IST, engine not running.

| Check | Result |
|---|---|
| Full Python suite, `py -3.13 -m pytest tests` | **1,460 passed, 0 failed**, 8 skipped, 1 expected failure, 3 unexpected passes |
| Parity, `research/summit16dec/parity.py` | **ALL MATCH** |
| Node page tests, all 17 files in `tests/*.cjs` | All pass, run together after the last edit |
| New: `ideas182_avwap.cjs` 14 · `ideas182_stocks.cjs` 11 · `ideas182_queue.cjs` 39 · `ideas182_writers.cjs` 24 · `ideas182_levels.cjs` 15 · `ideas182_model.cjs` 8 · `ideas182_panels.cjs` 4 · `test_ideas182_avwap_producer.py` 14 | All pass |
| Syntax check of every page script and the observer script | Pass |
| `app.js` and `index.html` Windows line endings | Intact (3,111 / 363 lines, all CRLF) |
| New static files needing registration | None — every change is in a file already on the asset list |
| Whole-engine true-fill test | Passes inside the suite |

**Research checks outside the suite that now fail.** `research/design157/` holds ChatGPT's whole-pipeline checks. They are not run by pytest. Five fail after this work:

| Check | Failure | My reading |
|---|---|---|
| `live_flows.cjs`, `live_scores.cjs` | 9.97 against an expected 19.74 | Idea 4's half weight for an OI change with no premium: `100·tanh(0.1)` against `100·tanh(0.2)`. Intended. |
| `live_model.cjs` | Coverage 81.3602 against 81.3632 | Idea 5: reliability now fades slightly with the age of the hold. Intended. |
| `live_levels.cjs` line 100 | A value where `null` was expected after one stale futures look | Idea 5.6: the dated record now survives a gap. Intended. |
| `live_flow_repairs_169.cjs` line 157, `live_session.cjs` line 102 | A defence count of 0 against 1; an order-count change of 5 against −8 | Both read the rewritten `bookEvents()`. Events are now per price, so "the" event of a book and its counts differ. **I did not verify line by line that each old expectation is wrong.** This is the weakest point of the integration and the first place to look for a real regression. |

`live_ui.cjs` needs Playwright, which is not installed; it was not run. I did not edit these five files to make them pass.

**What was not run at all:** the dashboard in a browser against a running engine; a live session; a replay (forbidden before 24 December 16:00 and without the owner's word); any measurement of engine step time (the engine code changed only in the fill-reason and publish fields of section 2).

---

## 12. The nine earlier test failures (document 181 section 2 asked for them)

Fixed on the owner's "Fix them" before this task. None was a fault in the trading code.

| Count | Tests | Cause | Fix |
|---|---|---|---|
| 3 | `test_ui_layout.py::test_static_files_keep_crlf`, `test_v2_upgrades_26nov.py::test_app_js_crlf_and_node_ui_behavior`, and one more line-ending-dependent test I can no longer name with certainty | `app.js` and `index.html` had been saved without Windows line endings | Files converted back; no content changed |
| 1 | `test_ui_layout.py::test_index_has_the_lab_containers` | The page no longer hides a failed load of `held.js`, which is now a required file | Test updated to the new rule |
| 1 | `test_install.py::test_install_dashboard_assets` | The installer now also reports required files that are unlinked, absent or empty | Test updated; it now checks the clean case too |
| 1 | `test_v2_upgrades_26nov.py::test_conviction_no_false_armed_claims_and_honest_plans` | Label renamed from "BREAKEVEN LOCKED" to "BREAKEVEN TRIGGER" | Test updated |
| 2 | `test_forecast_clock.py::test_uncovered_year_and_bad_inputs_give_no_clock`, `test_forecast_pricing.py::test_no_clock_gives_no_decay_rate_and_says_why` | The tests assumed 2027 had no holiday calendar; a partial one was added on 22 December | Tests now use 2028 |
| 1 | `test_readiness_166.py::test_chain_pairing_and_times` | Compared today's real date with a fixed 22 December expiry, so it began failing on the 23rd | Test uses an expiry that is never in the past |

For the eight test edits I took the current code as the intended behaviour. That is an assumption, stated to the owner at the time.

---

## 13. Everything not done, in one place

1. **Nothing has run live.** Every "observed live" mark in this document is No.
2. **Nothing is shown to improve a trade.** No held trade has been traced end to end on this build. No comparison of the added information against simpler baselines was made (document 181 asked for it under idea 7).
3. **The 22 December coverage table in document 181 has not been re-measured.** Whether the six readings are now numeric together more often than 16 of 283 held seconds is unknown.
4. **No replay**, by instruction.
5. **Scoring rules changed in five rows without live validation:** stocks (freshness, reconnect, per-stock scale), queue change (signed prints and pulled sides), open interest (premium weighting), support and resistance (failures, memory, reliability), seller pressure (both smile rules), AVWAP (ranking, rolling sequence). Each old and new rule is stated above. The grade arithmetic and all six budgets are unchanged.
6. **Thresholds are design constants, not fitted values**, throughout. I list them in each section so they can be challenged.
7. **Engine data the page still lacks:** exact ten-second signed volume; signed prints for futures; prior-session high and low; premium, IV and volume beyond ATM ±2; exchange timestamps for the chain; a separate bid/ask receipt time on quotes.
8. **Carried-quote age in the fill fallback** (document 181 §2): recorded, not fixed.
9. **Stage records** carry no sequence number or build stamp of their own, and no per-peer intent or refusal (section 4).
10. **Five research checks outside the suite fail**; two of them I have not fully explained (section 11).
11. **Existing test expectations were changed** in `tests/anchors171.cjs`, `tests/anchor_integrity_169.cjs`, `tests/dashboard_169.cjs`, `tests/test_wp4.py`, and in two research checks. Each change is listed in its section.
12. **Page memory.** Support/resistance levels, the stocks' per-name volatility and the queue's tracked levels live in the page or observer and restart on a reload.
13. **Not committed.** The engine has not been restarted, so none of this is running.
14. **The on-page "How the score works" text was not rewritten.** Its older paragraphs still describe the previous rules for AVWAP, stocks, queue change, open interest, price reactions and wing IV. I added one paragraph that lists the 23 December changes and says it overrides the sentences above it (`apex/static/index.html`, `#insMethod`). A full rewrite is owed.
15. **Smaller edits not described elsewhere:** `apex/static/insights.css` (styles for the badges, fact tables and stage line); `apex/static/dashboard-health.js` (the on-screen proof check follows the new thin-evidence wording); the page build header in `session-panel.js` still reads `171.1`, so the Dashboard status line will not show that the build changed.
16. **I did not read every line the six workers wrote.** I ran their tests, all tests together, and the full suite; I spot-checked formulas and the shared fields. A fault that no test exercises could be present.

## 14. How this was built, for the critic

Ideas 1 to 6 were each built by a separate worker with a written brief (the document-181 text for that idea, the 22 December figures, the owner's rules, and a list of functions it alone could edit). I wrote the shared drill-down slot, idea 7, the accounting items and the panel rendering, and then: read each report, ran each worker's tests myself, ran all Node tests together after every integration step, wrote a render test for the research panels, and ran the full suite and parity once at the end. I did **not** re-derive every formula in the workers' code line by line. Where a worker made a judgement call I have repeated it here as a choice rather than a finding.

The most useful attacks, in my own estimate:

- The rolling 21-minute AVWAP sequence is a loosening (1.3). Is it still the owner's setup?
- Zeroing a contradicted OI change instead of flipping it (section 6). Is half weight for "no premium" defensible when it applies to 32 of 42 contracts?
- Stocks at 10 s freshness (2.2). Is a ten-second-old price still the same minute?
- `bookEvents()` was rewritten and two older checks of it now fail (section 11).
- The size test for a grade is still the top bid alone (section 9). My own audit argued otherwise.

---

## Errata, added 23 December after document 183

Document 183 found errors in this document. They are accepted. The text above is left as written; the corrections are here and in [document 184](184_RESPONSE_TO_DOC183_FINDINGS_FIXES_AND_EVIDENCE_23DEC.md).

- **Held-call factor means (lines 130, 176, 224, 266, 315, 373) are wrong.** Correct means over the 283 readings: AVWAP 1.8445, stocks 7.4338, queue 26.4435, OI 4.8915, S/R 0.0146 (4.125 was a total, not a mean), sellers 6.8763.
- **Full-bid count: 138, not 68.**
- **Six older research checks were failing, not five.** All six now pass.
- **The unnamed ninth earlier failure** was `test_tradecard_13dec.py::test_wiring_is_display_only`.
- **"Logged on every tick" (line 187) is wrong.** Votes are written every second while a position is held and every fifth second while flat.
- **§8.2.1 (stock history survives a reconnect)** was true only inside the stock module; the shared calculator wiped it. Fixed in document 184, C-01.
- **§13, "discards the sampler object… not changed"** is out of date: a sampler error now keeps the day's candle history.
- **The AVWAP rule, OI value rule, covering statement, "reliability" and "leadership" wording** described above were changed again; document 184 has each.
