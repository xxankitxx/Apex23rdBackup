# Plan, written 25 Dec before any result
Data: every distinct trade of the trading books (practice accounts and random_entry left out of learning; random_entry is scored as a control). Wrong-range spot_orb45 days (25 Nov, 1, 8, 10 Dec) dropped.
Two sets of facts. WIDE = all readings photographed at the signal (weather_trig, about 330; exist from 9 Nov, 32 days). NARROW = signal, edge, level room, tape price facts (all 46 days).
Left out on purpose: everything written after the buy (best_*, peak_*, lock_*, trail, exit, hold, sr_breaks, dip*, t_peak, low_bid, after10, stop state, conviction chips), engine and saving speed, reconnects, history length and rule version (they only tell the date).
Forward only: for day D train on all days before D. First judged day: 26 Nov for WIDE (11+ training days), 12 Nov for NARROW. Rows weighted 1 / number of buys on the same side within 60 seconds on that day, and each day counts the same.
Models: logistic (standardised, C 0.01, capped at 1-99 %) and HistGradientBoosting (depth 3, 150 rounds, rate 0.05, leaf 200). No tuning.
Account: at each signal while free, buy when the score is above the q-th percentile of the TRAINING scores, own book's exit, all-in, one at a time. q = 50, 80, 90. Tie in one second: highest score.
Controls: the same scores shuffled inside each day (500 times); the same number of random picks each day (500); live pair (apex_edge > orb_right); apex_edge alone.
Ideas
1 WIN: learn "made money after costs". Reason: the owner's direct question.
2 STRAIGHT: learn "never 1 % up, lost", buy the lowest scores. Reason: half the losers are of this kind; if entries are wrong from the start, the start should show it.
3 SIZE: learn the result itself (capped at -20/+40). Reason: a win model prefers small quick profits; money needs size.
4 SAME EXIT: learn the result under one and the same exit for all (+20 / -10 / 30 min), so the model cannot simply learn which book sells early. Reason: separates knowledge of the entry from knowledge of the exit.
5 BOOK KNOWN: idea 3 plus the family of the book and its past average. Reason: a chooser of books, which is what a conductor is.
6 LIVE PAIR VETO: idea 3's score refuses the worst 20 / 35 / 50 % of the live pair's signals.
7 SINGLE FACTS: each fact alone, chosen on odd days, judged on even days and back. Reason: a model can drown a simple true fact.
8 PLANT: hidden rules of known size (+1, +2, +4 % a trade on about a fifth of signals, defined by two real facts) are added to the results; does the same code find them?
Extra look, not a new idea: WIDE judged by leaving out one block of days at a time (uses later days, so more generous), to see whether more training data would help.
Verdict rules: BRIEF.md.
Change before any result (speed only, the machine is shared by 27 agents): models are retrained every 3 judged days (always on earlier days only), planted runs every 7; boosting looks at a random fifth of the facts at each split (max_features 0.2). The index-future price level was removed because it only tells the date.
Second speed change (the laptop needed 30 s of processor time per fit), before any score was looked at: 48 bins in boosting; planted rules with boosting only for the first three rules at +2 and +4 %, logistic/ridge for all eight at all sizes; the 'leave a block out' look with boosting only for SIZE.
Seen after the first logistic results: the WIN score sorts winners (0.56) but not money. Follow-up check, written before running it: is that knowledge of the signal or only of which book sells early? Test = the same score judged inside one book and one day at a time, and the score of a model that knows nothing but the book's past win rate. Not a new trading idea.
Boosting also run at +1 % (added after seeing that +2 and +4 were found); six rules instead of eight for time.
Extra setting, declared: "top 2 %" (threshold = 98th percentile of the scores given on earlier judged days), because 25 trades a day against the pair's 3 is an unfair comparison. Its best line (SAME, ridge: +1.0 % a trade) is attacked in chal.py: neighbouring levels, the narrow facts, the leave-out version, and the best of all model accounts under shuffled scores.
