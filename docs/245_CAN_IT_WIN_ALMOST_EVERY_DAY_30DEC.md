# Can a combination win almost every day, or stay silent? (30 December 2026)

No replay was run. Everything comes from trades already recorded or replayed earlier, priced again from the stored second-by-second bid and ask.
Scripts and outputs: `research/windays30dec/`. All results are after costs, with a fresh Rs 1 lakh each day, all in, one trade at a time.

## Short answer
1. **Winning 85 to 90 % of the days it trades is possible.** It comes from selling at a small profit and not selling at a small loss. The price is a rare, very large loss.
2. **No combination that looked perfect stayed perfect.** Random entries produced perfect-looking combinations just as easily.
3. **One lead is worth following:** the live pair's first signal, only on expiry day and its eve, sold at +10 %, silent on all other days.
   It won 20 of 20 recent days and 168 of 193 older ones. It is not proven to make money, and a losing day can take the whole stake.

## 1. The search
48 sessions, 21 Oct to 30 Dec. 141 books and conductors x 24 entry rules x 25 exits x 10 stop-for-the-day rules = 846,000 settings, then groups of up to four under one set of rules.
Choice: winning days minus twice the losing days, with a profit, trading on at least 40 % of days.

| Best group for winning days | Real entries | Random entries |
|-|-|-|
| Chosen with hindsight on all 48 days | 48 won, 0 lost, +Rs 3.04 lakh | 48 won, 0 lost, +Rs 4.21 lakh |
| Chosen on the first 24 days: those days | 24 won, 0 lost | 24 won, 0 lost |
| ... the next 24 days, unseen | **14 won, 10 lost, -Rs 2.30 lakh** | 17 won, 6 lost, +1.08 |
| Chosen on the last 24: the first 24, unseen | 16 won, 8 lost, -Rs 2.41 lakh | 14 won, 9 lost, -1.46 |
| Refit every 4 days, only past days used (32 days) | **24 won, 7 lost, 1 silent, -Rs 0.26 lakh, worst -74 %** | 23 won, 9 lost, -0.73, worst -99 % |

At each of the eight refits the chosen group had never lost a day. Choosing for money instead: +Rs 28.09 lakh in hindsight, 11 won and 16 lost, -Rs 0.96 lakh when refit on past days only.
The hindsight winner was spot_ft_prem10 + spot_dc12_t12_nolock + n01_ctl_flow + p05_adaptive, big stocks 80 %+, sell at +5 % with no stop, stop for the day at +5 %.

Books alone (35,250 settings): those that won 95 to 100 % of days in the first half won 90 % in the second, and 59 % of them made money. Random entries: 83 % and 42 %.
So a high share of winning days does carry over; the profit carries over much less.

**The recorded conductors:** the best won 9 of 17 days (conductor_av). None with 8 or more days won over 53 %.

## 2. The older two years: the live pair, 471 sessions, real one-minute option prices
| Rule | Days won | Rs lakh | Average win / loss | Worst day |
|-|-|-|-|-|
| As it trades today | 206 of 468 (44 %) | -1.66 | +19.6 / -16.0 % | -49 % |
| One trade, sell at +3 %, no stop | **427 of 468 (91 %)** | **-4.84** | +3.0 / -43.0 % | -100 % |
| One trade, sell at +5 %, no stop | 406 of 468 (87 %) | -6.42 | +5.0 / -43.1 % | -100 % |
| One trade, sell at +10 %, no stop | 378 of 468 (81 %) | +2.42 | +9.9 / -39.0 % | -100 % |

The most winning days came with one of the worst results. Of the 37 settings that won 80 % of days or more, 24 lost money.

**A mistake caught on the way:** a first version showed +Rs 8.47 lakh. It read an early draft of the older trades and used kind fills. It is withdrawn.

## 3. Can a "stupid market" be seen before the first trade?
14 readings (gap, VIX, range so far, speed, straightness, yesterday, days to expiry and others), a simple model refit on past days only, 347 unseen days.
- For the pair as it trades today: **no.** Score 0.47, where 0.50 is a coin toss. The days it liked best won 41 to 43 %, all days 44 %.
- For "one trade, sell at +10 %, no stop": **partly.** Score 0.65, chance reaches 0.56. The half it liked won 152 of 174 days (87 %), against 81 % on all days.
  The one reading that worked in both halves was days to expiry: the nearer, the better.

## 4. The lead: expiry day and its eve only, first signal of the pair, sell at +10 %
| Stop | Recent 20 days | Older 193 days | Both | Worst day | Rs lakh, both |
|-|-|-|-|-|-|
| none | 20 won | 168 won (87 %) | 188 of 213 (88 %) | **-100 %** | +5.88 |
| -60 % | 20 | 164 | 184 (86 %) | -63 % | +5.06 |
| -50 % | 20 | 162 | 182 (85 %) | -56 % | +4.20 |
| -40 % | 19 | 156 | 175 (82 %) | -50 % | +3.11 |
| -30 % | 19 | 147 | 166 (78 %) | -39 % | +2.23 |
| -20 % | 17 | 130 | 147 (69 %) | -31 % | +0.53 |

- **For it:** the recent days played no part in the older reading. Random entries on the recent expiry days and eves won 88 % and 76 % and lost money. On the recent days the same rule on 82 books: the middle book won 95 % of days.
- **Against it:** the older years alone average +1.96 % a day traded, range -0.94 to +4.62, so no proven profit. Expiry and eve were grouped after looking. An average loss is about five wins.
  With no stop, +10 % against an average loss of 52 % needs 84 % winning days to break even; it had 88 %. Two of the 20 recent wins were down 42 % and 26 % first.
- **It must not be compounded.** If each day started with what the last one left, all versions would have lost at least 90 % of the money over the older years. A fresh Rs 1 lakh each day is assumed throughout.
- The longest winning run in the older years was also 20 days. The recent 20 is a good stretch, not a new normal.

## 5. What to do
1. Do not switch the live pair to a "perfect" group from section 1.
2. Run the lead beside the live account on paper, with no stop and with a -50 % stop, and count it. About 40 more expiry days and eves (some five months) are needed before the losing days show their true size.
3. Keep the live pair unchanged until 25 January, as agreed.

## 6. Built the same evening: two paper accounts
| Account | Stop | First day it may load |
|-|-|-|
| `conductor_ee` | none | 31 December 2026 |
| `conductor_e50` | half the price paid | 31 December 2026 |

- **Rule:** only on expiry day and the session before it (by the option's own expiry date and the exchange calendar). The day's first trade of Pullback or Opening range; Pullback wins a tie. One trade, a fresh Rs 1 lakh, all in.
- **Exit:** the source book's own exit is ignored. It sells when the whole position returns +10 % after both charges at order-book prices, else at 15:25. A signal that never filled does not use up the day.
- **First possible trades:** Monday 4 January (eve) and Tuesday 5 January (expiry). It is silent on 31 December and 1 January.
- **Not changed:** the live pair, its two books, and the five challengers of Round 1. The two accounts are outside the round. Engine files did change on 30 December, so 31 December is marked as a changed day in the round's record.
- **How it is judged:** idea `L-eve` in `apex/conductor/ideas.py`. About 40 such days; at least 8 wins in 10 days traded, and money above zero with the best day left out.
- **Difference from the study:** the older years used minute bars and assumed fills. The accounts buy at the offers and sell at the bids for their full size.
- **Tested:** `tests/test_eve_30dec.py`, `tests/test_eve_engine_30dec.py` (the whole engine with the launcher's settings, a restart in mid-trade, the +10 % sale). Not yet seen on a live session.
