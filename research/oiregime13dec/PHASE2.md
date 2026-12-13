# Phase 2: the Conductor's trades against your regimes (13 Dec 2026)

Your regime definitions are now FROZEN. Do not change labels.parquet. COMMON.md's hard rules still hold, except that
you may now read research/oiregime13dec/out/trades.parquet (nothing else about the trades).

The owner's question: how could your study have helped the current Conductor take a BETTER DECISION WHILE ENTERING?
The owner judges by profit and by the count of trades, wants more trades rather than fewer, and wants the count of
LOSING trades reported first, always. A rule that removes losers and winners alike is not a help.

## The trades (257, of which 115 lost; 36 sessions; today's rules of the four-book account applied to every day)
trades.parquet columns: day; kind (replay = fast replay fills to 27 Nov, live = live paper fills from 30 Nov);
book (ts_c20_9y = Leader, apex_edge = Pullback, spot_orb45 = Opening range, noise_brk = Breakout); side (CE = bought a
call, bets up; PE = bought a put, bets down); strike; trig_sec, sec_in, sec_out (seconds from 09:15:00); ret_pct
(return on premium, %); lost; reason (exit); hold_min; entry (premium); expiry_day; delta; why (the book's own text).
The system only BUYS options, all-in, one position at a time. Sum of ret_pct is the plain score; say counts with it.
Discovery trades: day <= 2026-11-20 (156 trades, 71 lost). Held-back: later days (101 trades, 44 lost).
The state a trade could have known is your label row at minute = floor(trig_sec / 60) of that day (as of that second
or earlier). Never use a later row for an entry decision.
Context: the Leader already has one OI rule (refuse a buy on a normal day when the largest opposing OI strike is
within 25 points ahead). Counted separately on 27 normal days: 13 trades refused, 7 would have lost, 5 won, 1 flat.

## Do, in this order
A. DESCRIBE. Join every trade to your state at entry. For each of your regimes and main state variables, split
   "with the trade's side / against it / neutral" where that has a meaning, and tabulate by book and overall: trades,
   lost, sum ret_pct, mean, discovery and held-back apart. This table is a deliverable even if it shows nothing.
B. PRE-REGISTERED. Before you look at any outcome, write down (in your script's docstring) how each "same sign in
   both samples" lead from YOUR phase-1 report would translate into an entry rule (refuse, or allow only, or prefer
   this side), then test exactly that on all trades, discovery and held-back apart.
C. SEARCH, honestly. On DISCOVERY trades only you may look for up to 10 further entry rules built from your causal
   state (write each down with its reason before testing; count them). Freeze. Apply each ONCE to the held-back
   trades. For every rule report, discovery and held-back apart: trades refused, LOSERS refused, winners refused,
   sum ret_pct of the refused, and the account's trades / lost / sum after the rule. Note that refusing a trade frees
   the account for a later one; you cannot replay that, so say it.
D. CHANCE. For each rule give the permutation result: refuse the same number of trades at random within the same book
   10,000 times; what share of random refusals did as well on held-back sum ret_pct? And a day-clustered interval.
E. MORE TRADES, not fewer. Is there a state of yours in which the trades taken did clearly better (so it could be
   shown on the trade card as a counted record), and is there any state at whose ONSET a buy in the regime's
   direction would have been a sensible new entry? For the second, use the forward F as the yardstick (move_15,
   move_30, move_60 after onset, discovery and held-back, with the price-only baseline at the same minutes); do not
   invent option fills.
F. ANATOMY. Take the 10 biggest losers and the 10 biggest winners of the held-back period and say, for each, what
   your money picture showed at entry and in the 30 minutes before, in one line each. Was anything there to see?

## Deliverables
- `trades_joined.parquet` in your folder: one row a trade (day, book, side, trig_sec, ret_pct, lost) plus your state
  columns at entry and one boolean column per rule (True = the rule would refuse the trade). I will recompute every
  number from this file, so it must be exact.
- Your scripts. Do NOT try to write a .md file (the harness refuses it): put the whole report in your final message,
  under 900 words, tables with counts, losers first, what failed stated as plainly as what held.
