# 222 · The improvement loop: Round 1 · 28 December 2026

Written by Claude on the owner's word ("You may set up this loop with the challengers"). It changes no trade. It only counts.

## The loop

1. **One live account, frozen for a round.** 20 sessions. Nothing about its buying or selling changes in that time unless something is broken.
2. **A few challengers.** Shadow accounts whose rules were written before the round began. They are not tuned while it runs.
3. **A count every night.** The scorecard written after each session now has a section "The round": each challenger against the live account, day by day, after charges.
4. **One reading, at the end.** After session 20 the scorecard names the challengers that passed every test. Making one of them live is the owner's decision. If none passed, the live account stays.
5. **New ideas wait.** They are added to the list for the next round and start with it. A running round is never edited.

## Round 1

Starts Tuesday 29 December 2026. Live account: the pair (Pullback first, Opening range second), ₹1,00,000 fresh each day, all in.

| Challenger | What is different | Why it is in |
|---|---|---|
| Live pair, Opening range on Pullback's exits | Opening range trades sold at +20 %, −10 % or after 30 minutes | ahead of the pair over the first two days together (ahead on 24 Dec, behind on 28 Dec) |
| Live pair plus the Leader and the Breakout | two more books after the pair | more trades a day |
| Live pair, no late Opening range buys | skips an Opening range buy once Nifty is 0.5 % from its open that way | fewer late entries |
| Live pair with a +3 % profit floor | sells a trade that was 10 % up if it falls back to +3 % | the fair test of "protect the profit" |
| Account: adds three bets against the move | the older account plus three fade books | a different kind of account |

All five have been running as shadows already; no new book and no new engine work was added.

## The six tests

A challenger passes only with all six:

1. it differed from the live account on at least 8 days;
2. it was better than the live account on more days than worse;
3. it made more money after charges over the round;
4. it is still ahead with its best day against the live account left out;
5. it had no more losing days than the live account;
6. it made money itself after charges.

A challenger with a day missing from its journal does not pass.

## Counted beside the tests, never one of them

- Trades of +20 % or more, for the live account and each challenger: a challenger that wins by giving up the big trades shows here.
- Trades whose result was estimated and not read from fills.
- A mark of the settings that define the round's accounts, taken on the first session. If the settings change during the round, every later scorecard says on which day.
- From five sessions before the end, the scorecard says so if the next round is not registered.

These four and the sixth test were added the same evening, before the first session, after ChatGPT's review of this document. Its other points are answered in section "ChatGPT's review" below.

## Waiting for Round 2

- The S/R extremes paper book, once it has a clean record of its own (owner).
- A count of what each gate turned away, using the trades it refused (DeepSeek's method).
- One exit idea judged on observed full-size bid peaks, not rule prices (Gemini).

## Where it lives

- Register and counting: `apex/conductor/rounds.py`. Section in the scorecard: `apex/conductor/scorecard.py`.
- On the dashboard: a fourth line in the record strip above the card ("ROUND 1 · SESSION 3 OF 20 · …"), after the next gateway start.
- Tests: `tests/test_rounds_28dec.py`, `tests/record_strip_28dec.cjs`.

## ChatGPT's review (28 December, evening)

| Its point | What was done |
|---|---|
| A challenger could pass while losing money | Sixth test added: it must make money itself. |
| No protection of the tested settings | A mark of the settings is kept; a change is printed on every later scorecard. It covers settings, not code. |
| Big-winner retention is absent | Counted beside the tests (trades of +20 % or more). Not made a test. |
| Execution quality is absent | Estimated trades are counted. Whether a fill used the full order book or the best quote is not in the scorecard yet. |
| Only Round 1 is registered | True, and it cannot be registered honestly tonight: Round 2's challengers do not exist as accounts yet. The scorecard now warns from session 15. |
| A partly recorded session could count as complete | Not closed. All accounts run in one engine, so a short session is short for all of them, but the table does not mark it. |
| Largest fall within a day is absent | Not closed. The journals hold it for open trades only. |
| Twenty sessions may not prove a lasting advantage | Agreed; see "Not proven". |

## Not proven

- Counting starts with the first session; today's scorecard shows the round as "not begun".
- Twenty sessions at about four trades a day is about 80 trades. That is enough to see a large, steady difference between two accounts on the same days. It is not enough to prove that either account makes money.
- The strip has not been seen on a screen.
