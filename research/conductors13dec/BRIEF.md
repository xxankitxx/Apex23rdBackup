# Brief for the ten agents, 13 Dec 2026 (night)

The owner of D:\ApexOptions (a paper-trading NIFTY weekly-options system; nothing here places real orders) asked:
"I want 10 agents to be able to thoroughly provide me a report of which books had been the leader in all the taped
days and which conductors (combination of books) had been even better than the leader in all the taped days. How can
the current conductor be improved to have only the best combination of books which had been the most profitable.
For report purposes, I want these agents to start with a capital of 1 lac and keep using the profits/losses in the
next trade with the capital left. All in every trade and use the same capital the next day."

## House rules (binding)
- Python is `py -3.13`. Windows; Git Bash available.
- Use the code graph before searching code: `graphify def NAME`, `graphify callers NAME`, `graphify outline FILE`,
  `graphify query "<question>"`; read raw files only at the lines it points to.
- READ-ONLY on the repository except your own folder `research/conductors13dec/<your folder>/`. Do not edit
  `common.py` (copy what you need). Never write inside `data/` or `secrets/`. No git write commands. No package installs.
- Do NOT run a replay or the engine. Everything comes from the saved trades below.
- Machine: ten agents share one laptop and the live market opens Monday 14 Dec 09:15 IST. Run at most ONE heavy
  process at a time, no multiprocessing pools wider than 2, and every job must be finished by 07:30 IST Monday.
  If a search would take more than ~40 minutes, cut it (fewer books, smarter pruning) and say what you cut.
- Do not stop any process you did not start.
- Plain English in your report; the owner is not technical. Losers before winners wherever counts are given.

## Data and money (use common.py; it reproduces docs/128 exactly)
```python
import sys; sys.path.insert(0, r"D:\ApexOptions\research\conductors13dec")
import common as C
C.days()          # 36 days, 2026-10-21 .. 2026-12-11; C.live_days() = the 10 live days (30 Nov - 11 Dec)
C.books()         # 120 books
C.book_trades(day, book)            # that book's closed trades that day
C.account_trades(day, pool)         # a conductor's trades that day under the live rules (pool = names, priority order)
C.walk_book(book) / C.walk_pool(pool)  -> (summary, ledger)   # 1,00,000 start, whole lots, all-in, carried day to day
```
Checked figures: ts_c20_9y alone ends Rs 5,14,04,627 (205 trades, 101 lost); c20_9y Rs 4,96,14,930 (192, 98);
apex_edge Rs 17,84,768 (93, 38); today's account (ts_c20_9y, spot_orb45, apex_edge, noise_brk under the live rules)
Rs 31,86,56,521 (258 trades, 115 lost). `walk_pool` costs about 0.6 s for all 36 days.
`summary` has end_rs, mult (plain product of returns), trades, lost, won, unaffordable, up_days, down_days,
worst_day_pct, max_drawdown_pct, per_day_pct.

Known limits to carry into every finding:
- 26 of the 36 days are replays of the 28 Nov code; many books were designed after those days were seen (in-sample).
  The 10 live days (30 Nov - 11 Dec) are the cleanest evidence.
- noise_brk before 2 Dec is a stand-in, not the full engine.
- Two days (27 Oct, 17 Nov) carry most of every total (docs/128).
- No charges and no limit on lots: late trades buy lakhs of lots, which no market could fill.
- docs/128 (research/books12dec, out/analysis.json) already searched 27,840 pools on the plain walk and found the
  best is a hindsight pick that fails held-back checks. Build on it; do not just repeat it.

## What to hand back
Write `research/conductors13dec/<your folder>/result.json` (your key tables) and `findings.md` (plain English, under
~600 words, tables welcome, every money figure in rupees from 1,00,000). Your final message: the findings in short,
the exact files, how long your jobs ran, and anything not verified.
