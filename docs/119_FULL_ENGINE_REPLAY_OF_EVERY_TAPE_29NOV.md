# 119 — Today's system on every recorded tape: the full-engine replay

29 November 2026. You asked to see the current system on all the data captured, and approved the overnight run.
This is that run: the whole engine, replaying every recorded tape tick by tick, with the account trading the pool
and the rule of 27 November on every day. It is a different measurement from doc 117, which re-used the trades the
books had recorded at the time.

Read section 2 before the numbers. They are in-sample and they are not what live would have made.

## 1. What was run, and whether it ran properly

- **27 tapes**, 19 October to 27 November. One run folder per tape, each started from Rs 1,00,000, all-in on every
  trade, one position at a time.
- **Every tape finished clean**: manifest "ok", no missed rows, no errors, no recorder faults.
- **One code version for all 27** (commit e63b1a0). The first four tapes had started under older code; you approved
  running them again, and they were.
- **The replay reproduces itself.** Those four tapes exist twice. Old and new runs were compared on every book
  with trades (149 books a day), every trade, entry and exit price, size and exit reason: not one difference.
- **19 October is replayed but not counted.** Its call quotes were frozen until 10:57 (`defects.json`). It shows
  +49.5 %, and that number is worth nothing.
- That leaves **26 counted days**, 21 October to 27 November.

Two things went wrong on my side during the run, neither of which touched a result. At 21:09 on Saturday I ran the
driver with `--help` to check it; it has no help option and started a second driver. I stopped it two minutes
later and removed its four half-started folders; the driver now needs `--go`. And I told you about 215 minutes a
tape; tapes took between 74 and 411 minutes depending on what else the machine was doing.

## 2. What these numbers are not

1. **They are in-sample.** The two books in the pool and the account's rule were chosen by 27 November with these
   same days in view. The four-year test of 14 November found this recorded window to be the best quarter of
   seventeen for the pullback pattern. Nothing here says what the next month does.
2. **The replay does not reproduce live fills.** 27 November is the one day where replay and live took the same
   five entries: the replay made +6.7 %, live made +20.5 %. One fill two seconds apart caused it (doc 118 section
   6). One day cannot say which way the replay leans in general.
3. **The October days start with November's learning files.** Each run is seeded from the learning state as it
   stands now (day levels, clock norms and the like). How much that helps an October day is not measured.
4. **Each day starts again from Rs 1,00,000.** Day results are added, not carried forward. A carried-forward
   figure would be a very large number built on in-sample days and I am not quoting it.
5. **Fills are on the last traded price**, as in the live paper account. No slippage beyond that, no impact.

## 3. The account

| | Days | Up | Down | Flat | Sum of day % | Average day | Middle day | Best | Worst |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| All counted days | 26 | 19 | 6 | 1 | +460.0 | +17.7 | +19.5 | +75.6 | −19.8 |
| 21 Oct to 6 Nov | 13 | 9 | 4 | 0 | +192.0 | +14.8 | +17.6 | +58.2 | −12.3 |
| 9 Nov to 27 Nov | 13 | 10 | 2 | 1 | +268.0 | +20.6 | +24.4 | +75.6 | −19.8 |
| Expiry days | 4 | 3 | 1 | 0 | +132.5 | +33.1 | +41.9 | +58.2 | −9.6 |
| Other days | 22 | 16 | 5 | 1 | +327.6 | +14.9 | +18.5 | +75.6 | −19.8 |

Trades: **77 in 26 days, 51 won, 26 lost.** Average +6.3 % a trade, middle trade +9.4 %.

| Result of the trade | Trades |
|---|---:|
| +20 % or more | 24 |
| +10 to +20 % | 12 |
| 0 to +10 % | 15 |
| 0 to −8 % | 3 |
| −8 % or worse | 23 |

So the losers are almost all full stops: 23 of the 26 losing trades lost 8 % or more. Small losses are rare.

By source book, inside the account:

| Book | Trades | Won | Lost | Average | Worst | Best | Rs |
|---|---:|---:|---:|---:|---:|---:|---:|
| Pullback | 52 | 32 | 20 | +5.4 % | −11.2 % | +22.7 % | +2,58,843 |
| Opening-range | 25 | 19 | 6 | +8.3 % | −20.5 % | +38.9 % | +2,01,201 |

Each book trading alone on its own Rs 1,00,000: pullback 80 trades, 48 won, 32 lost, days sum +310.5 %;
opening-range 31 trades, 23 won, 8 lost, days sum +187.2 %. The account (+460.0 %) did better than either book
alone because it holds whichever fires, but less than the two added together because it can hold only one trade.

## 4. The account's refusals cost more than they saved

The account's rule refused 28 entries. The source book still took each of those trades, so what they went on to do
is on record:

| Reason for refusing | Refused | Would have won | Would have lost | Sum of results | +20 % winners refused | Stops avoided |
|---|---:|---:|---:|---:|---:|---:|
| "Falling knife" | 16 | 8 | 8 | −6.3 % | 2 | 8 |
| "Extreme adverse VWAP dispersion" | 7 | 5 | 2 | +44.7 % | 2 | 1 |
| "Opening-range blow-off" | 5 | 4 | 1 | +20.6 % | 0 | 1 |
| All | 28 | 17 | 11 | +59.0 % | 4 | 10 |

Read plainly: the refusals turned away 17 winners to avoid 11 losers. The falling-knife refusal is about neutral.
The other two refused trades that were, on these days, clearly profitable.

The limit of this reading: each refused trade is judged on its own. A refusal also leaves the account free for
the next entry, and a taken trade can block a later one. Whether removing a refusal would raise the account's
total needs a replay with it removed. This table is a reason to run that test, not its result.

This bears directly on what you asked for. Fewer losers "without compromising the profit-making trades" is exactly
what these three refusals do not deliver on this data: they compromise the winners.

## 4a. The test: the same replay with two refusals switched off (30 November)

You approved this run. It is the whole replay again, all 27 tapes, with the "VWAP dispersion" and "opening-range
blow-off" refusals switched off and everything else the same. The falling-knife refusal stayed on. The switch
(`APEX_VETO_OFF`) exists only for replays; with it unset the account's rule is unchanged, and the live account has
not been touched.

**Is the comparison clean?** Yes.
- On 17 of the 26 days neither refusal had fired. On all 17 the account's trades are identical in the two runs,
  trade for trade, price for price.
- In the new run no refusal of either kind is logged.
- All 27 tapes reached the close, under one code version.

| 26 counted days | Sum of day % | Middle day | Up | Down | Worst day | Trades | Won | Lost | Full stops |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Account as it is | +460.0 | +19.5 | 19 | 6 | −19.8 | 77 | 51 | 26 | 23 |
| Two refusals off | +535.7 | +20.2 | 20 | 6 | −19.8 | 87 | 58 | 29 | 25 |

The whole difference, +75.7 points, comes from the 9 days where a refusal had fired: +172.8 against +97.2.
Better on 7 of those days, worse on 2.

| Day | As it is | Refusals off | Difference | What changed |
|---|---:|---:|---:|---|
| 21 Oct | −12.3 | −13.6 | −1.2 | one extra pullback trade, −1.6 % |
| 23 Oct | +41.4 | +70.1 | +28.7 | three extra trades: +13.0, −11.1, +19.9 |
| 28 Oct | +25.6 | +31.5 | +5.9 | one extra pullback trade, +4.6 % |
| 3 Nov | −9.6 | +0.9 | +10.5 | one extra opening-range trade, +12.1 % |
| 6 Nov | +19.7 | +31.1 | +11.4 | one extra opening-range trade, +10.0 % |
| 9 Nov | 0.0 | +5.4 | +5.4 | one extra opening-range trade, +5.8 % |
| 12 Nov | +1.1 | −18.0 | −19.1 | the opening-range trade was stopped at −20.3 % and displaced a +1.2 % trade |
| 25 Nov | +24.7 | +48.7 | +24.0 | one extra pullback trade, +20.8 % |
| 27 Nov | +6.7 | +16.8 | +10.1 | one extra pullback trade, +9.8 % |

Eleven trades were added and one displaced. Of the eleven, 8 won and 3 lost:
- **Blow-off refusal off:** 5 opening-range trades, 4 won, 1 lost, sum +20.6 %. The one loser is a full −20 % stop
  (12 November) and it is the worst single effect in the test.
- **VWAP refusal off:** 6 pullback trades, 4 won, 2 lost, sum +42.4 %. The seventh refused entry (6 November) was
  still turned away, by the falling-knife refusal.

What this does and does not say:
- On these days, with replay fills, the two refusals took away more than they saved. The one-by-one reading of
  section 4 held up when tested properly: no hidden blocking effect reversed it.
- It is **11 trades on 9 days, in-sample**. Two days (23 October, 25 November) carry 52.7 of the 75.7 points. It is
  not enough to say the refusals are wrong in general.
- It does not reduce losers. Losing trades go from 26 to 29 and full stops from 23 to 25. The gain is more winners
  taken, which is the additive direction you asked for, not fewer losses.
- Replay fills are not live fills (section 2).

One fault in this run, found and repaired. The 26 November tape first stopped at 11:34 market time on a file-read
error, during the Sunday afternoon when the machine was overloaded, and its manifest still said "ok". The control
check above caught it. That run is set aside as `vetooff29_cut_2026-11-26`, the tape was run again to the close,
and the report now refuses any run that does not reach the close. All 54 runs of the two sets were checked for
this; no other is cut short. The run was also paused through Monday's trading hours at your instruction.

## 5. Against the live account, and against doc 117

**Live account, 13 days from 9 November.** The live account's pool and rule changed many times in this period;
the replay holds those of 27 November fixed. So this compares today's system with what was actually run, not a
replay with live.

| | Days | Sum of day % | Middle day | Up | Down | Trades |
|---|---:|---:|---:|---:|---:|---:|
| Replay, today's system | 13 | +268.0 | +24.4 | 10 | 2 | 37 |
| Live account as it was | 13 | +228.2 | +2.9 | 7 | 6 | 96 |
| Replay, leaving out 17 Nov | 12 | +241.6 | +21.9 | 9 | 2 | |
| Live, leaving out 17 Nov | 12 | −53.1 | −1.3 | 6 | 6 | |

The live total rests on one day, 17 November (+281.3 % in ten trades). Without it live is negative and the replay
is not. Today's system trades far less (37 trades against 96) and is steadier. That is the hindsight of having
chosen the pool afterwards; it is not evidence about December.

**Doc 117 (version A), 24 common days.** Replay +474.4 % against +311.7 %. Same sign on 22 of 24 days, within 5
points on 12. The large gaps have two plain causes. Doc 117 used the opening-range book's trades as recorded,
before the −20 % premium stop existed (30 October: −30.7 % there, −20.3 % here, and the account was then free for
a +38.9 % trade; 2 November: a −57.9 % trade there, −20.1 % here). And on some days a book was not being recorded
then (27 October has no pullback trades in doc 117). The replay is the better picture of today's code; doc 117
remains the only one built from fills that really happened.

## 6. The reach card on the replayed trades

Every counted tape now carries version-3 cards.

| Book | Trades with a matched card | Card said | Happened |
|---|---:|---|---|
| Pullback, +20 % target first | 68 | 22 in 100 | 28 in 100 (19 trades), luck about ±5 |
| Pullback, −10 % stop first | 68 | 48 in 100 | 32 in 100 (22 trades), luck about ±6 |
| Opening-range, +20 % shown while held | 24 | 44 in 100 | 33 in 100 (8 trades), too few to judge |

This repeats what doc 118 found on the recorded month with twin entries: in this window the pullback book was
stopped less often than two years of history predict (32 against 48, well outside luck) and reached its target a
little more often. It is the same month, so it is not new evidence, and it is the best quarter of seventeen. The
card is not corrected for it. The opening-range line reads low by design.

## 7. What is and is not established

Established:
- Today's code, on the recorded tapes, runs clean and gives the same result twice.
- On these 26 days the account was up on 19 and down on 6, with 51 winning trades and 26 losing.
- Its losers are nearly all full stops, not small losses.
- Its three refusal rules turned away more winning trades than losing ones here.

Not established:
- That any of this holds outside these days. All of it is in-sample.
- What live fills would have made. On the one comparable day the replay was 14 points below live.
- Whether the two refusals are wrong in general. On these days switching them off added 75.7 points (section 4a),
  from 11 trades. The falling-knife refusal was not tested with a replay.
- Not checked on a live position: the version-3 card (first live entry is the next session).

## 8. Files

- `research/first_passage/night_replay.py` — the driver (needs `--go`).
- `research/first_passage/night_guard.py` — kept the run out of weekday trading hours and ran the four early tapes
  again.
- `research/first_passage/night_report.py` — sections 3, 5 and 6; refuses any tape that is unfinished or reported
  a fault.
- `research/first_passage/night_extras.py` — section 4 and the comparisons of section 5.
- `research/first_passage/night_compare.py` — the old-against-new check of section 1.
- `research/first_passage/night_veto_compare.py` — section 4a.
- Run folders: `data/replay/batch/today28_<day>/`; the four first runs are kept as `today28_v1_<day>/`; the test of
  section 4a is `vetooff29_<day>/`.
- Outputs (not committed): `research/first_passage/out/night_report.txt`, `night_extras.txt`, `night_compare.txt`,
  `night_report.json`.

## 9. Every day

"Refused" is the number of entries the account's rule turned away. "Doc 117" is version A of that report. The live
column is what the live account did that day under whatever pool and rule it had then.

| Day | Trades | Won | Lost | Refused | Day % | Account end Rs | Pullback book alone % | ORB book alone % | Doc 117 (recorded trades) % | Live account that day |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| 2026-10-19 (expiry) **not counted: bad quotes** | 4 | 3 | 1 | 0 | +49.5 | 149,527 | +25.8 | +18.7 | — | no account yet |
| 2026-10-21 | 4 | 1 | 3 | 3 | -12.3 | 87,676 | -7.4 | +9.8 | — | no account yet |
| 2026-10-22 | 3 | 1 | 2 | 2 | -2.1 | 97,946 | +16.9 | +16.9 | — | no account yet |
| 2026-10-23 | 5 | 4 | 1 | 3 | +41.4 | 141,372 | +50.4 | +12.1 | +14.6 | no account yet |
| 2026-10-26 | 3 | 2 | 1 | 2 | +21.1 | 121,066 | -14.8 | +18.3 | +18.0 | no account yet |
| 2026-10-27 (expiry) | 3 | 3 | 0 | 0 | +58.2 | 158,227 | +21.5 | +29.6 | +26.3 | no account yet |
| 2026-10-28 | 4 | 3 | 1 | 3 | +25.6 | 125,630 | -19.6 | +33.4 | -0.1 | no account yet |
| 2026-10-29 | 4 | 3 | 1 | 0 | +23.1 | 123,137 | +6.7 | +15.4 | +9.2 | no account yet |
| 2026-10-30 | 5 | 2 | 3 | 0 | +8.0 | 107,972 | -11.4 | +8.9 | -31.5 | no account yet |
| 2026-11-02 | 4 | 2 | 2 | 0 | -6.2 | 93,822 | +42.5 | -34.2 | -43.2 | no account yet |
| 2026-11-03 (expiry) | 1 | 0 | 1 | 1 | -9.6 | 90,354 | -9.6 | +11.4 | -0.1 | no account yet |
| 2026-11-04 | 1 | 1 | 0 | 0 | +17.6 | 117,631 | +17.6 | +0.0 | +18.6 | no account yet |
| 2026-11-05 | 2 | 1 | 1 | 1 | +7.5 | 107,488 | -7.8 | +19.7 | +22.5 | no account yet |
| 2026-11-06 | 1 | 1 | 0 | 3 | +19.7 | 119,682 | +9.5 | +8.9 | +22.2 | no account yet |
| 2026-11-09 | 0 | 0 | 0 | 2 | +0.0 | 100,000 | -10.0 | +5.4 | +0.0 | +59.7 % in 12 trades |
| 2026-11-11 | 2 | 2 | 0 | 1 | +24.9 | 124,892 | +16.0 | +17.5 | +17.8 | +7.4 % in 4 trades |
| 2026-11-12 | 1 | 1 | 0 | 1 | +1.1 | 101,131 | +1.1 | -18.0 | +0.9 | +3.7 % in 3 trades |
| 2026-11-13 | 2 | 1 | 1 | 1 | -5.1 | 94,904 | +6.3 | -35.8 | -1.3 | -27.1 % in 3 trades |
| 2026-11-16 | 1 | 0 | 1 | 0 | -19.8 | 80,240 | +1.8 | -19.8 | -11.9 | -14.1 % in 1 trades |
| 2026-11-17 (expiry) | 3 | 2 | 1 | 0 | +26.5 | 126,455 | +8.2 | +17.1 | +31.3 | +281.3 % in 10 trades |
| 2026-11-18 | 6 | 4 | 2 | 0 | +32.4 | 132,354 | +22.0 | +7.5 | +7.4 | -22.2 % in 6 trades |
| 2026-11-19 | 3 | 2 | 1 | 0 | +19.3 | 119,318 | +6.4 | +12.0 | +19.0 | +15.2 % in 1 trades |
| 2026-11-20 | 3 | 3 | 0 | 0 | +75.6 | 175,566 | +68.9 | +23.1 | +74.4 | -31.5 % in 4 trades |
| 2026-11-23 (expiry) | 3 | 3 | 0 | 1 | +57.4 | 157,424 | +24.3 | +11.3 | +55.9 | -62.1 % in 30 trades |
| 2026-11-25 | 3 | 2 | 1 | 3 | +24.7 | 124,661 | +46.4 | +4.1 | +21.8 | +2.9 % in 10 trades |
| 2026-11-26 | 5 | 3 | 2 | 0 | +24.4 | 124,411 | +13.6 | +8.0 | +19.5 | -5.5 % in 7 trades |
| 2026-11-27 | 5 | 4 | 1 | 1 | +6.7 | 106,685 | +11.0 | +4.6 | +20.5 | +20.5 % in 5 trades |

## 10. Every trade of the account

19 October is listed for completeness and is not counted.

| Day | In → out | Book | Option | Paid → sold | Result % | Lots | Rs | Account after | Exit |
|---|---|---|---|---|---:|---:|---:|---:|---|
| 2026-10-19 | 09:27:47 → 09:28:51 | pullback | 23100 PE | 135.75 → 168.30 | +24.0 | 11 | +23,273 | 123,273 | TARGET |
| 2026-10-19 | 09:29:30 → 09:31:15 | pullback | 23050 PE | 124.50 → 107.80 | -13.4 | 15 | -16,282 | 106,991 | STOP |
| 2026-10-19 | 09:36:30 → 09:37:40 | pullback | 23000 CE | 154.90 → 183.80 | +18.7 | 10 | +18,785 | 125,776 | TARGET |
| 2026-10-19 | 12:04:14 → 12:55:19 | ORB | 23050 PE | 133.55 → 159.65 | +19.5 | 14 | +23,751 | 149,527 | BOOK at PDL 22913.8 |
| 2026-10-21 | 09:49:39 → 09:57:04 | pullback | 23000 CE | 203.80 → 183.90 | -9.8 | 7 | -9,054 | 90,946 | STOP |
| 2026-10-21 | 10:04:59 → 10:15:07 | ORB | 23050 PE | 192.20 → 211.10 | +9.8 | 7 | +8,600 | 99,545 | LOCK |
| 2026-10-21 | 10:35:14 → 11:05:14 | pullback | 23050 PE | 190.25 → 183.70 | -3.4 | 8 | -3,406 | 96,139 | TIME |
| 2026-10-21 | 11:07:12 → 11:19:24 | pullback | 22950 CE | 185.20 → 166.60 | -10.0 | 7 | -8,463 | 87,676 | STOP |
| 2026-10-22 | 09:39:44 → 09:43:15 | pullback | 22700 PE | 205.60 → 185.15 | -9.9 | 7 | -9,305 | 90,695 | STOP |
| 2026-10-22 | 10:17:32 → 10:23:59 | ORB | 22650 CE | 194.10 → 231.35 | +19.2 | 7 | +16,949 | 107,644 | BOOK at PDC 22738.5 |
| 2026-10-22 | 11:33:16 → 11:43:06 | pullback | 22700 CE | 184.50 → 165.85 | -10.1 | 8 | -9,698 | 97,946 | STOP |
| 2026-10-23 | 09:26:00 → 09:33:16 | pullback | 22850 PE | 179.15 → 215.15 | +20.1 | 8 | +18,720 | 118,720 | TARGET |
| 2026-10-23 | 09:43:02 → 09:45:51 | pullback | 22850 PE | 186.20 → 225.25 | +21.0 | 9 | +22,844 | 141,564 | TARGET |
| 2026-10-23 | 11:11:26 → 11:18:12 | pullback | 22550 PE | 168.00 → 151.00 | -10.1 | 12 | -13,260 | 128,304 | STOP |
| 2026-10-23 | 12:13:24 → 12:43:24 | pullback | 22550 PE | 171.30 → 187.45 | +9.4 | 11 | +11,547 | 139,852 | TIME |
| 2026-10-23 | 12:58:11 → 13:28:11 | pullback | 22500 PE | 156.20 → 158.00 | +1.2 | 13 | +1,521 | 141,372 | TIME |
| 2026-10-26 | 09:29:22 → 09:30:24 | pullback | 22600 PE | 179.40 → 162.45 | -9.4 | 8 | -8,814 | 91,186 | STOP |
| 2026-10-26 | 10:06:31 → 10:08:35 | ORB | 22650 CE | 177.65 → 212.75 | +19.8 | 7 | +15,970 | 107,156 | BOOK at 22700 22700.0 |
| 2026-10-26 | 14:18:07 → 14:48:07 | pullback | 22650 CE | 152.30 → 173.70 | +14.1 | 10 | +13,910 | 121,066 | TIME |
| 2026-10-27 | 09:28:03 → 09:43:50 | pullback | 22600 CE | 162.00 → 198.75 | +22.7 | 9 | +21,499 | 121,499 | TARGET |
| 2026-10-27 | 10:00:36 → 10:01:25 | ORB | 22700 CE | 121.30 → 145.00 | +19.5 | 15 | +23,108 | 144,606 | BOOK at PDH 22794.9 |
| 2026-10-27 | 14:15:01 → 14:15:49 | ORB | 22700 PE | 66.35 → 72.70 | +9.6 | 33 | +13,621 | 158,227 | LOCK |
| 2026-10-28 | 10:06:35 → 10:21:51 | ORB | 22600 PE | 242.20 → 267.30 | +10.4 | 6 | +9,789 | 109,789 | BOOK at 22500 22500.0 |
| 2026-10-28 | 10:47:08 → 10:55:53 | pullback | 22600 PE | 235.05 → 213.00 | -9.4 | 7 | -10,033 | 99,756 | STOP |
| 2026-10-28 | 12:43:55 → 13:00:02 | ORB | 22650 CE | 212.55 → 264.40 | +24.4 | 7 | +23,592 | 123,348 | BOOK at PDC 22762.7 |
| 2026-10-28 | 14:27:30 → 14:57:30 | pullback | 22750 PE | 193.80 → 197.70 | +2.0 | 9 | +2,282 | 125,630 | TIME |
| 2026-10-29 | 09:31:13 → 10:01:13 | pullback | 22650 CE | 194.80 → 224.10 | +15.0 | 7 | +13,332 | 113,332 | TIME |
| 2026-10-29 | 10:02:56 → 10:17:29 | ORB | 22750 CE | 169.50 → 195.75 | +15.5 | 10 | +17,062 | 130,394 | BOOK at 22800 22800.0 |
| 2026-10-29 | 10:58:29 → 11:28:29 | pullback | 22800 CE | 178.75 → 180.00 | +0.7 | 11 | +894 | 131,288 | TIME |
| 2026-10-29 | 12:59:02 → 13:29:02 | pullback | 22900 PE | 173.20 → 161.80 | -6.6 | 11 | -8,151 | 123,137 | TIME |
| 2026-10-30 | 09:48:06 → 09:51:56 | pullback | 22900 CE | 167.50 → 202.25 | +20.7 | 9 | +20,329 | 120,329 | TARGET |
| 2026-10-30 | 09:57:12 → 10:07:54 | pullback | 22900 CE | 170.40 → 153.30 | -10.0 | 10 | -11,115 | 109,214 | STOP |
| 2026-10-30 | 10:16:34 → 10:56:29 | ORB | 22950 PE | 164.20 → 130.80 | -20.3 | 10 | -21,710 | 87,504 | STOP |
| 2026-10-30 | 11:13:21 → 11:58:37 | ORB | 22950 CE | 160.65 → 223.20 | +38.9 | 8 | +32,526 | 120,030 | BOOK at 23100 23100.0 |
| 2026-10-30 | 14:16:13 → 14:23:42 | pullback | 23050 PE | 129.75 → 116.50 | -10.2 | 14 | -12,058 | 107,972 | STOP |
| 2026-11-02 | 09:25:08 → 09:41:03 | pullback | 23150 CE | 165.45 → 198.80 | +20.2 | 9 | +19,510 | 119,510 | TARGET |
| 2026-11-02 | 10:26:46 → 11:47:20 | ORB | 23250 CE | 133.40 → 107.10 | -19.7 | 13 | -22,224 | 97,286 | STOP |
| 2026-11-02 | 13:15:37 → 13:19:24 | ORB | 23250 PE | 130.65 → 104.35 | -20.1 | 11 | -18,804 | 78,482 | STOP |
| 2026-11-02 | 13:20:25 → 13:32:49 | pullback | 23300 PE | 120.00 → 143.60 | +19.7 | 10 | +15,340 | 93,822 | TARGET |
| 2026-11-03 | 09:28:07 → 09:31:18 | pullback | 23550 CE | 105.00 → 94.40 | -10.1 | 14 | -9,646 | 90,354 | STOP |
| 2026-11-04 | 10:50:58 → 10:59:09 | pullback | 23900 PE | 202.05 → 240.80 | +19.2 | 7 | +17,631 | 117,631 | TARGET |
| 2026-11-05 | 09:36:46 → 09:41:21 | pullback | 24400 PE | 183.05 → 163.80 | -10.5 | 8 | -10,010 | 89,990 | STOP |
| 2026-11-05 | 12:36:44 → 13:32:24 | ORB | 24400 CE | 160.25 → 193.90 | +21.0 | 8 | +17,498 | 107,488 | BOOK at 24500 24500.0 |
| 2026-11-06 | 14:08:58 → 14:30:57 | pullback | 24750 CE | 185.45 → 223.30 | +20.4 | 8 | +19,682 | 119,682 | TARGET |
| 2026-11-11 | 09:25:20 → 09:55:20 | pullback | 25300 CE | 270.00 → 282.15 | +4.5 | 5 | +3,949 | 103,949 | TIME |
| 2026-11-11 | 12:39:29 → 13:47:35 | ORB | 25350 PE | 263.30 → 317.00 | +20.4 | 6 | +20,943 | 124,892 | BOOK at 25200 25200.0 |
| 2026-11-12 | 10:10:16 → 10:40:16 | pullback | 25300 CE | 234.50 → 237.40 | +1.2 | 6 | +1,131 | 101,131 | TIME |
| 2026-11-13 | 10:19:32 → 10:45:28 | pullback | 25150 CE | 183.25 → 218.70 | +19.3 | 8 | +18,434 | 118,434 | TARGET |
| 2026-11-13 | 14:03:59 → 14:55:14 | ORB | 25150 PE | 176.80 → 140.60 | -20.5 | 10 | -23,530 | 94,904 | STOP |
| 2026-11-16 | 10:46:48 → 11:05:12 | ORB | 25300 PE | 151.20 → 120.80 | -20.1 | 10 | -19,760 | 80,240 | STOP |
| 2026-11-17 | 09:35:05 → 09:39:49 | pullback | 25400 PE | 113.25 → 102.20 | -9.8 | 13 | -9,337 | 90,663 | STOP |
| 2026-11-17 | 09:42:42 → 09:45:17 | pullback | 25250 CE | 109.40 → 131.85 | +20.5 | 12 | +17,511 | 108,174 | TARGET |
| 2026-11-17 | 10:08:16 → 10:18:10 | ORB | 25300 CE | 109.55 → 128.30 | +17.1 | 15 | +18,281 | 126,455 | BOOK at 25400 25400.0 |
| 2026-11-18 | 09:25:45 → 09:27:11 | pullback | 25300 CE | 204.15 → 182.80 | -10.5 | 7 | -9,714 | 90,286 | STOP |
| 2026-11-18 | 09:32:05 → 09:41:53 | pullback | 25400 PE | 220.60 → 266.85 | +21.0 | 6 | +18,038 | 108,323 | TARGET |
| 2026-11-18 | 09:57:59 → 10:27:59 | pullback | 25350 PE | 203.30 → 218.80 | +7.6 | 8 | +8,060 | 116,383 | TIME |
| 2026-11-18 | 12:30:11 → 13:10:45 | ORB | 25250 PE | 196.00 → 212.45 | +8.4 | 9 | +9,623 | 126,006 | LOCK |
| 2026-11-18 | 13:16:54 → 13:46:54 | pullback | 25250 PE | 203.45 → 218.80 | +7.5 | 9 | +8,980 | 134,986 | TIME |
| 2026-11-18 | 14:37:30 → 15:00:00 | pullback | 25200 CE | 191.85 → 187.80 | -2.1 | 10 | -2,632 | 132,354 | TIME |
| 2026-11-19 | 09:36:38 → 09:38:39 | pullback | 25200 PE | 168.20 → 151.80 | -9.8 | 9 | -9,594 | 90,406 | STOP |
| 2026-11-19 | 10:00:01 → 10:01:37 | ORB | 25250 CE | 156.65 → 177.20 | +13.1 | 8 | +10,686 | 101,092 | BOOK at 25300 25300.0 |
| 2026-11-19 | 10:26:49 → 10:50:58 | pullback | 25200 CE | 175.15 → 210.20 | +20.0 | 8 | +18,226 | 119,318 | TARGET |
| 2026-11-20 | 09:26:17 → 09:43:57 | pullback | 25350 CE | 158.60 → 191.70 | +20.9 | 9 | +19,364 | 119,364 | TARGET |
| 2026-11-20 | 10:20:53 → 10:25:07 | pullback | 25400 CE | 159.55 → 191.10 | +19.8 | 11 | +22,558 | 141,922 | TARGET |
| 2026-11-20 | 10:37:47 → 11:55:56 | ORB | 25500 CE | 135.25 → 167.60 | +23.9 | 16 | +33,644 | 175,566 | BOOK at PDH 25595.2 |
| 2026-11-23 | 09:27:25 → 09:32:11 | pullback | 25850 PE | 206.85 → 247.95 | +19.9 | 7 | +18,700 | 118,700 | TARGET |
| 2026-11-23 | 09:59:41 → 10:07:32 | pullback | 25750 PE | 163.80 → 195.05 | +19.1 | 11 | +22,344 | 141,044 | TARGET |
| 2026-11-23 | 10:51:49 → 11:05:39 | ORB | 25650 PE | 134.40 → 150.15 | +11.7 | 16 | +16,380 | 157,424 | LOCK |
| 2026-11-25 | 09:25:58 → 09:30:54 | pullback | 25700 CE | 239.45 → 286.35 | +19.6 | 6 | +18,291 | 118,291 | TARGET |
| 2026-11-25 | 10:18:45 → 11:02:21 | ORB | 25750 CE | 265.55 → 355.55 | +33.9 | 6 | +35,100 | 153,391 | BOOK at 25900 25900.0 |
| 2026-11-25 | 13:10:51 → 13:31:02 | ORB | 25750 PE | 273.35 → 218.10 | -20.2 | 8 | -28,730 | 124,661 | STOP |
| 2026-11-26 | 09:30:32 → 09:42:19 | pullback | 25850 PE | 226.30 → 272.50 | +20.4 | 6 | +18,018 | 118,018 | TARGET |
| 2026-11-26 | 09:51:12 → 09:54:56 | pullback | 25850 PE | 235.75 → 211.95 | -10.1 | 7 | -10,829 | 107,189 | STOP |
| 2026-11-26 | 10:18:19 → 10:29:20 | ORB | 25850 CE | 216.80 → 234.35 | +8.1 | 7 | +7,985 | 115,174 | BOOK at 25900 25900.0 |
| 2026-11-26 | 11:54:12 → 12:14:55 | pullback | 26000 PE | 232.45 → 209.85 | -9.7 | 7 | -10,283 | 104,891 | STOP |
| 2026-11-26 | 13:19:13 → 13:34:06 | pullback | 25950 PE | 215.15 → 258.05 | +19.9 | 7 | +19,520 | 124,411 | TARGET |
| 2026-11-27 | 09:33:50 → 10:03:50 | pullback | 25900 PE | 193.00 → 199.85 | +3.5 | 7 | +3,117 | 103,117 | TIME |
| 2026-11-27 | 10:25:19 → 10:40:18 | ORB | 25850 PE | 190.40 → 199.25 | +4.6 | 8 | +4,602 | 107,719 | LOCK |
| 2026-11-27 | 11:38:54 → 12:01:57 | pullback | 25750 PE | 185.30 → 164.60 | -11.2 | 8 | -10,764 | 96,955 | STOP |
| 2026-11-27 | 12:05:52 → 12:35:52 | pullback | 25650 CE | 178.65 → 179.25 | +0.3 | 8 | +312 | 97,267 | TIME |
| 2026-11-27 | 12:41:57 → 13:11:57 | pullback | 25750 PE | 188.20 → 208.90 | +11.0 | 7 | +9,418 | 106,685 | TIME |
