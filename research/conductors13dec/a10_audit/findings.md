# a10_audit findings (13 Dec 2026)

Saved from the agent's hand-back (subagents could not write .md files).

## a10 audit: the numbers mostly hold, but I found a second fault that overstates pool figures

**Not written:** findings.md. The tool refused to let a subagent write a report file, so the findings text is below and needs to go into `research/conductors13dec/a10_audit/findings.md`. result.json is written and holds the full tables.

### Most important first: a second fault, in build.py
- build.py throws away two fields from every trade: `spot_in` and `signal_trig`.
- The live admission rule (`regime_admit`) uses `spot_in` for its level-rejection refusal. Without it, it falls back to "spot NNN" in the trade's `why` text, which only 11,949 of the 44,177 trades have. It uses `signal_trig` for the falling-knife refusal.
- So in the simulation those refusals mostly cannot fire, while live they can.
- I put both fields back from the raw files (`trades_with_spot.pkl`, `spot_check.py`) and walked the same pools with the fixed `account_trades`:

| Pool | As the pkl stands | With the fields back |
|---|---|---|
| Today's four | Rs 31,86,56,521 (258 trades) | Rs 33,91,32,844 (257) |
| c20_9y alone | Rs 2,28,21,423 | unchanged |
| c20_9y + spot_orb45 + apex_edge + noise_brk | Rs 15,01,33,585 | Rs 16,68,21,016 |
| ts_c20_9y + apex_edge + fade3x + p05_adaptive | Rs 7,33,44,04,646 (1,267 trades) | Rs 2,69,17,34,432 (993) |
| pgb_c20_9y + apex_edge + spot_orb45 + p05_adaptive | Rs 99,28,12,480 (1,216) | Rs 30,75,52,905 (967) |

- Today's four barely moves. Pools that add books from outside the four lose about two-thirds of their end money.
- The fix is for trades.pkl to carry `spot_in` and `signal_trig`. Agents could also load my `a10_audit/trades_with_spot.pkl`, which is the same table with the two fields added back.

### Your message: the fix in common.account_trades
- **The fix is correct.** It matches the engine's shadow-account path (`REGIME_SHADOW` "cy"/"p1", `shadow_members`):
  - The `lead=` book takes ts_c20_9y's place in the admitted set. It gets the same-side rule and is excused from the level-rejection refusal.
  - The `extra=` books are admitted, with the level-rejection refusal and without the same-side rule.
- Today's four is unchanged at Rs 31,86,56,521 (258 trades, 115 lost).
- **One caution.** When a pool has no c20_9 book, the fix puts its first other book (for example fade3x) in the leader's place. The engine never does that, so it is a choice, not the live rule.
- Old against fixed, from 1,00,000:
  - c20_9y alone: 0 trades → Rs 2,28,21,423 (143 trades).
  - ts_c20_9y + apex_edge + fade3x + p05_adaptive: Rs 16,87,41,499 → Rs 7,33,44,04,646.
  - pgb_c20_9y + apex_edge + spot_orb45 + p05_adaptive: Rs 2,64,14,811 → Rs 99,28,12,480.
- **analyse.py `engine_walk` has the same fault: confirmed.**
  - It calls `SR.account` with no `lead`/`extra`.
  - In analysis.json, "c20_9y" alone shows 0 trades.
  - The "top" pool's 193 trades equal ts_c20_9y + apex_edge on their own (Rs 16,87,41,499 both), so fade3x and p05_adaptive never traded.
  - docs/128's live-rules check of its top pools is therefore wrong.

### 1. Trade table rebuilt from the raw files
- I rebuilt it without using build.py and got the same 36 days and 120 books. All 44,177 trades match exactly: times, entry, exit, return, side and strike.
- The only difference is noise_brk on the 28 days before 2 Dec. Those trades are the stand-in, which is not in the raw files. Its 57 trades match `research/winners/out/noise_fl.pkl` exactly; that file was written on 10 Dec at 02:39.
- No raw file is newer than trades.pkl.
- itm_vw exists only from 7 Dec.

### 2. My own money walk
- My walk (whole lots, all in, carried from 1,00,000, without common.py's money code) matches `C.walk_book` and `C.walk_pool` to the rupee, with a difference of 0.00:

| | Trades (lost) | Ends at |
|---|---|---|
| ts_c20_9y | 205 (101) | Rs 5,14,04,627 |
| c20_9y | 192 (98) | Rs 4,96,14,930 |
| apex_edge | 93 (38) | Rs 17,84,768 |
| spot_orb45 | 41 (12) | Rs 7,94,889 |
| noise_brk | 66 (34) | Rs 92,642 |
| Today's four, live rules | 258 (115) | Rs 31,86,56,521 |

- Four trades checked by hand, all correct. Example: on 21 Oct apex_edge had Rs 1,00,000. At an entry of 203.80 that buys floor(1,00,000 / 13,247) = 7 lots, and 7 × 65 × (183.90 − 203.80) = −Rs 9,054.50.

### 3. Simulated account against the real live account
- The real account made 48 trades and 46 of them match a simulated trade. The simulation made 65.
- **3 to 11 Dec: the two are identical,** trade for trade and price for price.
- **30 Nov to 2 Dec: they differ.** The simulation trades today's pool on those days, but live was still on the older pool.
  - The noise_brk stand-in traded on 30 Nov and 2 Dec, before it was live.
  - On 1 Dec the real account took one opening-range trade and lost 20.2 %; the simulation took 12 ts_c20_9y trades and made 53.5 %.
- From 1,00,000 over the 10 live days, **the real account ended at Rs 1,18,730** (48 trades, 25 lost). **The simulation ended at Rs 2,83,326** (65 trades, 31 lost).

### 4. Hindsight
- The replay files were written on 29 Nov with the 28 Nov code, so every replay book existed then and could have been shaped on those days. `book_first_commit.txt` lists each book's first commit; many shadow twins were first committed on 10 Dec even though they ran on 29 Nov.
- The account's rules were chosen after the replay had been studied (docs/119–121), and the simulation applies them to every day:
  - two refusals off from 1 Dec;
  - the same-side rule from 2 Dec;
  - ts_c20_9y as leader from 2 Dec;
  - noise_brk in the account from 3 Dec.
- spot_orb45's stop went from 20 % to 10 % on the evening of 1 Dec. The replayed days, 30 Nov and 1 Dec still carry the 20 % stop: nine trades lost about 20 %.
- The session clock changed on 7 Dec (entries to 15:30, flat by 15:40). The replayed days use 15:15 / 15:25, and 20 live exits came after 15:30.
- A conductor cannot know these fields when a trade triggers: exit, t_out, time_out, ret_pct, pnl_rs, reason, hold_s.
- `pnl_rs` uses the book's own quantity, not the all-in lots.
- The noise_brk stand-in has a made-up `trigger_t` (entry minus 1 second) and no `time_in`.

### 5. Broken data
- None of these turned up: prices of zero, an exit before its entry, duplicate trades, a return that disagrees with its prices, overlapping trades within one book, or a trade on the wrong day.
- **3 Dec is a broken day.** The index was not trusted all session (76 data warnings) and 80 of 120 books made no trade.
- **30 Nov looks quiet, not broken.** 54 books made no trade, including the whole c20 family, but the feed only had short gaps.

### Safe to quote
- The arithmetic of any book's walk, and of today's four.
- The trade table, apart from the two missing fields above.
- The live account from 3 to 11 Dec (simulation and real are identical).
- The real 10-day live account: Rs 1,00,000 → Rs 1,18,730.

### Quote with this caution
- **Any 36-day total.** It is in-sample on 26 days, has no charges, and assumes fills no market could give: 220 of the account's trades are over 100 lots, and one is 2,00,442 lots.
- **Today's four at Rs 31.87 crore.**
  - Without 27 Oct it would end at Rs 2.73 crore.
  - Without 17 Nov it would end at Rs 7.11 crore.
  - Without both days it would end at Rs 60.97 lakh.
- **spot_orb45 on replayed days.** These trades use the old 20 % stop.
- **noise_brk before 2 Dec.** These trades are a stand-in, not the engine.
- **3 Dec.** Most books were blind that day.
- **Any pool with books outside the four** under the live rules, until `spot_in` and `signal_trig` are restored.

### Do not quote
- The simulation's 30 Nov to 2 Dec as "what live did". It shows +11.4 %, +53.5 % and +12.2 %; the real account made +7.9 %, −20.2 % and −3.5 %.
- docs/128's live-rules check of its top pools (the `engine_walk` fault).
- Any pool figure made before common.py was fixed.
- Any ranking or filter that uses exit, ret_pct, pnl_rs, reason or hold_s as if they were known when the trade started.

### Files (all in `D:\ApexOptions\research\conductors13dec\a10_audit\`)
- `result.json` – all the tables above
- `rebuild.py`, `rebuild_out.json`
- `audit.py`, `audit_out.json`
- `spot_check.py`, `spot_check_out.json`, `trades_with_spot.pkl`
- `book_first_commit.txt`

### Run times
The rebuild took 86 seconds, the audit 38 seconds, the spot check 130 seconds and a few short checks under 60 seconds each, one at a time.

### Not checked
- Which replayed day holds the one trade by which today's four changes when the fields are restored.
- The fixed `account_trades` against a real "cy" or "p1" shadow account's live trades. Those accounts started on 12 Dec and are not in the 11 Dec paper file.
