# Agent 18 plan (written before any result)
Q1 For every account trade from 9 Nov: is there a source trade with the same contract and same buy second and same trigger? same price? same sale second, price, reason?
Q2 Money: lots against the most the cash could buy (price only before 23 Dec; price plus charges from 23 Dec); capital chain.
Q3 Every source-book trade of a book in the account's pool that day which the account did not take: match with the journal line (occupied, pending, lost_priority, rule_block, release, unaffordable). No journal line at all = possible fault. Sum the source result by reason.
Q4 Same-second signals: who won, was it the listed order; what the loser made. Owner orders that lapsed and what the second book then made.
Q5 Restart and depth cases by a small harness that calls the real engine classes on made-up books (no engine start, no files written to data).
Rule ideas (at most 5): R1 stand-by: if the first book's order lapses, take the second book's order that fired while waiting. No others planned. Judged only by count, since lapses are rare.
