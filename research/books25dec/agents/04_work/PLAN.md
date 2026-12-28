# Agent 04 plan (written before results; 1 rule idea only)
(a) Fault: for every taped day compare the index at 09:15:00 with the first true pair forward; use the opens printed in the live noise_brk
    reasons and the ranges printed by orbfade to say on which days the live engine really used the index. Rebuild signals and trades of noise_brk with
    A) live open (index), B) first true forward, C) first true forward but book restarted at the real restart times. Same for orbfade range and rev_fbreak high/low, sq_expand open.
    Fix must be: fallback never enters D.fwd. Test must fail on today's code, pass on the patched copy.
(b) Entry quality, distinct trades per book: prem60, prem300, pos10, nifty60; mean result of price 30/60/120/300 s after; "reversed" = Nifty 5+ points against the
    trade within 120 s before 5+ points for it, and option bid 2 min later below entry. Control: same day, same side, contract nearest, random second within the 30 min AFTER the buy (fair, not hindsight), act one second later.
(c) Loss and give-back by exit reason, distinct trades.
(d) dc12 trail sales short of line: read raw records (best_spot, stop_spot) and spot high/low feeding.
Rule idea R1 (only one): family first-touch, refuse nothing; WAIT 60 s after the break and buy only if the index is still beyond the broken level. Judge odd/even days, count missed trades.
