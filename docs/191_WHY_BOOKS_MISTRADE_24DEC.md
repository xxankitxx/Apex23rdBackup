# Why the books buy dear, give profits back and lose: the twenty-agent check, 24 Dec 2026

You asked for twenty agents on three complaints: entries a little expensive, profits handed back, and books that do
not trade properly. They read 50,756 book trades on 45 recorded days, second by second, and checked ideas on two
earlier years where the data allows. Agent 20's only job was to prove the others, and my fixes, wrong.

## 1. The short answer

1. **There were real faults, and some touched the live account.** The worst: the opening range was wrong on some
   mornings, so Opening range bought "breakouts" that had not happened.
2. **The buying price is not what loses the money.** Purchases are quick (about 0.7 seconds) and the contracts are
   sound. Waiting for a cheaper price misses too many of the big winners.
3. **Giving profits back is real, but no selling rule tested fixes it.** Every rule that saved losers also cut
   winners, and none passed on both our days and the two earlier years.
4. **The fixes make the books follow their rules. They are not proof of profit.** Over the two earlier years the live
   pair itself loses money (about Rs 3.1 lakh over 471 sessions, on Rs 1 lakh fresh each day). No agent found a rule
   that changes that.

## 2. Losing trades that came from a fault, not from the market

| Day | Trade | What went wrong | Result |
|-|-|-|-|
| 25 Nov 13:06 | Opening range put | Nifty was still 50 points above the true opening low | -23.7 % |
| 1 Dec 10:01 | Opening range put | 31 points above the true low | -20.2 % |
| 10 Dec 10:43 | Opening range put | 23 points above the true low. The real break came at 12:50 | -10.1 % |
| 22 Dec 12:50 | Test book c20_9e, 25250 call | Its trail starts at +5.00 points; the computer held 4.99999, so it never started | -15.4 % |
| 6 expiry days | Test book fx_c20_9y | Ignored its own 60-second pause 81 times, often buying back one second later | -0.5 % each |

The first three I checked myself against the recorded Nifty prices.

**The fault cut both ways.** The same wrong opening prices changed Pullback's early trades. On 25 Nov, 10 Dec and
14 Dec the recorded early trades made about +18 % in total; rebuilt with the right prices they make about -10 %. So the
fix is right, but do not expect it to add money.

## 3. Your three complaints

### "Entries are slightly expensive"
- **Pullback** buys at a fair price. A 2 % cheaper limit order for 60 seconds would have missed 50 of 99 trades,
  including 14 of the 30 biggest winners. None of five methods passed.
- **Opening range** buys 0.66 seconds after the break, 0.1 point past it. Waiting for a pullback misses 173 winners to
  avoid 77 losers on the two earlier years.
- **The Leader** does pay up, on expiry days only: the option is already up about 26 % in two minutes. Waiting does not
  help, because 7 of its 10 biggest winners never came back 5 %.
- **Delay** costs about Rs 33 on a purchase and Rs 32 on a sale.
- **Other strikes and next week's expiry** were tested. Neither was reliably better; next week was clearly worse.

### "They give away all the profits"
- **Opening range** is where this is true. Nothing protects a gain between +5 % and +18 %. Worst case: 21 Dec 10:09,
  25650 put, from +17.4 % to -11.1 %.
- **The Leader** was mostly cured on 21 Nov. Trades up 10 % that still lost: 9 of 26 before, 7 of 60 since.
- **The rule "once up 10 %, sell at +3 %"**, on Opening range only:

| | Losing trades | Losing days | Money |
|-|-|-|-|
| 40 live days | 65 to 60 | 14 to 11 | Rs 62,079 more |
| Two earlier years | 871 to 819 | 262 to 265 | Rs 32,850 less |

- **The better lead is the "0.5 % late" rule** already running in shadow (conductor_pl): losing days 262 to 252 and
  Rs 2,33,345 more over two years; on live days 14 to 12 with money level. Luck cannot be ruled out for either.
- **Stops work.** They sell about half a point past the limit, with none missed in 12,458 trades. After 26,575 sales the
  price 30 minutes later was on average the same, so the books are not selling too early either.

### "Some books are not properly trading"
- Most quiet books are quiet because their setup did not come.
- **35 of 88 test books that show a profit are really in loss** after true prices and charges. The "three best other
  books" list had the wrong book first on 33 of 45 days.
- The ten busiest books make nothing before costs and lose about 0.5 % a trade after.
- The forecasts behind the forecast books are close to a coin toss (0.516, where 0.500 is chance).
- About 105 different sets of entries exist among 170 books; many are copies.

## 4. Fixed tonight (display and test books)

| Fix | What it changes |
|-|-|
| Best-books list and Shadow books table | Ranked by profit after true prices and charges; "before costs" is shown in grey |
| Breakout's opening price | It took the index for the opening price on 22 of 36 normal days. Also survives a restart now. **Not a proven gain:** replaying the ten affected days since 2 Dec turns +25 % into -24 %; all 22 days turn -35 % into +14 % |
| c20_9e trail | Starts at an exact +5.00 points |
| fx_c20_9y pause | Its 60-second pause works; other strategy books keep theirs after a restart |
| Trails after a restart | The best point is remembered (all strategy books) |
| p05_adaptive | Tiny forecast changes no longer flip it from buy to sell (it sold 695 of 1,596 trades against its own plain forecast). Its vote in the older Summit shadow accounts changes with it |
| Retest fillers (t28 books) | The one-trade-per-swing rule sees filler trades; it had been broken 189 times. A refused filler leaves no mark behind |
| t28_fwd | Its first half minute is no longer lost |
| Records | Best price, lock level and adv_expand's "tight box" note are now true |

These books' results from 28 Dec are not strictly comparable with their earlier days.

## 5. Four live-account fixes: switched ON from Monday 28 Dec

These four change how the live account buys or sells. You said "Switch them on" on 24 Dec. Earlier days are not
affected. To turn all four off, set `LIVE_FIXES_FROM` in `apex/config.py` back to `"9999-12-31"` while the engine is stopped.

1. **Stops when Nifty's price is missing.** Until now a premium stop, target or lock waited while the index is silent or not
   trusted. On 1 Dec that lasted 29 minutes. Three real cases, all in a test book, none in the live pair.
2. **The right opening range.** Good prices refused in the first minute are put back, and the last price from before
   09:15 is left out. Checked on 17 recorded mornings: 16 exact; 9 Dec differs by one second. The fault is likely to
   return when the monthly future changes, around 30 Dec.
3. **No sudden sale after a restart.** One engine step without prices made the account sell at once while its book
   kept the trade. It now waits 15 seconds, with its stop still working. No trade has been hit yet.
4. **Yesterday's high and low without the closing auction.** Over 5 points wrong on 14 of 46 saved days. The levels
   saved for Monday 28 Dec are right.

They are fault fixes, not new trading rules. They have passed the tests but have not yet run in a live market.

### Whole-engine replay of 1 and 10 December, fixes off and then on (24 Dec night)

All four runs finished without an error, and the live data files did not change. Results are all-in, at book prices, before charges.

| Day | The pair, fixes off | The pair, fixes on | c20_9y alone (same either way) |
|-|-|-|-|
| 1 Dec | 1 trade, 0 lost, +7.4 % | 3 trades, 2 lost, -4.7 % | 17 trades, +63.8 % |
| 10 Dec | 2 trades, both lost, -19.3 % | 2 trades, both lost, -19.1 % | 2 trades, +18.9 % |

- **Only the opening-range fix showed any effect.** The other three were not proven or disproved by these two days.
- **The fixes made 1 December worse.** The put bought at 10:23:43 instead of 10:23:07 lost 9.9 % instead of making 7.4 %.
- **The replay is not a repeat of the live day.** Live on 1 Dec the range was 31 points wrong; in the replay only 4.
- **Correction to section 2:** the engine reads Nifty once a second. On 10 Dec the true low (25,832.65) was a single
  print between two readings, so the fixed engine holds 25,842.75. Of the 23-point error, 13 points were the fault and
  10 come from the once-a-second reading. The fixed book therefore bought at 12:36, not 12:50, and still lost 10 %.
- On these dates the `conductor` slot still runs the older four-book account; the pair is read from its two books and
  conductor_pl, which took exactly their trades.

Scripts: `research/books25dec/replay/` (run.py, compare.py, changed.py).

## 6. What agent 20 found wrong with my work

- My first opening-range fix still lost 45 of 200 seconds on some mornings. Repaired and re-checked.
- The 15-second wait could never end on a slow engine. Repaired.
- After a restart, three test books could have held a trade with no stop. Repaired.
- A side effect changed fr_c20_9y's trades. Removed.
- It recomputed headline numbers from 14 reports and found none wrong. It did not recompute reports 04, 11, 12, 16
  and 19, or the two-year figures.
- It called two leads overstated, and they are dropped here: tighter exits for spot_pb45 (about 920 points worse over two
  years) and the early floor as a sure gain.

## 7. Found and NOT changed

- **Your choice:** a purchase that lapses still uses up that setup for the live books (one case, 13 Nov; it would have
  lost 10 %). If a book sells and signals again in the same step, the account drops the new signal (one large case,
  25 Nov, a trade that made +25.7 %; never in today's pair).
- **Your choice:** five t28 books buy slightly out-of-the-money options against your 7 Nov rule (435 trades).
- **Your choice:** six busy books earn nothing before costs (s03_recruit, n06_ctl_breadth, n01_ctl_price,
  n01_ctl_price_ind, n02_ctl_mr, fade_switch) and lw, pgb and rx are near copies of c20_9y. Retiring them would lighten
  the engine; some serve as comparisons.
- spot_pb45 has no option stop and once lost 63 %. A -10 % stop cost it money over two years, so nothing is proposed.
- straddle_spike counts expiry-day decay too fast (153 of 192 expiry spikes are false). Known since October.
- Prices refused when the laptop clock ran a second fast (22 and 23 Dec). You have since synced the clock; the code
  still has no allowance for it.
- The all-in order is larger than the quantity shown at the best price on 63 % of purchases. The test books' records
  ignore that, so very large trades are flattered.
- futures_only is not a fair comparison book, and the comparison books generally sell differently from their partners.
- The learning report and the "won" record still use prices before costs.

## 8. Limits

One price a second; nine expiry days; the two-year prices are rebuilt from minute bars. About sixty selling and buying
rules were tried, so the best-looking one is expected to look good by luck. The full engine was replayed on two days only (section 5).
Reports and scripts: `research/books25dec/agents/01.md` to `20.md`.
