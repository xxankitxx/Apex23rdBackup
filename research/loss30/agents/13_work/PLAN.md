# Agent 13 plan. Written before any rule result (25 Dec)
Seen before writing: last night's report 13, the description of the books, and fifths of all trades by each saved entry fact (so ideas 3 and 5 are NOT blind: options up most in the last 30 s did best, buys printed below the middle price did worst).
Not repeated: HOLD, STRONG, AGREE, SIDE, FLOOR, TREND, CONFIRM, RUN.
Trades are bought at the ask of the recorded second, sold at the bid one second after the rule speaks, 0.30 % charges. 8 books, 3 settings each.
1 CAP: skip when the ask at the buy is more than 0.1 / 0.3 / 0.6 % above the price at the signal. Why: no book here checks the price it pays.
2 LIMIT: do not pay the ask; bid the signal second's buyer price for 10 / 20 / 40 s, no fill = no trade; same sale second as recorded, or the trade is dropped when the fill comes after it. Why: costs are the whole loss and the spread is 40 % of them.
3 BURST: buy only when the option is already up 4 / 6 / 8 % in 30 s. Why: the only trades with a move bigger than the cost; the reverse of a "refuse dear" check. Two years: stand-in on minute bars.
4 LEAN: buy only when buyers are at least 50 / 60 / 70 % of the quantity shown at the option's best prices. Why: more buyers waiting than sellers.
5 TICKING: buy only when the option's middle price rose at least 0 / 0.3 / 0.6 % in the last 5 s. Why: refuse a price falling at that second.
6 WIDE: +/-8, +/-10, +/-15 % in place of the book's own exit, at most 10 minutes. Why: the -5 % stop sits inside the option's normal wobble. (HOLD had no target; this keeps one.)
7 INDEX SAYS SO: ignore "reversed" and "forecast gone" sales until Nifty is also 3 / 5 / 8 points against the trade; own target, stop and clock stay. Why: those sales are most of the straight losers and the reading flips by itself.
8 NEVER UP: sell at 20 / 40 / 60 s if the buyer's price has not once been above the price paid. Why: straight losers never are.
Controls: filters 1,3,4,5 = same number dropped at random (2000 draws); 2 = the same rule on random times; 6,8 = same exit on random times and sides; 7 = selling the same trades at random times is not the same thing, so random times with the matched delay.
Verdict per BRIEF. Any gain that is only fewer trades is called that.
## Added after results were seen (not blind)
Idea 3 looked good on the three forecast books, so it was attacked: 5 and 7 %, buying 0 to 3 s later, one position at a time, bursts with no signal, and every saved forecast in the same state (fc2.py). It failed the last one.
