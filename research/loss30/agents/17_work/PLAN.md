# Agent 17: plan, written before any result (25 Dec)
Main work = code audit. Dear is split into parts that a check could see at the time:
 move = ask at the fill over ask at the signal (paid for the wait); gap = ask at the signal over last trade at the signal (print was old or the gap wide);
 spread; run60 = option already up in the 60 s before; vol = volatility up 5 min or against the day's median; size = order against the quantity shown.
"Dear" cut for each part = worst fifth of distinct last30 trades (as facts.pkl); a check "exists" only if the code can refuse the buy.
IDEAS (patches I would propose; at most 3 settings; chosen on the reason, not on results)
 A Price-moved cap at the fill: lapse when the ask is 1 / 2 / 3 % over the ask at the signal. Reason: signal was for the old price; nobody checks again.
 B Spread cap 0.5 / 1 / 2 % at the signal, all books (rev_fbreak has 2 %). Reason: a certain cost.
 C Volatility check carried to the books that inherit it but skip it (c20_9y's 3.5 points over the day's median; settings 2.5/3.5/4.5). Reason: written for the family, lost in the port.
 D The existing "iv_late" warning (volatility up 8 % in 5 min) made a refusal in every book. One setting. Reason: it is computed on every purchase and refuses nothing.
 E "Buy back only cheaper" enforced at the fill, not only at the signal. One setting. Reason: rule can be broken in the wait.
Control: refusing the same number of trades (per day) at random; winners lost beside losers saved; odd/even/early16. Two years: not possible for A, B, E (needs seconds and quotes).
Effect of a refusal = that trade removed; no replacement trade is modelled (stated limit).
