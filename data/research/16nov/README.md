# The 16 Nov investigation: brief for every agent

Read this whole file before you do anything. It is the only context you have.

## 1. Why you are here

ApexOptions (`D:\ApexOptions`) is a PAPER trading engine for Nifty weekly options. It only BUYS options, at the
money or in the money (|delta| >= 0.52), one position at a time, ALL-IN on Rs 1,00,000 that is fresh every day.
No real order is ever sent.

The engine runs 124 "books" at once. A book is one complete way of trading: its own entry rule and its own exits,
with its own paper account. ONE of them is live in the sense that matters: the **live account** ("the Conductor",
book name `conductor`). It does not trade by itself. It copies the first trade that fires in its **pool**, and the
pool today is five near-identical books of one family (`c20_9y`, `c20_9s`, `c20_9v`, `c20_9x`, `c20_9t`: the "c20"
or "champion" family). They all enter on the same signal, a **pullback** inside a move; they differ only in exits.
Every other book is a "shadow": it trades on paper beside the live account and is never copied.

The owner is angry, and with reason. On 16 Nov 2026 the live account took ONE trade all day (a call bought at 10:03,
stopped out for -14.9 %) and then sat idle for five hours, while other books in the same engine made money on the
same day (`orbfade` +44 %, the spot-breakout family +40 %, `t28_fill` +92 %, `n02_ctl_mr` +115 %). His words:

> "You have kept me stuck in these stupid pullback-only trades. Your supposed champion still took a loss-making trade
> today without using option greeks or mathematics before entering. You are entering a trade blindly just because it
> falls under the champion family style of trading. I want agents to find faults in the way you are trading. They
> need to reduce the number of losses by considering those data and stopping such entries. I also want them to apply
> more books when the system is idle and check when they are profitable. Each book will work under different weather
> conditions and only when the past data suggests it is profitable under that scenario."

He is right about one hard fact: at every trigger the engine records a **photograph** of about 470 measurements
(greeks, volatility, trend, order flow, open interest, breadth, levels, time) and then **does not use it**. The live
account admits every pool trigger with no check at all.

Your job is one aspect of fixing that. Twenty agents work in parallel, one aspect each. What the team finds will be
built into the live account tonight, so a wrong finding costs real credibility. A finding you cannot support with
numbers is worth nothing; a clearly negative result ("I tested X eight ways, it does not hold") is worth a lot.

## 2. The data and the test bench

Everything you need is in `D:\ApexOptions\data\research\16nov\`. Use Python 3.13: `py -3.13 -B your_script.py`.

```python
import sys; sys.path.insert(0, r"D:\ApexOptions\data\research\16nov"); import lab
df  = lab.trades()        # 17,387 closed trades: every book, 13 sessions; the photograph is in columns w_<item>
B   = lab.books_by_day()  # {day: {book: {"trades": [...], "family": ...}}}; each trade dict keeps "weather_trig"
bt  = lab.books_table()   # one row per book: family, council class, whether it is in the live pool
res = lab.account()       # the live account exactly as it trades today (the five c20 books)
lab.summary(res, show=True)
```

`lab.py` has a long docstring at the top: read it. The functions you will use most:

* `lab.account(members=[...], admit=fn)`: the engine's own offline account simulator. `members` is the pool in
  priority order (same-second ties go to the earlier name). `admit(trig, m, t, taken, books)` returns None to take a
  trade or a text to refuse it. It reproduces the engine's account to the rupee on all 13 sessions (checked).
* `lab.summary(res, show=True)` and `lab.compare(new, old)`: sum of day results, days up, trades, winners, losers,
  day-by-day difference with a sign-flip p-value.
* `lab.veto_test(mask_fn, books=[...])`: what a yes/no veto removes from a book's own trades, with a shuffle test
  (the same number of trades blocked at random inside each day, 5,000 times).
* `lab.photo_admit(cond)`: turns `cond(w, t, m) -> True to take` into an admit function; a missing item refuses.
* `lab.play(council)`, `lab.play_class(D, L, cls)`, `lab.to_sim(day, trades)`: fastlab, for NEW entry ideas written
  as a strategy class (section 6).

**The 13 discovery sessions:** 19, 21, 26, 27, 29 Oct; 3, 4, 6, 9, 11, 12, 13 Nov (full-engine replays of the
recorded ticks, with tonight's code) and 16 Nov (the live record). Expiry days: 19 Oct, 27 Oct, 3 Nov, 9 Nov.

**The baseline to beat** (the live account, 13 sessions): sum of day results **+935.5 %**, +403.5 % without its best
day (27 Oct, +532 %), 8 of 13 days up, worst day -36.3 %, 103 trades, 54 winners, 49 losers. By day:
19 Oct +22, 21 Oct +48, 26 Oct +261, 27 Oct +532, 29 Oct +25, 3 Nov -36, 4 Nov -27, 6 Nov +100, 9 Nov +43,
11 Nov +9, 12 Nov -4, 13 Nov -24, 16 Nov -14. The last five sessions sum to +10 %: that is where it hurts.

**Columns of `lab.trades()`:** `day, src, expiry_day, book, family, sod_in` (seconds of the day at entry),
`win, key, strike, rr` (CE/PE), `entry, exit, t_in, t_out, trigger_t, time_in, time_out, ret_pct, pnl_rs, reason`
(why it was sold), `why` (why it was bought), `ep_type, delta_in, iv_in, hold_s, peak_pts, worst_pts` (best and
worst premium points while held), `entry_bid, entry_ask, fill_delay_s, trigger_ltp, fut_in, spot_in, dte_in,
owner_book` (accounts only: which book the account copied), and 474 photograph columns `w_*`.

**Families** (`df.family`): `c20` (the live family and its older siblings), `c20_twin` (c20_9y with one exit or
entry change each: `st15_`, `tp_`, `pgb_`, `pm_`, `fx_`, `fr_`, `rx_`, `lw_`), `spot`, `t28`, `lvl`, `edge`,
`v1_grid` (the first build), `fade` and `fade_old`, `thrust`, `gen2_n` / `gen2_p` / `gen2_s` (second-generation
books, each with its own signal), `straddle`, `control` (`random_entry`, `futures_only`, `premium_momentum`),
`account` (the live account and seven shadow accounts: do not treat these as books), `raw`.
What each book does: `docs/30_BOOK_GUIDE.md`, the comments in `apex/config.py` (search for the book's name), and the
strategy classes in `apex/engine/council/`.

**The photograph:** `docs/27_PRE_TRADE_FACTORS.md` explains the items; the code is `apex/engine/weather.py`,
`weather4.py`, `weather5.py`. It is taken at the TRIGGER, so every `w_*` value was known before the trade.
A few groups, to get you started: greeks and pricing (`w_delta, w_gamma, w_theta_min, w_theta_pct, w_theta_be15,
w_vega, w_gearing, w_extrinsic_pct, w_gamma_theta, w_moneyness_pts, w_premium, w_spread_pct, w_iv_vs_med,
w_e_iv_rv, w_atm_iv_chg5, w_opt_iv_chg5`), trend (`w_er_day, w_er60, w_er30, w_dir60, w_regime, w_regime_with,
w_hmm_state, w_chop30, w_vwap_ext, w_vwap_side_with, w_pos_in_range, w_ma_stack`), moves (`w_mv5 .. w_mv300`,
`w_speed15, w_prem_chg5_pct, w_imp_depth`), volatility (`w_vix, w_rv5, w_rv_ratio, w_strad_state,
w_strad_vs_open_pct, w_range_vs_strad`), flow and open interest (`w_oi_net_help5/15/30, w_fut_buildup,
w_fut_buildup_with, w_pcr, w_fut_imb_q, w_agg_net, w_opt_book_imb`), breadth and leaders (`w_breadth_dir, w_bn60,
w_hw_n_with, w_lead3_agree, w_ep_type, w_ep_with`), levels (`w_dist_hi, w_dist_lo, w_to_pdh, w_wall_room,
w_gex_wall_ahead, w_sl_room_up_pct`), time (`w_mins_open, w_phase_bucket, w_dte, w_day_before_expiry`), the day so
far (`w_n_today, w_streak, w_n_losses_today, w_dd_today`), what the other books are doing (`w_agree_same,
w_fires5_same, w_held_same`). Many items are missing (NaN) early in the day or on sessions before 9 Nov, when the
photograph was smaller: always report how many trades your condition can even be evaluated on.
Ignore the engine-health items (`w_eng_*`, `w_save_*`, `w_sync_*`, `w_lin_*`, `w_v5_missing`, `w_reconnects`).

**Today's losing trade,** for orientation (it is in the data: book `conductor`, day 2026-11-16): call 25300 bought at
111.5, delta 0.53, IV 17.4; day efficiency `er_day` 0.08; `regime` DIRECTIONAL but `regime_with` False;
`fut_buildup` SHORT-BUILD with `fut_buildup_with` False; `ep_with` False; `force_with` False; premium down 14 % in
the last five minutes; one of the engine's own advisors had flagged a veto (`adv_vetoes` 1, `adv_regime` True).
It peaked +5 points, then fell to the -15 % stop in 20 minutes.

## 3. Rules you must not break

1. **Six sessions are sealed: 22, 23, 28, 30 Oct, 2 and 5 Nov.** They are the final exam and they are being run
   right now. Never load them, in `lab`, in fastlab (`apex.fastlab`), from `data/ticks`, from `data/replay`, or any
   other way. Never open `data/replay/batch/hold16_*`. `lab` refuses them; do not work around it.
2. **Read-only everywhere except your own folder** `data/research/16nov/agents/<your key>/`. Do not edit, create or
   delete anything else. No git commands that change anything.
3. **Never run** `pytest`, `run_apex.py`, anything under `apex.replay_*`, or the engine (`apex.engine_main`). Never
   open, list or print anything under `secrets/` or `data/token_cache.json`.
4. **The machine is busy** (four engine replays are running). One Python process at a time, no multiprocessing, no
   more than about three minutes a script. Do not install packages. pandas, numpy, scipy and scikit-learn are there.
5. **No look-ahead.** A rule may use only what was known at the trigger: the `w_*` columns, the trigger time, the
   contract, `delta_in`, `iv_in`, and the account's own earlier trades that day. Never `ret_pct`, `exit`, `reason`,
   `hold_s`, `peak_pts`, `worst_pts`, or anything about later trades. A rule that learns from history may use only
   EARLIER DAYS than the day it is applied to.
6. **The owner's fixed rules:** buy only; |delta| >= 0.52; all-in, never position sizing; one position at a time;
   paper only. Do not propose selling options, spreads, hedges or partial size.
7. **The owner's taste:** single yes/no conditions, never a composite score ("we end up buying at very high
   prices"). He wants MORE trades and FEWER losing trades, and "no trades" is a failure to him. A veto must pay for
   every trade it removes; a new entry must trade when the account is otherwise idle.

## 4. What has already been tried and failed (do not redo; build on it)

* A 10-agent rule team (8 Nov): 871 single-factor rules on 59 books with the 68-item photograph of that time, a
  shuffle test and 4 held-out days. None survived. You have 474 items now and every book's trades from one code
  version, so the search space is much bigger and so is the danger of finding noise.
* An 84-agent search for new entries (14-15 Nov, `docs/60_THIRTY_AGENT_SEARCH_14NOV.md`): 4,217 variants on two
  years of one-minute bars. No entry made money on its own on the held-out year. Entries judged alone, unconditional.
* Rejected, with evidence, in `docs/57_FASTLAB_AND_EXPIRY_REGIME_14NOV.md`: snapshot machine learning (no
  out-of-sample skill), 93 entry variants, heavyweight / sister-index / order-book lead as a trade of its own, 30
  event kinds on 71 sessions, the pullback on more time-scales in one account, a lunch-hour buy, a 10-minute stall
  exit, a sequential-test exit.
* "10-minute trend efficiency below 0.35" is the NORMAL intraday state, so it is no chop signal on its own.
* Five champions were swapped in seven sessions in October, each chosen on the same in-sample days, and each
  disappointed on its first live day. A veto chosen on seven in-sample days failed the next morning.
* `docs/58_FOUR_YEAR_TEST_14NOV.md`: over 984 sessions the pullback pattern about breaks even; the recorded stretch
  is its best quarter of 17. 106 of the 125 books ended above zero on the first 12 discovery sessions.
* From the 12 replayed sessions (`docs/64`, section 8): `c20_9y` alone beats the pooled live account; putting
  `c20_9t` first loses on 9 of 12 days; the twins `tp_c20_9y` and `st15_c20_9y` did better than `c20_9y`; on the
  four sessions from 9 Nov the live account was only average among 125 books.
* Quick probes on this dataset (16 Nov): adding the three fade books to the pool blindly makes the account WORSE
  (-158 % over 13 days, better on 2 days, worse on 6); "trade only with the regime" (`w_regime_with`) blocks 13
  winners with 17 losers and fails the shuffle test (p 0.83).

For the whole system in one place read `docs/62_REVIEWER_BRIEF_15NOV.md`. The Conductor's design is
`docs/28_APEX_CONDUCTOR_PLAN.md`; the rule register is `docs/31_RULE_REGISTER.md` and `apex/rules/register.json`.

## 5. What counts as a proposal

State every proposal so that someone else can re-run it from your words alone.

* **A veto** (stop an entry): the books it applies to and ONE condition on at most two photograph items joined by
  AND, written as Python on `w`, for example `w["er_day"] < 0.10 and w["mins_open"] < 60`. The bar: it blocks at
  least 8 trades on at least 4 different days; the blocked trades lose on average; blocked winners are no more than
  about a third of the blocked; the live account's sum goes up and it is better on more days than it is worse
  (`lab.compare`); the shuffle test gives p <= 0.05. Say how many conditions you tried before this one.
* **Admitting another book** (use a shadow in the live account, perhaps only in one scenario): the book, the
  scenario as a condition on the photograph or the clock, its priority against the c20 books. The bar: at least 10
  of its trades taken on at least 5 days; the account's sum goes up, with at least as many days better as worse; the
  gain is still there without the single best day.
* **A new entry** (section 6): a strategy class in your folder. The bar: at least 15 trades on at least 6 discovery
  sessions in fastlab; a positive sum without its best day; and positive when pooled BEHIND the live pool.
* **An exit change, an arbitration change, a selector:** say exactly what changes and show the account effect.

If nothing in your aspect clears the bar, say so. Report your best three near-misses with their numbers anyway.

## 6. New entries: how to write and test one (only if your aspect is a new entry)

A strategy is a class with `on_second(i, D, pos)`: `i` is the second since 09:15, `D` is the day's arrays up to and
including row `i` (`D.fwd`, `D.spot`, `D.fut`, `D.K` strikes, `D.rr`, `D.bid`, `D.ask`, `D.mid`, `D.delta`, `D.iv`,
`D.gamma`, `D.theta`, `D.col[(strike, "CE"|"PE")]`, `D.hm[i]` minute of the day, `D.dte0` expiry day, `D.bnf`,
`D.fin`, heavyweights `D.hwl`), `pos` is None when flat or the open position. Return `("BUY", strike, "CE"|"PE",
"why")`, `("SELL", "why")` or None. Read `apex/engine/council/c20_9y.py` (the live family), `fade20.py`,
`orbfade.py`, `thr_sis.py` as models, and `apex/fastlab.py` (`play`, `live_day`, `features`). Keep your class in
`data/research/16nov/agents/<your key>/` and run it with `lab.play_class(D, L, YourClass)` over `lab.fast_days()`
(12 sessions; 16 Nov is not in fastlab yet). To see what it does to the account, turn its trades into the
simulator's format with `lab.to_sim(day, trades)` and pass them as `extra` to
`lab.account(members=lab.LIVE_POOL + ["your_book"], extra={day: {"your_book": sim_trades}})`.
fastlab buys at the ask and sells at the bid one second later, which is stricter than the engine.

## 7. What you hand back

1. A report at `data/research/16nov/agents/<your key>/REPORT.md`: what you tested, the tables, the scripts' names.
   Keep your scripts in the same folder so the numbers can be re-run.
2. Your structured answer (the tool call you are given). Be exact in `definition`. Put numbers in `evidence`.
   `tested_variants` is the honest count of conditions or variants you tried in that line of search.

Write plainly. No hype. If a number is weak, say it is weak.
