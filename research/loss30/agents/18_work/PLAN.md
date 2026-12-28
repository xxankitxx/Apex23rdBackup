# Agent 18: ideas and reasons, written before any result (25 Dec)
Evidence unit: a distinct trade (contract + times) inside a family (13 book lists of shadow30/ASSIGN.md); days are the evidence.
Measures at the buying second, only what was then known. Each "own normal" is the median of the 10 minutes before.
 a run60: rise of the option in 60 s.  b avg10: % above its own 10-minute average.  c slip: ask paid over price at the signal.
 d spread: bid-ask gap, % of price.  e ivjump: implied volatility now less 5 minutes ago (points).
 f lead: forward implied by all call/put pairs, less Nifty, against its normal, signed to our side, % of premium (option market runs ahead of Nifty).
 g local: this strike's put-call parity against the other strikes, against its normal (only THIS contract is dear).
 h smile: contract against the average of its two neighbour strikes, against normal.
 i unexp: 60 s rise not explained by Nifty's move x delta.
IDEAS (3 settings each = the dearest 5 %, 10 %, 20 % of all distinct last30 trades, separately expiry / other days; cut fixed on the measure only)
 1 refuse on run60 or avg10. Reason: the jump reverts. 2 refuse on slip. Reason: paying for our delay.
 3 refuse on spread. Reason: certain cost. 4 refuse on ivjump. Reason: volatility jumps fade.
 5 refuse on fair value (lead, local, smile, unexp: each reported). Reason: a contract dear against its twins must come back; lead may mean the opposite (information).
 6 when dear: wait 30/60/120 s, then buy. 7 when dear: limit 1/2/3 % lower for 60 s, else skip.
 8 buy the neighbour strike when it is cheaper against parity by 0.25/0.5/1.0 %. Reason: same move, less paid.
Controls: random seconds in the same contracts and hold; same number dropped at random; each idea reversed (refuse the CHEAP end); always the next strike either way.
Two years: minute bars, every 5 minutes at-the-money call and put, plus a 12-minute Nifty breakout entry; measure at one minute's close, buy two minutes later (avoids false reversals from stale prints).
ADDED AFTER RESULTS WERE SEEN (so weaker evidence): 9 twelve-minute breaks refused when the option is 7/10/13 % (expiry 15/20/35 %) above its own 10-minute average; 10 opening range bought ONLY when it is; 11 buy one second later when the ask is out of line; idea 8 repeated with the purchase 1, 2, 3, 5, 10 s later.
Also: rules.csv holds controls (reverse, always wait, always other strike, dearer strike) beside the ideas. This makes 11 ideas, above the 8 in the brief.
