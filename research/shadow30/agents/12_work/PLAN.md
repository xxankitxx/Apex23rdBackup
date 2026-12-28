# Agent 12, plan. Written 24 Dec 2026 before any idea's result was seen.
Seen before writing: books.csv, the reason-of-sale table, docs/191, books25dec 14.md and 17.md (known: nothing before costs, main books do not beat controls).

Bench: apex/engine/gen2.py (unchanged code) fed from the per-second tapes in data/research/fastlab gives every signal again on 46 days (16 early ones too).
Exact inputs: future's mid, heavyweight prices. Approximate: flow sign (from mid ticks, no last price) and depth (best level). So ctl_mr, ctl_price_ind,
ctl_breadth, n06_lead should come back nearly the same; n01/n02 flow books only roughly. The match with the live trades is reported.
Real trades are used for the 30 sessions; rebuilt signals for the 16 early ones; one-second futures (hist1s, 474 sessions) and minute option bars for the
two books that need price only (30-s fade, 60-s turn).
All re-sold trades: buy at the ask, sell at the bid one second after the reason, 0.30 % charges. One position at a time per book.

Question 0 (description, not a rule): signed future's move 1, 5, 15, 30 min after each signal, against random times on the same day with the same sides.
Break-even: about 0.52 % of premium / delta = about 1.7 Nifty points at a 160-rupee option.

Ideas (8, at most 3 settings each). Strength cuts use only EARLIER sessions of the same book (causal), so no hindsight threshold.
1 STRONGEST FEW. Costs are fixed, a bigger push should leave a bigger reaction. Keep only signals in the top 1/2, 1/5, 1/20 of strength
  (mr: 30-s move; ctl_price: 60-s move; flow: |z|; breadth: share; relax: peak displacement; absorb: expected move; n06_lead: leader's move).
2 HOLD LONGER. Books sell after 1 to 2 minutes, a move worth 0.5 % needs time. No points target or stop: sell after 5, 15, 30 min, or at -10 %.
3 OTHER SIDE. Books that lose before costs may be reading the crowd's last push. Buy the opposite option at the same second, same sale rule mirrored. 1 setting.
4 TWO AGREE. Independent readings (price turn, flow, breadth, relax/absorb/lead) on the same side within 30, 60, 120 s: an ADDED book, one trade per agreement.
5 WAIT AND SEE. Buy 30, 60, 120 s after the signal only if the future has moved the trade's way since. Costs entry price, drops duds.
6 CHEAP OPTION. Cost in Nifty points = 0.52 % x premium / delta; small when premium is small. Keep trades with premium <= 120, 80, 50.
7 STRONG AND LONG. Top 1/5 strength and hold 5, 15, 30 min (1 and 2 together, the owner's question).
8 NO EARLY SALE. n01_absorb, n01_release, n02_relax, n06_lead sell on a "reason gone" test within a minute or two; on noise that is a coin toss that pays the spread. Drop it. 1 setting.
Control for each: the same rule on random times/sides the same days (number of trades matched), and dropping the same number of trades at random for filters.

Added 24 Dec, AFTER seeing question 0 (so it is not an idea chosen in advance): the breadth and lead books' signals are worth +1.1 and +4.4 future points in the first MINUTE and nothing more later.
Idea 2 therefore gets a fourth setting, 1 minute, marked 'seen first' everywhere. It goes over the 3-setting limit; it is reported, not hidden.

Correction 25 Dec 00:40: first run let the rebuilt and random trades buy dying options late on expiry days (prices of 1 to 25 rupees). The live books never do: none under 30 rupees, none after 14:45 on an expiry day.
Same two limits put on every rebuilt and random trade, random copies raised from 1 to 3, everything run again. The ideas and settings did not change.

Added AFTER the two-year result: over two years the strongest 1 in 20 of the 60-second turns moved +1.1 / +1.5 future points in 1 / 5 minutes, about its cost. Checked on our 46 days with holds of 5, 15, 30 min, marked 'seen first' (idea 7b).
