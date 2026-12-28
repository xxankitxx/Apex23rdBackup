# docsA: docs 198 to 203, read from the documents alone

Read in full: 198, 199, 200, 201, 202, and the three 203 files. Code was not audited. One outside fact checked: commit 5ffc5ba is not an object in this repository.

## Worst first
1. A release went to GitHub. 203_PARALLEL_REPLAY_PLAN: "[Released code](https://github.com/xxankitxx/ApexOptionsLatest/commit/5ffc5bab...)". 201 and 202 mention a "fresh clone" and an "isolated clone". No document in this group says who allowed it, or whether secrets went with it. The commit is not in this repository.
2. The evidence grade rule was replaced on the page (201). Same two days of readings: 0 strong grades before, 833 after. 831 of the 833 still had the AVWAP setup pending.
3. A switch that was OFF was turned ON (199): the level-history repair. It can move the support/resistance reading, which is an input to the total. So the words TAKE / HOLD can differ although their limits are unchanged.
4. An eight-hour, 46-date replay was started on 26 Dec at 14:00 (203). 202 calls engine studies "newly authorised"; the owner's words are not quoted.
5. AVWAP confirmation inputs changed in two Python files (202), with no timing measurement.

## Changes
| Doc | What | Files named | Live buys/sells | State |
|---|---|---|---|---|
| 198 | None, audit only | docs/198_evidence | No | - |
| 199 | Daily high/low of the S/R score | insight-extremes.js, session_evidence.cjs, insights.js | No, by the document | On |
| 199 | Direction range, four answers, evidence at purchase | insight-model.js, insight-levels.js, insights.js | No, by the document | On |
| 199 | Level-history repair; prints up to 2 s late kept | insight-levels.js | No, by the document; can move the total | Turned ON |
| 199 | Longer journal rows | session_evidence.cjs | No | On |
| 200 | None, recalculation only | docs/200_evidence | No | - |
| 201 | Version 2 evidence grade; old rule kept as strictGrade | insight-model.js, insights.js, session_evidence.cjs, session-panel.js | No, by the document | On |
| 201 | Clock warning, stalled-record notice, quote timing fields | not named exactly | No | On |
| 202 | Second AVWAP reference line; no-volume minute fails; tie handling | option_swings.py | No, by the document; dashboard only | On |
| 202 | Unrounded AVWAP at a displayed tie | dashboard_anchors.py, insight-levels.js | Same | On |
| 202 | Exact pair and stage text; comparison needs own-side approval | insight-model.js, insights.js, insight-research.js | Same | On |
| 202 | proof.avwap on every reading | session_evidence.cjs | No | On |
| 203 | Research copy, worker and driver; fixes backdated there only | research/audits/doc203, data/replay/batch/doc203 | No, by the document | Research |

None of these changes has a stated start date. They apply when the program is next started.

## Before today's session
- Mains power connected, Windows clock synchronised (201).
- Node.js 20+ on PATH, own Breeze login (201). A real login and live data were not tested on a second computer.
- Watch the new clock warning.

## Unfinished or unproven
- No live session has been seen with any of this.
- How many new AVWAP confirmations the changed producer gives is unknown (202).
- 198 asked for validation on later, untouched days before a new rule. 201 changed the grade the same day.
- 24 Dec records are partial: 12:33 to 12:50 lost, and no S/R reading afterwards.
- 17, 18 and 20 Oct have no market packets; 19 Oct has a known defect.
- 203 holds plans only. Results must be in a later document.
- scikit-learn: saved model 1.9.1, setup installs 1.10.0. Said to be inactive.

## Doubtful claims
- "specified before computing these counts" (201): 198 and 200 had already studied the same 76,258 readings.
- "Well supported" 566 times (201): neighbouring readings; 130 of 186 held ones come from one trade.
- "The engine does not consume these dashboard labels" (202): true of labels, but the Python producer changed too. Check where it runs.
- Observer cost "approximately unchanged" (199): made-up data, second run after tuning; median rose 0.105 ms. The later 201 and 202 fields were not measured.
- Browser checks used made-up data, not the running page.
- 203 results: today's fixes backdated to old days, and follow-ups chosen after seeing 20 dates, then the 46-date scan. Hindsight. The documents say so themselves.
