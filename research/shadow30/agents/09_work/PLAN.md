# Agent 09, written 24 Dec 2026 BEFORE any rule result (I had only seen the plain description of the books: desc.py)
Eight ideas, at most three settings each. "Tape" = one-second prices; "bench" = two-year minute bars before 17 Oct 2026.
1. SQ-FAIL (sq_expand, exit). Reason: the buy says "the quiet box has broken". If Nifty goes back into the box the break has
   failed and the premium only decays. Sell when Nifty (5 s smoothed) is back past: a) the broken edge by 5 points, b) the box
   middle, c) the far edge. Control: same exit put on random_entry with the box of its own last 15 minutes.
2. SQ-MORE (sq_expand, added trades). Reason: three conditions were fixed before any result; each may be tighter than the idea
   needs. a) box up to 0.8 of typical (0.6), b) 10-minute box (15), c) day moved 0.10 % (0.15). Control: same number of buys at random
   times and sides on the same days with the same exits.
3. FB-MORE (rev_fbreak, added trades). Reason: a failed break of a level others watch is what is bought; a level need not be 20
   minutes old and it exists on expiry days too. a) level 10 minutes old, b) expiry days allowed, c) yesterday's high and low as levels too.
4. NB-AGAIN (noise_brk, added trades). Reason: on a trend day the trail sells the first leg, and the book then waits until Nifty comes
   back inside the band, so it misses the rest. Buy again when Nifty, still outside, closes a minute at a new day extreme at least
   a) 5, b) 15, c) 30 minutes after the sale.
5. CH-RENT (ch_break, filter). Reason: "gamma rent" 1.00 means the movement just pays the decay, before costs. Ask for
   a) 1.25, b) 1.5, c) 2.0. Control: drop the same number at random.
6. ADV-REPEAT (adv_expand, filter on repeats). Reason: after a losing buy the move failed; another buy of the same side is a new
   fact only if Nifty has passed the best point of the losing trade. Need it beyond by a) 0, b) 5, c) 10 points. Control: random drop.
7. ADV-BOX (adv_expand, filter; the text's own rule, first described by books25dec/17.md, never put through odd/even). Score's box
   part must be there: a) range 15 min <= 60, b) <= 48, c) <= 48 and last 5 min <= 65 % of it. Control: random drop.
8. ITM-HOLD (itm_vw, waiting). Reason: the three readings flip around their averages, and a flip costs a trade. Reading must hold
   a) 2, b) 3, c) 5 minute closes. Two-year expiry days decide; three live days cannot.
summit_turn, ec_noise_brk: description only (4 and 7 days).
