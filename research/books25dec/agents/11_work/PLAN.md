# Agent 11 plan (written before results)
Audit, not a search for a new rule. For every trade on a taped day I rebuild each premium rule from the per-second bid / last price with my own code (no engine import) and compare with the recorded reason and time.
Q1 council books: peak_bid stored against tape best bid; first second a floor / stop / stall / target line was touched against the recorded exit request; a floor touched > 3 s earlier than the request = LATE; touched and never used = MISSED; exit named a floor that the tape says was not touched = PHANTOM.
Q2 spot books: LOCK (+18, 10 % off best), hard stop, gain trail / cushions (30 s average), bracket target/stop, BOOK at level, spot trail.
Q3 trigger price to fill price: how much is lost between request and fill; last price against bid at that time.
Q4 who reads best_prem / peak_pts as a rule.
Q5 profit protection that is set in config but can never act (dead settings).
Current floors in c20 code date from 21 Nov: floors judged from 23 Nov on only. Leave out 24 Dec outage trades. No threshold is tuned. Rule ideas tried: 0 so far (max 5).
