# a02_baseline findings (13 Dec 2026)

Saved from the agent's hand-back (subagents could not write .md files).

## a02 Baseline: today's account and the books it is measured against

The walk reproduces the brief's checked figures exactly. On the 10 live days it matches the real paper account trade for trade, once each day uses the pool that was live then. `findings.md` was **not** written: the tool here refuses subagent report files. Its text is below, so please save it as `research/conductors13dec/a02_baseline/findings.md` if you want the file.

**Files:**
- `D:\ApexOptions\research\conductors13dec\a02_baseline\result.json` holds, for the account, c20_9y, ts_c20_9y and the best single book:
  - the full ledgers (day, time in/out, book, side, strike, entry, exit, lots, premium, rupee profit, money after)
  - the day tables and summaries
  - the unaffordable trades (none)
  - the live-day comparison, the big-day walks, the Rs 50 lakh capped walks and the list of trades over the limit
- `D:\ApexOptions\research\conductors13dec\a02_baseline\run.py` rebuilds it with `py -3.13 run.py`. It takes about 25 s; three runs in total. Nothing else was run, and nothing outside my folder was written.

---

# findings.md

Every figure starts from Rs 1,00,000 on 21 Oct, puts all the money into every trade in whole lots of 65, and carries the money to the next trade and the next day. No charges and no limit on lots. There are 36 days: 26 replays (in-sample) and 10 live days (30 Nov to 11 Dec).

## 1-2. The four walks

The account uses the engine's own order: ts_c20_9y, spot_orb45, apex_edge, noise_brk (`conductor.py` REGIME_V4_BOOKS + v4_books). Today's rules are applied on every day.

| walk | end money | trades (lost / won) | down / up days | worst day | deepest fall |
|---|---|---|---|---|---|
| **Today's account** | **Rs 31,86,56,521** | 258 (115 / 143) | 14 / 22 | -34.7 % | -66.5 % |
| best single book, pgb_c20_9y | Rs 6,24,91,017 | 192 (97 / 95) | 14 / 21 | -76.0 % | -84.1 % |
| ts_c20_9y alone | Rs 5,14,04,627 | 205 (101 / 104) | 18 / 17 | -76.0 % | -83.9 % |
| c20_9y alone | Rs 4,96,14,930 | 192 (98 / 94) | 15 / 20 | -76.0 % | -84.8 % |

The best single book, pgb_c20_9y, is another exit variant of c20_9y. It was picked with hindsight from 120 books. The next best are rx_c20_9y (Rs 5,74,52,461) and st15_c20_9y (Rs 5,26,46,374).

## 3. Can the offline walk be trusted? On the live days, yes, trade for trade

I compared the walk with the real paper account (`data/paper/<day>.json`, the "conductor" book) on the 10 live days:
- **3 Dec to 11 Dec (7 days):** all 43 trades are identical in book, side, strike, entry, exit and times. None differ.
- **30 Nov, 1 Dec and 2 Dec:** the walk differs, because the live account ran under the rules of those days, not today's:
  - 30 Nov and 1 Dec ran on V3 (spot_orb45 + apex_edge only).
  - 2 Dec ran on V4 without noise_brk.
  - Walking each day with the pool live then, all 48 trades match the paper account exactly, and the 10 days chain to the same **Rs 1,18,730**.
- Under today's rules, the same 10 days would have made **Rs 2,83,326** (65 trades). The whole gap comes from those three days. On 1 Dec, for example, the walk takes 12 ts_c20_9y trades (+53.5 %), while the real account took one spot_orb45 loss (-20.2 %).
- The 30 Nov and 1 Dec noise_brk trades are a stand-in, not real fills.

So the account's choosing logic (which trigger wins, the same-side rule) is reproduced exactly. What the walk cannot vouch for is the books' own trades on the 26 replayed days. A replay does not reproduce live fills (docs/119), and an entry that lapsed is invisible to the walk (`account_sim.py` lines 7-9). Trust it fully on the live days, and only as an in-sample guide on the replays.

## 4. Two days carry the total

| account walk | end money | share of the full total |
|---|---|---|
| all 36 days | Rs 31,86,56,521 | 100 % |
| without 17 Nov | Rs 7,10,94,355 | 22 % |
| without 27 Oct | Rs 2,73,43,617 | 8.6 % |
| **without both** | **Rs 60,97,092** | **1.9 %** |

On 27 Oct the account made +1,061 % (Rs 3,35,017 to Rs 38,89,702), and on 17 Nov +347 %. Both are replayed days. Without them, c20_9y ends at Rs 19,93,918, ts_c20_9y at Rs 19,41,326 and pgb_c20_9y at Rs 25,05,520. The account's lead over the single books holds even without the two days.

## 5. Lots, unaffordable trades and what no market could fill

- **Unaffordable:** zero in all four walks. Nothing was lost because the money could not buy one lot.
- **Largest trade:** 8 Dec 12:04, ts_c20_9y, **2,00,442 lots, Rs 63,15,90,960 of premium** in one option.
- **Trades that could never have been filled** (rough limit of Rs 50 lakh premium per trade, my assumption, not a measured figure): **146 of the account's 258 trades**, from 28 Oct onward. The single books have 165 to 175 trades over the limit.
- **If each trade is capped at Rs 50 lakh of premium** (the rest held as cash):

| walk | end money with the cap |
|---|---|
| account | Rs 3,72,27,222 |
| pgb_c20_9y | Rs 3,15,95,360 |
| c20_9y | Rs 3,03,64,760 |
| ts_c20_9y | Rs 2,92,27,693 |

The crore figures are arithmetic, not money a market would have paid.

## Limits
- 26 of the 36 days are in-sample replays.
- noise_brk before 2 Dec is a stand-in.
- No brokerage or slippage is charged.
- The Rs 50 lakh limit is rough.

---

**Not verified:**
- Whether any live day had a lapsed entry. None is suggested, since every trade matched.
- Why the first trade over Rs 50 lakh, on 28 Oct, is a 22800 PE at Rs 220.3 when the other strikes are near 26000. I took it from the saved trades as it stands and did not check it.
