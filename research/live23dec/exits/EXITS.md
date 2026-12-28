# Exits of the real live trades, re-run on the recorded prices (23 Dec 2026)

## The answer in five lines

1. **No exit rule cuts the losing days.** The account lost on 17 of 30 days. Across 44 rule settings, the best any setting does is 16 losing days. Most make it worse.
2. **An early floor does rescue the trades that peaked at +10 to +18 % and then lost. It pays for that almost exactly with winners it throws away.** Arm +10 / floor +3 turns that group from -22 % to +99 % (rule figures, at the bid) and takes 111 % points off the other trades, mostly winners that dipped back to +3 % and then went on to +18 % and more.
3. **Nothing survives the held-out check.** When the setting is chosen on 29 days and applied to the day left out, the floor, target, stop, time and hold-longer rules all end below the real exits.
4. **For the two books the account follows from 24 Dec (apex_edge, spot_orb45), no floor helps both.** Every floor tested lowers apex_edge.
5. **Recommended early floor: none holds.** If one must be tried, try arm +15 / floor +5 in a shadow account only. My confidence that it helps is low, roughly a coin toss tilted slightly in its favour.

Entries were kept exactly as they happened. Only the exit moved.

## What was checked first

All 189 trades (185 from 9 Nov to 22 Dec, 4 on 23 Dec) have a second-by-second recorded path. None is missing.

| check | at the exact second | within 3 seconds |
|---|---|---|
| recorded price vs journal entry price, median gap | 0.19 % | 0.00 % |
| same, worst trade | 5.3 % | 0.88 % |
| recorded price vs journal exit price, median gap | 0.16 % | 0.00 % |
| same, worst trade | 3.2 % | 1.09 % |

The journal's price is found on the tape within 3 seconds for every trade, so the recorded prices match the journal. The gap at the exact second is the fill delay of about 2 seconds, in which an expiry-day option often moves 1 % or more.

Four trades had a quote gap of 11 to 15 seconds while held (16 Nov trade 1, 23 Nov trade 10, 7 Dec trade 1, 10 Dec trade 1). Tapes for 9 Nov, 3 Dec and 9 Dec have a part that ends early; every trade on those days still has its full path through the real exit.

## How to read the numbers

- **Rule** figures: the journal's own percentages, before charges. All 30 days before 23 Dec are rule-price days.
- **At the bid**: the new rule is watched on the best bid each second and sold at that bid. This is the main view. A trade the rule does not touch keeps its journal result.
- **At last price**: the same, watched and sold on the last traded price.
- **"1 lakh becomes"** is my own chain: every trade all-in, one after another across all 30 days, using the rule percentages. The live journal restarts from 1 lakh each morning, so this figure is a comparison yardstick, not an account balance.
- Counts differ slightly from the brief: on the recorded last price 51 trades reached +18 % (48 on the bid), not 45, and 32 peaked between +10 and +18 % (13 losers, sum -22.1 %), not 29.

## Baseline

| | losing days | losing trades | sum of trade % | 1 lakh becomes |
|---|---|---|---|---|
| real exits, journal (rule) | 17 of 30 | 108 of 185 | +97.4 | Rs 27,693 |
| real exits, sold at the bid of the exit second | 17 of 30 | | +95.8 | Rs 27,889 |

## The rules, at the bid (best and typical settings; all 44 are in tables.md)

| exit rule | trades changed | LOSING DAYS | losing trades | sum of trade % | 1 lakh becomes | +18 % trades cut short | cost of that (% points) |
|---|---|---|---|---|---|---|---|
| real exits | 0 | 17 | 108 | +97.4 | 27,693 | 0 | 0 |
| floor: arm +5, floor +3 | 96 | 18 | 64 | +46.2 | 44,288 | 34 | -437.6 |
| floor: arm +8, floor +3 | 58 | 16 | 83 | +72.7 | 33,901 | 24 | -226.2 |
| floor: arm +10, floor +0 | 27 | 18 | 118 | +42.8 | 19,804 | 13 | -145.7 |
| floor: arm +10, floor +3 | 40 | 16 | 90 | +107.7 | 37,891 | 18 | -110.9 |
| floor: arm +10, floor +5 | 49 | 16 | 90 | +19.3 | 21,347 | 24 | -234.2 |
| floor: arm +12, floor +3 | 29 | 17 | 95 | +79.2 | 26,652 | 16 | -85.3 |
| floor: arm +15, floor +5 | 24 | 17 | 101 | +116.6 | 35,111 | 16 | -6.1 |
| giveback: after +10, give back a third | 78 | 16 | 90 | +59.6 | 43,639 | 49 | -281.6 |
| giveback: after +10, give back half | 70 | 16 | 90 | -46.6 | 15,272 | 44 | -328.5 |
| target +8 | 96 | 18 | 83 | +28.8 | 50,248 | 51 | -502.0 |
| target +15 | 60 | 16 | 101 | +89.3 | 55,697 | 51 | -134.6 |
| target +20 | 37 | 18 | 106 | -10.5 | 19,460 | 37 | -107.9 |
| stop -5 | 131 | 24 | 145 | -289.8 | 2,612 | 26 | -731.8 |
| stop -7 | 100 | 18 | 129 | -76.9 | 10,636 | 18 | -451.8 |
| stop -10 | 63 | 20 | 118 | -53.8 | 9,724 | 9 | -287.6 |
| time: minute 5, not above 0 | 51 | 23 | 124 | +52.1 | 22,008 | 8 | -116.7 |
| time: minute 10, not above 0 | 29 | 20 | 116 | +134.7 | 44,632 | 2 | -24.5 |
| time: minute 20, not above 0 | 11 | 18 | 111 | +102.3 | 29,886 | 1 | -12.9 |
| hold to +20 / -10 / 15:20 | 185 | 20 | 121 | -74.8 | 8,527 | 39 | -360.6 |

Three things stand out.

- **Neighbouring settings disagree wildly.** Floor arm +10 gives +42.8, +63.8, +107.7, +19.3 for floors of 0, 1, 3, 5. A real effect would change smoothly. This pattern is what chance looks like.
- **Tighter stops are clearly bad.** All three lose more, on more days. The real stops are not too loose.
- **Holding longer is clearly bad.** The real exits did not cut winners short as a group: ignoring them and holding to +20 / -10 / 15:20 loses 172 % points and adds three losing days. (18 of those holds were ended by the next real entry.)

The same table at last price, and with the sale made 2 seconds after the rule fires, is in tables.md. The ranking changes between the three views (for example floor 10/3 is +107.7 at the bid, +71.9 at last price, +127.3 with a 2-second delay), which is one more sign the differences are noise.

## The floor and the +10 to +18 % group

| floor | that group: sum % | that group: losers | all other trades: change in sum % |
|---|---|---|---|
| none (real) | -22.1 | 13 of 32 | 0 |
| arm +8, floor +3 | +114.6 | 0 | -161.4 |
| arm +10, floor +0 | +69.0 | 15 | -145.7 |
| arm +10, floor +3 | +99.0 | 1 | -110.9 |
| arm +10, floor +5 | +134.0 | 1 | -234.2 |
| arm +12, floor +3 | +44.9 | 6 | -85.3 |
| arm +15, floor +5 | +3.2 | 12 | -6.1 |

The floor fixes the group it was designed for and charges nearly the same amount to the trades that came back to the floor and then ran. Looking only at the group that lost is the hindsight trap.

## Honest check (at the bid, whole-period compounded change of the account)

Baseline: all days -72.3 %; odd days -69.9 %; even days -7.9 %; first half -3.0 %; second half -71.5 %.

| rule (the five best in hindsight, then floors) | all days | odd | even | first half | second half | beats real exits in all four | days better / worse | losing days |
|---|---|---|---|---|---|---|---|---|
| target +15 | -44.3 % | -41.8 % | -4.3 % | +24.8 % | -55.4 % | yes | 12 / 8 | 16 |
| target +8 | -49.8 % | +54.2 % | -67.4 % | +52.5 % | -67.1 % | NO | 16 / 11 | 18 |
| time: minute 10, not above 0 | -55.4 % | -61.8 % | +17.0 % | +3.3 % | -56.8 % | yes | 11 / 5 | 20 |
| floor: arm +5, floor +3 | -55.7 % | -4.2 % | -53.8 % | +72.3 % | -74.3 % | NO | 15 / 13 | 18 |
| giveback: after +10, a third | -56.4 % | -31.2 % | -36.6 % | +44.1 % | -69.7 % | NO | 14 / 10 | 16 |
| floor: arm +10, floor +3 | -62.1 % | -53.9 % | -17.9 % | +20.5 % | -68.5 % | NO | 8 / 7 | 16 |
| floor: arm +12, floor +3 | -73.3 % | -62.7 % | -28.5 % | -15.8 % | -68.3 % | NO | 7 / 5 | 17 |
| floor: arm +15, floor +5 | -64.9 % | -64.0 % | -2.5 % | -2.3 % | -64.1 % | yes | 6 / 3 | 17 |

Only 1 of the 19 floor settings beats the real exits in all four halves (arm +15 / floor +5), and by a small margin each time.

**Leave one day out** (setting chosen on the other 29 days, applied to the day left out, summed over 30 days):

| family | best in hindsight | its hindsight result | held-out result | real exits | held-out beats real exits | held-out losing days |
|---|---|---|---|---|---|---|
| early floor | arm +5, floor +3 | -55.7 % | -93.1 % | -72.3 % | NO | 19 |
| giveback | after +10, a third | -56.4 % | -69.9 % | -72.3 % | by a hair | 16 |
| target | +15 | -44.3 % | -91.0 % | -72.3 % | NO | 21 |
| tighter stop | -7 | -89.4 % | -96.2 % | -72.3 % | NO | 19 |
| time stop | minute 10, not above 0 | -55.4 % | -76.9 % | -72.3 % | NO | 21 |
| hold longer | one setting | -91.5 % | -91.5 % | -72.3 % | NO | 20 |
| any rule in the grid | target +15 | -44.3 % | -95.2 % | -72.3 % | NO | |

**What survives: nothing I would put on the live account.**

- Target +15 and the minute-10 time stop pass the split-half check and fail leave-one-day-out. Target +15 also cuts every one of the 51 big trades. The time stop adds three losing days.
- The one-third giveback passes leave-one-day-out by 2.4 points on a -70 % result and fails the split halves. That is a tie.
- Floor arm +15 / floor +5 passes the split halves by small margins. It is a single setting, so leave-one-day-out cannot test it, and it was picked after looking. Resampling the 30 days, it beats the real exits about 77 times in 100. That is short of convincing.

## By source book (at the bid, change in sum of trade % against the real exits)

| book | trades | real sum % | floor 15/5 | floor 10/3 | giveback 10 / a third | target +15 | time 10 / 0 |
|---|---|---|---|---|---|---|---|
| ts_c20_9y | 53 | -100.5 | +22.8 | +1.3 | -25.6 | +39.3 | -8.9 |
| c20_9y | 45 | +106.8 | +9.9 | -4.2 | -64.1 | -38.2 | +4.8 |
| **apex_edge** | 19 | +53.2 | **-6.0** | **-32.0** | **-11.1** | **-4.9** | **-15.2** |
| **spot_orb45** | 13 | +89.9 | **-14.5** | **+19.4** | **+17.7** | **-48.6** | **+6.0** |
| noise_brk | 11 | -25.8 | 0.0 | +1.2 | +14.9 | +11.7 | +29.5 |
| adv_expand | 16 | -12.6 | +6.9 | +25.2 | +10.6 | -9.8 | 0.0 |

For the two books the account follows from 24 Dec:

- **apex_edge**: every rule lowers it. Its real exits are already its best.
- **spot_orb45**: floor 10/3 adds 19.4 points, from 3 changed trades on 3 days (2 better, 1 worse). Three trades prove nothing.
- Together, floor 10/3 is -12.6 points and floor 15/5 is -20.5 points on these two books.

The gain floor 15/5 shows on all trades comes from ts_c20_9y and c20_9y, which the account no longer follows.

## 23 Dec, the four trades (true fills from this day; figures below are rule % at the bid)

| # | in | contract | book | real result | best | floor 15/5 | floor 10/3 | giveback 10 / a third | target +15 | time 10 / 0 |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | 09:24 | 25450 CE | noise_brk | -11.3 | +4.8 | same | same | same | same | same |
| 2 | 09:33 | 25400 CE | apex_edge | +20.2 | +20.2 | same | same | same | +16.2 at 09:46 | same |
| 3 | 10:22 | 25450 PE | spot_orb45 | -9.9 | +13.0 | same | **+2.7 at 10:32** | **+7.7 at 10:27** | same | same |
| 4 | 14:16 | 25500 CE | spot_orb45 | +6.7 | +7.4 | same | same | same | same | same |

Floor 10/3 would have turned trade 3 from -9.9 % to +2.7 %. Floor 15/5 would not have touched it: it peaked at +13 %, below the arming level. Today's trade is exactly the kind the floor rescues, and the 30 days before it show what the same floor costs elsewhere.

## Recommendation

**Early floor: none holds.** Do not change the live exit on this evidence.

If a floor is to be watched, run arm +15 / floor +5 as a shadow account. It is the only setting that was not worse in any half, it barely touches the big winners (-6 points across 16 of them), and it changes few trades (24 of 185). Against it: it leaves losing days at 17, it would not have helped on 23 Dec, and it lowers both books the account follows from 24 Dec. My confidence that it adds profit going forward is low.

The losing days are not an exit problem that these rules can reach. On the recorded prices the losses are set by which trades were entered.

## Limits

- 30 days and 185 trades, all rule-price days. Every rule was chosen after looking.
- One-second grid; the engine looks about ten times a second, so a real rule would fire slightly earlier or later.
- "At the bid" assumes the whole position sells at the best bid. Bid size was recorded but not used to cap the sale.
- Entries are fixed. A trade that ends earlier might in real life have let the account take a signal it refused while occupied; that is not modelled.
- Charges are not included in any figure before 23 Dec.

## Files

- `extract.py` builds the paths, `sanity.py` is the price check, `evalx.py` runs every rule.
- `paths/` one file per trade (last price, bid, bid size, ask, ask size, quote age, NIFTY spot, every second from entry to 15:25).
- `tables.md` every rule in all three views, all books. `trades.csv` every trade with its best, time of best, worst before and after, and its result under every rule.
