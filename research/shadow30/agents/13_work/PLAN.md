# Agent 13 plan. Written after the description of the books, before any rule result (24 Dec, night)
Seen so far: the eight books pay 0.52 % a trade (0.30 charges, 0.22 spread). Before costs they make -0.13 to +0.41 %.
## Questions that are not rules
Q1 Forecast: stated chance of +5 % first and of -5 % first against what happened, by band, by side, by day; pay after costs by band.
Q2 Arithmetic: at the buying line (0.048) what does a trade earn if the forecast is exactly RIGHT? 5 % x 0.048 = 0.24 %, less 0.30 % charges.
Q3 s01_transmit against its control: signal or exit? Same exit for both, and the reversal exit alone.
## Rules, 8 ideas, 3 settings each. Same one-second tape, buy at the ask of the recorded second, sell at the bid one second after the rule speaks.
Pick on odd, judge on even, and the reverse; then the 16 early sessions (books have only 1-2 days there, 11 and possibly 10 Nov); then two years where possible.
1 HOLD: same buys, sell after 5 / 15 / 30 minutes (or -15 %); new signals while holding are missed. Why: the cost is fixed, a longer move is larger. All 8 books. Control: random times and sides.
2 STRONG: only the strongest half / quarter / tenth of the book's own signals (cut taken from the 30 days; for the odd/even check from the picking half). Why: a real signal pays more when stronger. All 8. Control: drop the same number at random.
3 AGREE: only when another KIND of signal (stock basket / forecast / price move) bought the same side in the last 60 / 120 / 300 s. Why: independent readings. All 8. Control: random drop.
4 SIDE: the forecast buys calls 85 % of the time. Compare each side's forecast with its own average of the last 10 / 30 / 60 minutes and buy when it is 0.048 above that. Why: a standing tilt is not news. p02_clock. Control: the same sampler with the plain forecast, and a random side.
5 FLOOR: buy only at a stated lead of 0.08 / 0.10 / 0.15. Why: Q2, below about 0.06 even a perfect forecast loses. p02_clock. Control: as 4.
6 TREND: only when Nifty moved the trade's way over the last 5 / 15 / 30 minutes. Why: a burst inside a larger move continues. All 8. Control: random drop and random entries.
7 CONFIRM: after an s01_transmit or s03_recruit signal wait up to 60 s; buy when Nifty has moved 3 / 5 / 8 points the trade's way, else no trade. Why: both say "the index has not answered yet"; buy when it answers. Control: random times.
8 RUN: replace the 12-point target by 20 / 30 / none, stop 10 Nifty points, at most 10 minutes. Why: burst entries that win are capped at +3.6 % while stops cost 5.5 %. Four s books. Control: random times.
Nifty points are read on the index here; the books read the future.
Verdict rule: BRIEF point 6. A gain that only comes from trading less in a losing book is called that.
