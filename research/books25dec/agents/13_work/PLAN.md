# Agent 13, sold too early. Part A written before any result (only the counts of reasons, config and reports 08, 10, 11 were read).
A holder at the sale owns the option at the BID. Keeping it costs nothing extra: the one sale is only later. So the value of waiting = bid later / bid at the sale - 1.
Measure for each sale, base = bid one second after the sale: END = bid after 5, 10, 30 minutes; AVERAGE = mean bid over those minutes. Highest price is shown once, as hindsight.
Control 1 (as ordered): the same measure over ALL seconds of the same contract and day from 09:20 (every possible random sale, so no draw noise).
Control 2: only seconds from the buy onward (control 1 contains the rise before the buy, which the book could not have held through).
Excess = sale - control. Positive excess = sold before a recovery, worse than random.
Dropped: quote older than 15 s at either end; end past 15:25; 24 Dec 12:33:28-12:50:33 and 14:48:06-14:50:31, 13 Nov 11:30-12:23 inside the window.
Distinct sales: inside a family and reason, same contract sold within 60 s counts once. Accounts (conductor*, trial*) left out: copies.
Ranges: whole days drawn again 4,000 times (95 %). Many cells: about 5 % will look special by chance; a cell counts only if odd and even days agree.
Part B (at most 5 changes) is written below after Part A and before any money result.

## Part B, written after Part A and before any money result. Five changes, ONE setting each, nothing searched.
Part A says: no reason is followed by a rise that beats random in both halves. Targets, small +2 % locks, stall locks and profit locks are followed by falls or nothing. Places with any positive average after
the sale: Opening range's -10 % stop (9 sales), index trails on expiry days, -10 % stops in the first 5 minutes, Pullback stops at 30 minutes. The rules go there, plus the two the task names.
C1 LONGER CLOCK: Pullback's 30-minute limit becomes 60 (target +20, stop -10, 15:00 stay). Books: apex_edge, edge_bracket_only/edge_gate_only.
C2 WAIT AT THE STOP: at the -10 % stop do not sell; sell at the first of: back to -5 %, down to -15 %, 5 minutes. Books: Pullback, Opening range, edge books, spot_ft_prem10, t28.
C3 LET THE TARGET RUN: at +20 % keep it; sell when the bid is 5 points (of the buy price) under its best since, or 30 minutes after, or 15:00. Books: Pullback, edge books, ft_prem10 (its +10), t28.
C4 WAIT AT THE INDEX TRAIL: hold up to 5 minutes more, out at once if the bid is 10 % under the sale price. Books: breakout, index pullback, Leader, random_entry. Expiry days shown apart.
C5 OPENING RANGE WITHOUT THE -10 % STOP (hard stop -20 %, range stop, level, lock, 15:00 stay).
Decisions on the bid, act one second later at the bid. Gain = points of the buy price against the recorded sale at the bid. No extra cost: still one sale.
Also counted: how many held trades would still be open when the same book (or the other live book) bought its next trade, and what that next trade made.
Two years: C1, C2, C3 on Pullback, C2 and C5 on Opening range (study M's rebuilt seconds). C2 acts within minutes of a price touch, so the same rule is run on taped days with true seconds and with rebuilt seconds to see the bias.
PASS = gain above zero on odd AND even days, range of whole-day draws above zero on the tape or two years, and same sign on both.

## C4 follow-up, written after b1.txt (C4 is the only change with a gain on odd and even days; it also gained on random_entry, so it would be about the trail, not the entries)
Setting unchanged (5 minutes, 10 % cut). a) one position a book: a trade the book bought while the old one is still held is struck out; whole-book result, book by book. b) books not in the plan's list, as a fresh check: premium_momentum,
the domino/RAW/m* books ("other"), adv_expand, ch_break. c) same waiting from a random second in the same contract and day, same 10 % cut. d) base = the sale second itself against one second later.
e) two years: a buy every 15 minutes (call and put at the money) with the 12-point index trail, then C4; and the breakout book's own entries. The same on taped days with true and rebuilt seconds.
