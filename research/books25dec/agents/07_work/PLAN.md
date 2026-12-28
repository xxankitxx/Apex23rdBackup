# Plan, written before any result (24 Dec evening)
Question, not a trading rule. No rule ideas are tried.
Per closed trade of every book in data/paper/<day>.json:
- RULE  = own record: exit/entry-1 (ret_pct), no charges.
- HONEST = bought at saved entry_ask, sold at saved exit_bid, all-in whole lots on the book's cash (buy charges must fit), charges = summit_entry.fees
  (Rs 20 per slice, 0.03563 %, GST 18 %, STT 0.15 % on sale, stamp 0.003 % on buy), slices by config.slices(q, day). Cash starts Rs 1,00,000 each day and rolls on.
- Bad saved quote (missing, 0, ask<bid, or over 10 % away from the print): use tape quote of the same second; else count as unpriced, leave at rule price less charges.
- CROSS-CHECKS: tape quote at the same second, and tape quote 2 s after (saved quotes can be ~2 s old, agent 05).
- DEPTH: price beyond the best quote is known only where the trade stored a full-size sweep (depth_buy/depth_sell, true fills). Fit extra cost by quantity / best size there; apply to all as a separate column.
Trades marked `adjustment` are left out. Power-cut and feed-drop trades of 24 Dec: totals shown with and without.
Outputs: per book sum of day %, winners, flips, rank by both; same for daily leaders (top 3), learning report's challengers, the seven-test standard (score.py), KILL replacement pick, prob_record.
Declared before: a "material" rank change = book moves in/out of the top 10, or sign of its total changes.
