# Task X — exits of the real live trades, re-run on the recorded prices

Read research/live23dec/BRIEF.md (rules) first. You write ONLY under research/live23dec/exits/. Read-only everywhere else. This is the one heavy job tonight: run it as ONE process at a time, stream the files (never load a day into memory), and print progress per day.

## Question
The owner's live account (9 Nov–22 Dec 2026, 185 closed trades; plus 23 Dec, 4 trades) lost on 17 of 30 days. Entries stay EXACTLY as they happened live. What would different EXIT rules have done to those same trades, on the prices that were actually recorded second by second? In particular: trades that reached +10…+18 % and ended as losers (29 trades, 11 losers, group −13 %) because the profit trail arms only at +18 %.

## Data
- The trades: data/paper/conductor_YYYY-MM-DD.jsonl (events "entry": time, t (epoch s), key like "NIFTY|OPT|2026-12-22|25450|CE", entry price, lots, book; "exit": time, t, exit, reason, ret_pct, pnl_rs). Exclude 2026-11-06 (test artefact). research/live23dec/ledger.py already loads these (reuse).
- The prices: data/ticks/YYYY-MM-DD.jsonl.gz, one per session (about 240 MB gz / 850 MB raw each). First lines: {"k":"meta",…}, {"k":"reg","d":[{"id":0,"key":"NIFTY|SPOT",…},{"id":1,"key":"NIFTY|FUT",…}, … each instrument with id, key, token, depth_token…]}, then packets like {"k":"p","t":<ns>,"d":[token, …fields…]}. Work out the packet layouts from the code that reads them — use `graphify query "tick tape reader"`, look at apex/feed_replay.py and apex/forecast_lab/tape.py (read, do not import if importing pulls in the engine; copying the small decode logic into your script is fine). You need, for each traded contract, a per-second series of last price, best bid and best ask (and bid size if present) from entry to 15:25, plus NIFTY spot.
- A day's tape may be in parts or missing; say which trades have no usable path.
- Sanity check FIRST on three trades: the recorded path at the entry second should be near the journal's entry price, and at the exit second near the journal's exit price. Report the differences for all trades (median, worst). If they do not match, stop and tell me why rather than producing numbers.

## Do
1. For every trade build the path (1-second grid, carry forward last quote, flag gaps > 10 s) and save a compact file per trade (research/live23dec/exits/paths/…). Record best premium, time of best, worst before best, worst after best.
2. Baseline: the actual exit (journal). Then evaluate these exit rules on each path, selling at the BID of the second the rule triggers (also report at last price), compounding per day all-in in trade order, a trade simply ends earlier or later — it must not overlap the next real entry (if a rule would hold past the next real entry time, close at that entry's second; count how often):
   a. Early floor: arm at A % best, floor F % — grid A in {5, 8, 10, 12, 15}, F in {0, 1, 3, 5} (F < A).
   b. Trailing giveback: after +A % best, exit when premium falls G % of the gain from best — A in {8, 10, 15}, G in {33, 50, 66}.
   c. Fixed target T in {8, 10, 15, 20, 30} with the actual stop otherwise.
   d. Tighter stop S in {5, 7, 10} (first touch of −S % at the bid).
   e. Time stop: exit at minute M if not above +X % — M in {5, 10, 20}, X in {0, 3}.
   f. Hold longer: ignore the actual exit and hold to the earlier of +20 %, −10 %, or 15:20 (shows whether the real exits cut winners).
   For each: trades changed, LOSING days (first), losing trades, sum of ret %, compounded 1 lakh, vs baseline; how many of the 45 trades that reached +18 % or more it cut short and what that cost.
3. HONEST CHECK, because every rule here is picked after looking: for the best 5 rules, (i) split by odd/even days and by first half/second half — does it beat baseline in both halves? (ii) leave-one-day-out: pick the best grid cell on all days but one, apply to that day, sum over all days. Report those numbers beside the in-sample ones and say plainly which rules survive.
4. By source book (c20_9y, ts_c20_9y, apex_edge, spot_orb45, noise_brk): the same for the best surviving rule(s) — especially apex_edge and spot_orb45, because from 24 Dec the live account follows only those two.
5. 23 Dec's four trades separately (true fills): what each surviving rule would have done to each (trade 3, the 25450 PE at 10:22, peaked +13.1 % and stopped at −10 %).
6. Write research/live23dec/exits/EXITS.md: plain language for a non-technical owner, losing-day counts first, every number labelled (rule price / at the bid), what survives the honest check, what does not, and ONE recommended setting for the early floor (arm %, floor %) with your confidence in plain words — or "none holds" if that is the truth.

Report back in under 500 words: the sanity-check result, the table of rules that survive with in-sample and held-out numbers, the recommended floor setting (or none), which trades/days had no usable path, the runtime, and anything unsure.
