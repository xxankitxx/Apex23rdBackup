# Option spreads and capped-loss selling, tested on two years (30 December 2026)

Owner: "Yes, test it". Paper research on stored prices, no replay, nothing changed in the live system.
Rules were written before any result: `research/spreads31dec/RULES.md`. Full output there: `search.txt`, `judge.txt`, `check.txt`.

**Result: nothing passed. 0 of the 20 best rules made money on all three sets of days.**

## What was tested
- 37,632 rules, all with a fixed maximum loss: iron fly, iron condor, one-sided credit spread, debit spread, and the same on the live pair's own signals.
- Seven entry times from 09:20 to 14:00; 24 ways to leave; all days, expiry, eve, calm and lively days. In and out the same day.
- Search days: 318 sessions (14 Nov 2024 to 27 Feb 2026). Hidden: 155 sessions (2 Mar to 16 Oct 2026). Then 48 recorded sessions on real bid and ask (10 expiry days).
- Money is for 2 lots, assuming about Rs 50,000 margin a lot. That margin is an assumption, not the broker's figure.

## The best on the search days, afterwards
| Rule | Search days | Hidden days | Real quotes |
|-|-|-|-|
| Expiry, 09:30: sell the spread 100 points out on the side Nifty has moved to; take half the premium | 4 of 66 days lost, +47,728 | 8 of 33, **-26,186** | 3 of 10, -7,602 |
| Expiry, 10:00: sell 50 points out on the side of the last 30 minutes' move; take a quarter | 2 of 68, +36,135 | 3 of 33, +5,198 | 3 of 10, **-8,920** |
| Expiry, 14:00: sell 100 points out against the last 30 minutes' move; take a quarter | 15 of 68, +9,025 | 4 of 33, **-8,644** | 0 of 10, +2,714 |

A high share of winning days hides the loss: the first rule won about Rs 1,000 at a time and lost up to Rs 11,688 in a day.

## Why
| Entered 10:00, held to 15:20, every day, 2 lots | Before costs, a day | After costs, a day |
|-|-|-|
| Iron fly, wings 150 | search +329, hidden -58 | -61, -500 |
| Iron condor 50/150 | +326, +83 | -26, -317 |
| Credit spread 50/100 with the day | +158, -82 | -25, -293 |
| Debit spread 0/100 with the day | -63, -3 | -266, -229 |

- Sellers earned a small premium until February 2026. It was close to nothing in the seven months after.
- An iron fly costs about Rs 400 to 440 a day here: eight orders, tax on each sale and four bid-ask gaps. That is more than the premium in both periods.
- Only 10 % of rules made money on the search days. The best was slightly better than luck usually gives (4.5 % of luck runs did as well), and still failed later.
- As spreads, the live pair's signals did no better: the usual rule lost in all 14 forms.

## Limits
- Older prices are one-minute closes with the bid-ask gap measured on the recorded sessions; at double the gap the picture is the same.
- Three trades were recomputed by hand from the raw database and match.
- Not tested: positions held overnight, monthly expiries, naked selling (loss without limit), other indices.
- The hidden sessions are now used for this family of ideas.
