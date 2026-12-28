# Which account would have made the most money live, with the fewest losing days? (23 Dec 2026)

Everything here comes from what the live engine itself recorded during live sessions: each book's own closed trades
(`data/learning/days.jsonl`, 167 names, 46 sessions, 48,674 trades) and the live account's journal. No tape, no replay, no fastlab.

**How the test works.** An all-in account holding one position at a time is rebuilt from the books' own live trades: it can take a
book's trade only if it is flat at that trade's entry time, holds it to that trade's own exit, and earns that trade's return.
Each day starts fresh; "1 lakh compounded" strings the days together. Three price bases are shown and always labelled:
**rule price** (what the book recorded, no charges), **ask/bid** (the engine's own at-ask/at-bid figure where it kept one, rule price for the rest),
and **with cost stand-in** (0.35 % taken off every trade - a guess standing in for charges and slippage, not a measurement).
All days are before 23 Dec, so none is at true fills.

## The short version

**The live account, same 30 days (9 Nov-22 Dec): 17 losing days of 30, 185 trades, +97.4 % summed, 1 lakh -> 27,693 at rule prices
(14,312 with the cost stand-in).** (Compounding the trades' own returns; the journal's whole-lot capital figure is 31,781.)

**1. Picking books by their past record does not work.** 72 ways of choosing the pool from prior days only were fixed in advance and run forward
day by day (section 2). The middle one turns 1 lakh into 21,516. Only 9 of 72 end above 1 lakh at rule prices, 2 with the cost stand-in,
and 2 after removing their own two best days. An account that picks ONE book at random each morning beats the live account in 195 of 300 runs,
and only 3 of the 9 one-book recipes beat the middle random account. A book's profit rank in one half of the days says nothing about the other half
(rank correlation -0.04 on odd against even days; -0.34 first half against second half - the order partly reverses; of the ten best books of the first half,
one made money in the second). Any design that says "follow whatever has been winning" fails on days it has not seen.

**2. One exception shows up every way the data is cut: apex_edge, with the Opening range (spot_orb45) beside it.**
- The best of the 72 recipes ("the one book with the best share of winning days over the last 15 sessions") is the best only because from 23 Nov
  it held apex_edge on 19 of 20 days: 6 losing days of 30, 114 trades, 1 lakh -> 4,23,253 (2,84,424 with cost stand-in), better than live on 21 days, worse on 9.
  Its nearest neighbours (10-day and all-day look-backs) end at 1,45,077 and 35,444, so the recipe is luck-sensitive; the book is the finding. Tomorrow that recipe would pick spot_dc12_t12_r002, not apex_edge.
- apex_edge is one of only two pattern books in the top ten on both odd and even days (the other, t28_fill, does not survive the cost stand-in). Alone as the account: 5 losing days of 30, 72 trades,
  1 lakh -> 9,70,139 (7,58,200 with cost stand-in); 1 losing day of 15 in the first half, 4 of 15 in the second.
- **apex_edge > spot_orb45 as the whole account: 9 losing days of 30 (live 17), 93 trades (live 185), +398.1 % (live +97.4 %),
  1 lakh -> 15,57,393 at rule prices, 13,29,353 at ask/bid, 11,30,433 with the cost stand-in. Better than live on 22 days, worse on 6, same on 2.**
- This pair was first named as the live pool on 28 Nov, so the 17 days from 30 Nov are days the choice had not seen:
  **5 losing days against live's 11, 50 trades against 89, 1 lakh -> 2,69,965 (2,26,876 with cost stand-in) against live's 24,581; better on 12 days, worse on 3.**
  Caution: one trade (Opening range, 8 Dec, +92.6 %) is a large part of that; without the pair's two best days those 17 days end at 94,320 - about flat, where live without its two best ends at 11,293.

**3. The Leader (ts_c20_9y / c20_9y) is what makes the losing days deep.** Today's pool with no rules (ts_c20_9y, spot_orb45, apex_edge, noise_brk):
16 losing days, 224 trades, 1 lakh -> 2,08,170 over 30 days, but 13,206 over 2-22 Dec. ts_c20_9y alone over 2-22 Dec: 12 losing days of 15, 1 lakh -> 8,240.

**4. "Rest a book after its 2nd loss of the day" helps - but not because losses tell us anything.** It raised the compounded result in 65 of 72 recipes
and in both halves of the period, and took today's pool from 16 losing days to 12 and from 2,08,170 to 10,88,449. But resting a book after its 2nd WIN, or simply
keeping only its first 3 trades of the day, does exactly as well (section 7e). The honest reading: most books have no edge per trade, and all-in every extra
coin-toss trade pulls the compounded figure down; the Leader's trades after its 2nd loss came to -46.5 % on 84 trades. The rule cuts trades by about 40 %.
On apex_edge it hurts (its 10 trades after a 2nd loss made +68.0 %).

**5. More trades: the live record does not offer them for free.**
- The live account passed up 99 signals because it was holding something; the books took them and they summed to -28.4 % (42 won). The one useful group:
  apex_edge skipped 7 times while the Leader was held, +51.4 %.
- Closing the held trade to switch to a higher-ranked book's signal: over the 54 multi-book recipes it adds 52 trades and changes the sum by -3.0 % on average;
  on today's pool it takes 2,08,170 down to 63,825. The held contract's price was on record for 2,190 switches and not for 639 (23 %), which were skipped.
- Putting the shorter-holding book first: more losing days in 18 of 54 recipes, fewer in 1.
- Adding walk-forward-chosen fillers under the apex_edge > spot_orb45 core: 0 of 27 variants beat the core alone over 30 days (5 of 27 if fillers rest after their first loss).
- Skipping a book's losing time windows (set on prior days) helps 54 of 72 recipes; a per-book daily cap chosen on prior days does not (24 of 72); separate
  expiry-day pools raise the summed return and the trade count but not the losing days, and help only 33 of 72 with the cost stand-in.

## What I would put live tomorrow

**Pool and priority: apex_edge first, spot_orb45 second. Nothing else live. Both take every signal of their own when the account is flat - no refusal rules on them, no rest rule on apex_edge.**
About 3 trades a day.

**If more trades matter more than the December result:** add ts_c20_9y third and noise_brk fourth, each allowed to trade only until its own 2nd losing trade of the day
(apex_edge never rested). Over the 17 days from 30 Nov that is 94 trades instead of 50, 8 losing days instead of 5, and 1 lakh -> 1,44,541 (1,03,721 with cost stand-in)
instead of 2,69,965 - the extra trades cost money in December. Without the rest rule the same pool ends those days at 31,487.

**Confidence, in plain words.** That this beats the present live account: fairly confident - it wins on 22 days of 30, in both halves, and on the days after the pair was first chosen.
That it makes money from here: not confident. It is 30 days and 93 trades; December's profit is thin without two days; apex_edge's own December (+76.8 % on 36 trades, 16 won)
is much weaker than its November (+212.1 % on 36, 24 won); every figure is at rule prices and there is one day of true fills in existence. apex_edge's average trade (+4.0 %)
is about ten times the cost stand-in, which is why it survives costs where the Leader (+0.9 % a trade) does not.

## What could not be done

- No true-fill history: 23 Dec is the first day and was still running. The ask/bid column has no charges in it.
- The live account's refusal and entry rules (summit, plan/pressure) were not rebuilt; every simulated account here is a plain pool.
- Switching needs the held contract's price at that second; it was on record for 77 % of the cases only.
- ts_c20_9y has 25 of the 30 days on file and noise_brk 15, so "today's pool" is thinner in November than its name suggests.
- Books are near-copies in families, so 72 recipes are far fewer than 72 independent tries, and counts such as "65 of 72" overstate the evidence.
- In all, about 800 account variants were run (72 recipes, 360 recipe-and-rule pairs, 162 switching variants, 81 filler variants, 15 named designs in three periods, placebos).
  Sections 1-6 were fixed before looking. Section 7 was added after seeing them and is labelled so; the pair in "what I would put live" was not found by search - it is the pool the project notes record as chosen on 28 Nov, which is why its post-28-Nov days count as unseen.
- Hand check: the simulated account for 22 Dec and 8 Dec was compared line by line with the raw rows (`wf_handcheck.txt`); on 22 Dec the first skipped apex_edge signal (09:30) matches the `occupied` line in the live journal.

Files: `wf_cache.py` (slim copy of the live records), `wf.py` (sections 1-6), `wf2.py` (section 7), `wf_books.csv` (all 167 names), `wf_handcheck.txt`, `wf_results.json`.

