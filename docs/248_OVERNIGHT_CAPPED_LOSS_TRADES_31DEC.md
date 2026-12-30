# Capped-loss trades held overnight, tested on two years (31 December 2026)

Owner: "Test overnight". Paper research on stored prices, no replay, nothing live changed.
Rules were written before any result: `research/spreads31dec/RULES.md`, second part. Output: `nsearch.txt`, `njudge.txt`, `ncheck.txt`, `nlead.txt`, `rebuild.txt`.

**Result: 1 of the 20 best rules passed the mark set beforehand. It is a lead, not a proven edge.** Neutral selling (iron fly, iron condor) and next-day exits failed.

## What was tested
- 97,200 rules (77,548 with 30 or more trades). Entry 10:00, 13:00, 15:15, never on expiry day; out next day, second day or on expiry day at 15:20.
- Search: 250 nights to 27 Feb 2026. Hidden: 119 nights, 2 Mar to 16 Oct 2026. Recorded sessions with real bid and ask: 37 nights, 21 Oct to 30 Dec 2026.
- 2 lots, assuming Rs 50,000 margin a lot. An assumption, not the broker's figure.

## The one that passed
At 10:00, if Nifty is up since the open, sell the put 50 points below and buy the put 100 points further down. If Nifty is down, the same with calls above. Hold to expiry day 15:20; leave if the loss reaches the premium received. One position at a time, about one or two trades a week.

| | Trades lost | Money, 2 lots, after costs | Usual win / loss | Worst |
|-|-|-|-|-|
| Search days | 29 of 85 | +1,19,468 | +4,630 / -4,822 | -6,800 |
| Hidden days | 18 of 39 | +19,040 | +5,201 / -5,010 | -6,844 |
| Real bid and ask | 5 of 11 | +6,002 | +4,887 / -4,664 | -6,312 |
| All | 52 of 135 | +1,44,510 | +4,793 / -4,872 | -6,844 |

Deepest fall from a peak Rs 41,651; longest run of losses 5. At double the bid-ask gap: +1,15,336 and +19,708.

## Why it is not proof
- The best of the whole search was no stronger than luck gives: 72 % of luck runs had a best rule at least as good.
- On the 50 later trades it made Rs 501 a trade. A rule with no edge does that well 25 % of the time.
- A coin toss for the side did as well in 30 % of tries on the hidden days and 41 % on the recorded ones (0.6 % on the search days).
- Most of the money came in 2025. January to June 2026: 18 of 34 lost, -13,142.
- 19 of the 20 best failed, so one passing by chance is not surprising.

## What speaks for it
- 10:00, 10:10, 10:20, 10:30 and 10:45 made money on all three sets. 09:30 and 11:00 did not on the hidden days; 13:00 and 15:15 lost there.
- Taking the opposite side lost on all three sets.
- These two checks were made after it had passed, so they describe it; they do not prove it.

## Why the rest failed
Iron fly with wings 150, sold 15:15 and closed 15:15 next day: +7 a trade before costs on the search days and -112 on the hidden days; -389 and -571 after costs. The night itself did not pay the seller enough to cover the orders.

## Limits
- After moves over 200 points, 13 to 27 % of the needed strikes are not stored the next day. No night was dropped: 16.9 % of the followed prices were rebuilt from the other options of the same minute. Tested on hidden stored strikes, the usual error is 1 to 6 points.
- Five trades recomputed by hand from the raw database match.
- Not tested: entry on expiry day into the next expiry (not stored), monthly expiries, naked selling.
- Stops are seen every five minutes; a gap past the stop is taken in full. The bought option caps the loss.
- The hidden sessions are now used for this family too. Only new days can settle it.

## Followed on paper from 31 December 2026 (the owner's word, 31 Dec)

The one rule that passed is now worked out every evening from the day's recorded bid and ask prices, unchanged. No account trades it, and
the live engine and the live pair are not touched. The record is `data/learning/overnight_credit.md`, with one line on the dashboard's record strip.

Fixed before the first trade:

- Only sessions from 31 December 2026 count, starting with no position. The trade the rule would have opened on 30 December is not counted.
- It is judged once, at 40 settled trades. To pass it needs all four: money above zero after charges, still above zero without its best trade,
  under half the trades lost, and more money than the opposite side taken at the same moments.
- It is dropped earlier if the total falls Rs 50,000 or more from its highest point.
- A settled trade is written once and never worked out again. If expiry day has no recording, the trade is listed as not settled, never guessed.

A pass at 40 trades would still be weak proof: a usual win or loss is about Rs 5,000, so 40 trades can only show a large edge.
Check: run over the recorded sessions, the new code gives the same 11 trades as this report, to the rupee.
