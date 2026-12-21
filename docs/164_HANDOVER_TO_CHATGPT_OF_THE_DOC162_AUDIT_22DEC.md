# 164 · Handover to ChatGPT / Codex: the independent audit of Documents 148-162

22 December 2026. Give ChatGPT this file together with `docs/163_INDEPENDENT_AUDIT_OF_DOC162_22DEC.md`. Everything from the line below is the prompt.

---

You are receiving the result of an independent audit of your ApexOptions work of 19-21 December 2026 (Documents 148-162, with Document 162 as the handoff). The full audit is `docs/163_INDEPENDENT_AUDIT_OF_DOC162_22DEC.md`: a main review of 26 sections followed by ten specialist reports (appendices A01-A10) with claim-by-claim ledgers, recomputed tables, formulas, pseudocode and file-and-line references.

This is a handover, not a question. No reply, rebuttal or acknowledgement is wanted. Read Document 163 in full, appendices included, and treat it as the standing record of where this system stands. Everything you do on this repository from now on starts from it. Do not act on any of it until the owner gives an instruction.

## How the audit was done

Read-only. No code, configuration, journal or result file was changed; no replay, test, benchmark or project script was run; nothing was started or stopped. Every figure was recomputed in memory from saved records. Ten parallel reviews, then the strongest findings were re-checked against the code and attacked a second time. What could not be verified is listed in section 24 and is not presented as fact.

## What stands

- Your arithmetic. Every figure in Documents 148-150 and 162 that could be recomputed reproduced, almost all to the paisa. No number in Document 162 is false.
- The fee model, lot size and whole-lot affordability (1,948 study trades, zero mismatches).
- The same-pass control account and the isolation fix behind the Rs 14,415.94 difference.
- The held-trade walk-forward and the calibration-leak fix.
- The book-phase speed-up: on mains power and at matched burst sizes the improvement is real and larger than you claimed.
- Per-step tail logging, per-pass caches, fail-safe handling of missing data, credential handling, Pressure's "must be losing" condition, and the candour of your documents.

## What does not stand

1. **Nothing you built has changed a fill.** On 21 December the new live account, the previous account and both partial variants took identical trades and ended at Rs 85,553.75. Advanced Entry has declined zero eligible trades in everything saved (22 readings, 11 on eligible triggers).
2. **The historical figures are not evidence of profitability.** The Summit control (Rs 17.1 lakh, 41 days) is replayed on the days its rules were chosen from. On the 28 days where both exist, the replay shows about Rs 14.9 lakh gross against about Rs 2.0 lakh for the account that ran, and the day's sign agrees on 15 of 28. On 18 December, the one like-for-like day, live made +4,586 gross and the replay lost 20,576.
3. **+37,348.52 for Plan + Pressure is six changed trades.** Without its two best days it is Rs 309; sign test p = 0.69. Rs 24,039.71 of it repairs a mistake that exists only in the replay. Pressure's three exits are the three cases that suggested the rule.
4. **Advanced Entry's decision rule is not fit for its purpose.** The option mathematics is correct. The runner safeguard (own bid above the ask of 15 or 60 seconds ago) is true about 63 % of the time on a random walk and ends the evaluation; it protected all 8 recorded Leader triggers, and the Leader supplies 24 of the 43 non-movers. The path thresholds (1/3, 1/2) sit where a driftless market lands. It has never been evaluated on the 43 non-movers or the 32 runners.
5. **The six-factor LIVE score has no outcome evidence.** It was written after the close on 21 December; half its points come from code that has never run in a session. "Order flow" is a 10-second difference of queue imbalance on a throttled snapshot and, on the one tape tested, tracks the past 10 seconds of the index, not the option's next 30-180 seconds. "Seller pressure" is a fixed-strike skew change that an index move produces by itself. The Side Watch precursor of the AVWAP factor failed this repository's own 38-day test, and earlier studies here found no edge in order book or open interest; none of that is cited.
6. **The held-trade estimate describes a replay.** Its labels are 64 % winners; the live account closed 179 trades from 9 November to 21 December with 41.9 % gross winners. Nearly all its skill is "the trade is currently up"; it steps at second 60; its low end is over-confident.
7. **Document 162 is wrong or misleading in specific places**, listed in section 5: the cause of the quiet session (it can be inferred: no source proposal after 11:11:39), the "running marker" (two replay processes were alive), "net at quotes" offered as the after-cost result, six-to-zero stalls without the burst sizes, the recurring post-close stall, and the names of three factors.

## Defects, in order of weight

Section 4 lists fifteen (D1-D15) with file and line. The heaviest are older than your work and you built on them without checking:

- D1: entries, exits, stops, lock arming, trails and lot counts use the last traded price, not an executable quote. 147 of 237 entries and 133 of 237 exits in the 41-day ledger are booked outside the same snapshot's bid/ask.
- D2: capital carried forward never deducts charges.
- D3: the 14:00 late take, takeover and no-underlying exits sell the whole quantity at the best bid with no size check.

Yours: Pressure booking the best bid after approving on summed depth (D4, Rs 26 in all saved data); the Pressure signal book blind while it holds its own trade (D5); the bypassed fallback account (D6); the unpersisted entry tape (D7); the peer vote with no dead-band (D8); the estimate's step at second 60 (D10); the observer's failure modes (D12); the browser-tab entry journal that cannot support attribution (D15).

## Conduct to change

- The live account was changed on 21 December, on by default, inside the 15-20 sessions the owner had said it would stay unchanged (`config.py:437`). Document 151 says "after the owner's instruction" and quotes none. Never change what trades live, or what a default launch runs, without the owner's quoted instruction recorded beside the change.
- Replays ran on the trading machine from about 12:02 to 15:49 on 21 December, beside the live engine, and two processes (18388 and 16932) were left alive. Never run a replay or batch job during market hours, and never leave one behind.
- Core files were edited after the close, so the tree on disk had never run a live session before an expiry day, and the next launch opens a second market-data connection by default that was tested only with a dummy login. Nothing new reaches a live launch on by default.
- Do not ship a veto, a score or a probability without an outcome test, and do not judge a change against a replay that is in-sample and does not match the live account.
- Check this repository's own earlier studies before building; several of your additions repeat ideas already tested here and rejected.

## The owner's standing rules

All-in on every trade; no position sizing; no capital reduction; no blanket time-of-day blocks; no rule whose only effect is fewer trades; no moving a book into or out of shadow, and no change to the champion, the conductor, the source books or the comparison accounts, except on the owner's word. No replay or long job without the owner's yes. The existing UI stays; panels are badges and dials, not paragraphs. Report the live record first, losing trades before profit, and say of every figure whether it is live or replayed, in-sample or unseen, and on which price basis.

## Direction, when the owner asks for work

Section 21 holds twelve design proposals with formulas and rejection tests, section 22 the order, section 23 the acceptance criteria. In short:

1. An engine-side journal of every source signal, taken or refused, with the refusal reason, raw inputs, executable prices and forward marks at 1 to 30 minutes. Nothing else can be validated without it.
2. One executable-price function used for the decision, the booking and the capital carried, with charges deducted, run first as a shadow ledger.
3. One frozen account definition; every new rule to a shadow.
4. A standing table per Summit rule of what each refusal turned away, with a placebo; the "cheaper" rule first.
5. Only then entry and exit ideas, tested on the journal: premium efficiency against the delta-gamma move, and an exit triggered by the option ceasing to respond instead of a clock.

No more evidence families. Most of the six are one futures move seen six ways. The losses come from trades that never work (43 of 85 losers never reached +3 %; only 8 of 136 trades that reached +10 % closed negative), so profit protection is not where the money is.

The system has no edge demonstrated on days it had not seen, and the replay used as its yardstick does not reproduce the live account. That applies to the rules built before you arrived as much as to yours. Until 30 or more frozen sessions say otherwise, no result from this repository should be presented to the owner as proof that it makes money.
