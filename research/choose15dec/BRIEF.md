# Brief for the ten agents: the best way of choosing the live conductor at any moment (15 Dec 2026)

The owner runs a PAPER-trading NIFTY weekly-options system. 120 "books" (strategies) trade on paper all day. The live
account ("the conductor") takes one trade at a time, all the money in it, from a short list of books. Today that list is
four books in this priority order: ts_c20_9y (Leader), spot_orb45 (Opening range), apex_edge (Pullback), noise_brk
(Breakout), under the account's live rules.

**The owner's question:** what is the best way of choosing which books make up the live conductor at any given moment?
Each of you tests ONE family of ways (your task is at the end of your prompt), with many permutations, and reports.

## The shared kit (use it; do not rebuild it)
`D:\ApexOptions\research\choose15dec\kit.py`. Read its docstring first. It gives every book's trades for the 36 taped
days (21 Oct - 11 Dec 2026; 26 replayed days + 10 live days), the engine's own account simulator, the honest intraday
ranking (`K.board(day).standings(now)`), the money walk and the standard scorecard with a day-by-day table.
Check figures before anything else: `K.evaluate(K.four_days())` must give Rs 33,91,32,844 (257 trades, 115 lost) on all
36 days and Rs 2,83,326 (65 trades, 31 lost) on the 10 live days.

## Money rule (the owner's, never change it)
Rs 1,00,000 at the start, ALL the money in every trade, whole lots of 65, profit or loss carried to the next trade and
the next day. No position sizing, no partial size, no cash held back, no time walls, no daily loss halts.

## Honesty rules
- A choice made at a moment may use ONLY what was known at that moment: trades finished before it, earlier days.
  Never use a trade's exit, ret_pct, t_out, reason or hold time to decide whether to take THAT trade.
- 26 of the 36 days are replays and the books were built after seeing many of them: totals are in-sample. So every rule
  you recommend must also be shown on: the 10 live days, the last 18 days when its settings were chosen on the first 18
  only, and with real costs (the scorecard has these). A rule that only wins on all 36 days is hindsight: say so.
- Two days (27 Oct, 17 Nov) carry most totals: the scorecard shows each rule without them.
- Losing-trade counts come FIRST whenever you state a result. Always show today's four beside your rule.
- Report failures plainly. "Nothing beats today's four" is a valid finding if it is true.

## Already tested, do not repeat
- Pool = the day's top 1 / 3 / 5 leaders so far (ends near Rs 1 lakh; research/dynpool15dec/run.py).
- Today's four + the day's top shadow leader as a fifth book, re-chosen after exits (Rs 7.68 cr vs 33.91 cr;
  research/dynpool15dec/fifth.py). You may read these two scripts as worked examples of the kit's style.
- Every fixed pair and triple of books, and step-by-step fixed pools (research/conductors13dec, docs/132): the only
  fixed change that held up was c20_9s in the Leader's place.
- Exit-rule sweeps, entry-fact searches, entry-chance models: do not run these.

## House rules
- Python is `py -3.13`. Set a unique port first: `APEX_PORT=<your port>` (given in your task) on every command.
- Work ONLY inside your own folder `D:\ApexOptions\research\choose15dec\<your folder>\`. Read anything; write nowhere
  else. Never touch `D:\ApexOptions\data\`, never run a replay, the engine, pytest, git commit/push, or pip install.
- THE LIVE ENGINE IS RUNNING ON THIS LAPTOP. Run ONE python process at a time, never in parallel, no multiprocessing.
  Loading the trade table takes about 10 s and about 2 GB of memory: put many variants in ONE script run rather than
  many runs. Keep each run under 10 minutes. Finish everything within 75 minutes.
- This project has a knowledge graph at graphify-out/. Use it before grep or reading source for a codebase question:
  `graphify def NAME`, `graphify callers NAME`, `graphify query "<question>"`; read raw files only for the lines these
  point to.
- You cannot write .md files (the harness blocks it). Put your findings text in your final message instead.

## What to hand back
1. In your folder: your script(s), and for your BEST THREE rules (and any rule you recommend) a file from
   `K.save(folder, name, by_day, how)`: it holds the scorecard, the day-by-day table and every trade. Also one
   `summary.json`: every variant you tried with its scorecard numbers (not the ledgers), so nothing is hidden.
2. Your final message, in plain language for a non-technical owner (no jargon, no code names without a few words of
   explanation):
   - what you tested and how many variants;
   - a table of the best variants: lost / trades, all 36 days, 10 live days, last 18 days (settings chosen on the
     first 18), with real costs, days better / worse than today's four; today's four in the same table;
   - for your single best rule: what it does at each moment, in three or four plain sentences, and two worked days
     (one live day it won, one it lost) with the times, books and results of its trades;
   - whether you would put it in the live account, and exactly what you did NOT verify.
