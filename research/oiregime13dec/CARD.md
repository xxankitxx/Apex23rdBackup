# Brief: your desk's part of the live trade panel (13 Dec 2026)

The owner (non-technical, trades NIFTY weekly options on paper, all-in every trade) has read docs/131 and asked:
"ask those 5 agents to beautifully design the live trade panel to show all these important aspects when a live trade
is provided so that I can take better decisions. Give proper commentary as to what are the chances of the trade to
run and win."

You are one of five desks. You design ONE block of that panel: what your desk would want a trader to see the moment
a trade is given and while it is held, and the sentences the panel says. I (the lead) build the panel from the five
designs. Read first: `docs/131-oi-money-and-regimes.md` (the whole study; sections 5, 10, 11 matter most) and
`research/oiregime13dec/DATA.md`.

## The hard truth the panel must respect

The study found that open-interest money follows the index and does not lead it, and that no entry rule built from
it removed losers without removing winners on both sets of days. So your block is NOT a signal and must never read
like one. What it can honestly do:
1. show the state of your desk's picture now, in plain words;
2. show the COUNTED RECORD: of the Conductor's past trades entered in this same state, how many lost and how many
   won, and what they made, on the discovery days and on the held-back days separately;
3. say plainly when a record is thin, when the two sets disagree, or when it is no better than the book's own record.
A block whose counted record says "no difference" is still worth showing if the picture itself helps the owner see
what is going on; say so in its note.

## What the live engine has (your readings may use ONLY this)

At each closed minute the live engine holds the money map view (`apex/engine/moneymap.py`, read its docstring and
`Live.minute`). Fields: `F` (forward), `maxpain`, `gap` (F - maxpain), `slope_cr_100`, `under` ("call"/"put"/None:
which writers are deeper under water), `f30` (forward change over 30 min), `chain_age`, `cwall`/`pwall`
(`k`, `oi`, `dist`), `call`/`put` dicts (`oi`, `near_oi`, `worth_cr`, `itm_cr`, `tv_cr`, `pnl_cr`, `collected_cr`,
`near_oi_chg30`), and `rows`: 21 strikes round F, each `k`, `atm`, `cwall`, `pwall`, and `c`/`p` with `oi`, `d_oi`
(change today), `px`, `worth_cr`, `itm_cr`, `cost` (average price the writers were paid), `be`, `pnl_cr`.
It also has the views of the earlier minutes of the day, and of the trade: `side` ("CE"/"PE"), `strike`, `entry`
price, `book`, the entry time, and while held the gain now and minutes held.
NOT available live: anything from the research panel that is not listed above (modelled prices of far strikes,
signed volume, futures order book, your phase-1 labels). If your desk's best idea needs something not listed, say
so in your report as a "would need" item, and do not use it.

## The data you work on

`research/oiregime13dec/out/mm_entry.pkl` = `{"trades": DataFrame(257 rows, column tid), "mm": {tid: {"view": the
money map view exactly as live at the last closed minute before the entry, "prev": {5: .., 15: .., 30: ..}}}}` where
each prev item is `{"F","cp","pp","co","po","mp","cw","pw"}` (forward, call/put writers' pnl in crore, call/put
near OI, max pain, call/put wall strike) that many minutes earlier, or None.
`research/oiregime13dec/out/mm_entry.parquet` = the same trades with the main numbers flattened.
Trades: `day, book, side, strike, sec_in, entry, ret_pct, lost, expiry_day, kind` (replay to 27 Nov, live after).
Books: ts_c20_9y = Leader, apex_edge = Pullback, spot_orb45 = Opening range, noise_brk = Breakout.
DISCOVERY = day <= 2026-11-20 (156 trades, 71 lost, +898.2). HELD-BACK = later (101 trades, 44 lost, +320.2).
A few trades entered in the first minutes have no view or no `prev`; count them as "no reading yet".
The cost book restarts each expiry week, so "writers' gain or loss" early in a week covers only that week so far.

## What to deliver

Design 2 to 4 readings for your desk (fewer, better). Choose the cut points of every bin on DISCOVERY days only, write
them into the code, then count HELD-BACK once. Do not tune after seeing held-back. Bins must be few (2 to 4) and
each should hold at least 8 discovery trades where possible. All four books together, and say in the note if one
book drives it.

Write exactly two files in `research/oiregime13dec/<your desk folder>/`:

1. `card.py`, pure Python + numpy only, no file reads, with
   ```python
   DESK = "writer"            # your folder name
   TITLE = "..."              # the block's heading on the panel, at most 5 words
   def readings(view, prev, trade):
       """view: money map view dict; prev: {5:..,15:..,30:..} or {}; trade: {"side","strike","entry","book"}.
       Returns a list of dicts, one per reading, in display order:
       {"id": "short_snake", "title": "plain words, <= 6 words", "bin": "bin id or None when it cannot be read",
        "value": "the number(s) shown, already formatted, e.g. '₹612 cr under water'",
        "says": "one plain sentence about what this is NOW, for this trade, no jargon"}"""
   ```
   It must never raise on missing or None fields (return bin None). No look-ahead: only `view`, `prev`, `trade`.
2. `card.json`: `{"desk","title","readings":[{"id","title","how": "one plain sentence on how it is measured",
   "bins":[{"bin","label","disc":{"n","lost","sum"},"held":{"n","lost","sum"}}], "note": "one or two honest plain
   sentences: does the record differ between bins, do the two sets agree, which book drives it"}],
   "layout": "3-6 plain sentences: how your block should look and what the eye should land on first",
   "would_need": ["..."]}`. `sum` = sum of ret_pct, rounded to 0.1. Counts must come from running your own
   `card.readings` over `mm_entry.pkl` (write a small script `card_count.py` that does it and writes card.json, so
   I can rerun it).

Do not write .md files (the harness refuses them). Do not touch anything outside your desk folder. Do not run
replays, do not read `data/ticks`, do not touch `data/` or `apex/`. Use `py -3.13`. Set `PYTHONIOENCODING=utf-8`.
Language everywhere the owner will read: plain English, no "regime", "gamma", "delta", "basis", "PCR", "ATM" without
saying what it means in the same sentence; losers before winners; never the words "signal", "edge", "predicts".

Your final message: the design in plain words (what the block shows, the sentences, the layout), the counted table
for each reading (discovery | held-back, losers first), and what you chose not to show and why. Keep it under 700 words.
