# Open-interest money panel: what is in it (13 Dec 2026)

Instrument: NIFTY weekly options (lot 65), NIFTY futures (monthly), cash index, India VIX. 37 taped sessions,
2026-10-19 to 2026-12-11, of which 8 are expiry days (`expiry_day`). All quantities are in UNITS (shares), not lots:
rupee worth = oi x price directly. 1 crore = 1e7 rupees.

Built by `extract.py` (tapes -> aux_<day>.npz), `panel.py` (-> panel_<day>.npz, minute.parquet, strike.parquet),
checked by `verify.py` (out/verify.csv). Read these three scripts before trusting a column.

## Grid
One row a minute: `minute` 0..375, minute m is the state AS OF second 60*m after 09:15:00 IST (so minute 0 = 09:15:00,
375 = 15:30:00). Everything is causal: the last value seen at or before that second. Flow columns (vol, buy, sell,
fut_vol ...) are sums over the minute ENDING at that second.

## Measured, and how well
- Tape strikes (`K_tape`, 25-44 strikes round the money, varies by day as the index moved): bid/ask mid, OI, traded
  quantity, resting buy/sell totals, per second. `quoted` = True, `oi_src` = 1.
- Whole chain (60-73 strikes, about 1,700 points each side): OI only, from the broker's chain snapshot every ~90 s
  (`oi_src` = 2, age in `chain_age_s`). On tape strikes the snapshot and the tape agree exactly (verify.csv
  oi_match_med = 0).
- THE EXCHANGE UPDATES OPEN INTEREST ABOUT ONCE A MINUTE (verify.csv oi_tick_gap_s = 60). No OI fact is finer than a
  minute; the chain strikes are up to 90 s older still. Do not claim second-level OI effects.
- 60-94 % of the rupee worth sits on quoted strikes (verify.csv worth_quoted); about 65 % of the OI count is on tape
  strikes. The rest is priced by MODEL (next section).
- Signed volume (`buy`, `sell`, `midvol`; `fut_buy`, `fut_sell`, `fut_midv`): a rise in cumulative traded quantity
  between two packets is a buy if the last price is at or above the previous packet's ask, a sell at or below the
  previous bid, otherwise unsigned (mid). It is a packet-level classification of a snapshot feed, NOT a trade tape:
  several trades can sit in one packet. 80-98 % of option volume gets a sign. Tape strikes only.
- Feed gaps: `blackout` (a gap is open), `after_gap` (gap now or in the last 2 minutes). Flows in after_gap minutes
  hold the whole gap's volume. 23 Oct (70 gap minutes), 13 Nov (53) and 3 Dec (19) are the bad days. Mask them.
- `F` = the put-call-parity forward of the nearest expiry (the engine's `fwd`); `fut` = futures mid (monthly
  contract, so it carries a larger basis); `spot` = cash index. `T_years` = calendar time to expiry.

## Modelled (say so whenever you use it)
- `px` of a strike with no quote: Black-76 on a smile fitted to the quoted strikes each minute; beyond the last
  quoted strike the volatility follows a straight line in log-moneyness through that wing's four outermost quoted
  strikes, kept within 0.5x-4x of the edge value. Far-wing premium is therefore an extrapolation. Intrinsic worth and
  everything about settlement pain need no model.
- `iv` (one per strike, from the out-of-the-money side), `delta` (call, put), `gamma`: Black-76, r = 0, on `F`.
- `cost`: the average price the STANDING open interest was put on at, kept as an average-cost book per strike and
  side. OI that appears is booked at the mid of that minute, OI that goes leaves at average cost. Limits: (1) OI
  change is NET per minute, openings and closings inside a minute cancel; (2) history starts when a strike is first
  seen on our tapes (`first_seen` in the npz): for most strikes that is the first session after the previous
  expiry, with the whole opening OI booked at that morning's first price. On the 13 near-the-money strikes of the next
  expiry the book starts a week earlier. So `cost` is "average price since it became the front week on our tape",
  not the writers' true lifetime average. (3) It assumes every open contract has a writer who holds it naked; spreads
  and hedged books are invisible.
- `writer_pnl` = oi x (cost - px): mark-to-market gain (+) or loss (-) of that standing book, rupees.
- `money_in` = running sum over the day of (minute's net OI change x price): premium attached to today's net change.

## Aggregates (minute.parquet, and `agg_<name>` in the npz)
oi_call/put; worth_call/put (rupees, quoted + modelled) and worth_*_quoted; intr_call/put (in-the-money rupees);
maxpain (settlement level, 10-point grid, that minimises what holders are paid = sum of intrinsic at that level),
pain_min, pain_now (the same sum at F); the npz also has the whole curve `pain` [minute, pain_X];
pain_slope = call OI already in the money - put OI already in the money: rupees per index point the option writers
as a body lose (+) if the index SETTLES one point higher (negative: they gain). It is zero at maxpain by construction;
delta_call, delta_put (OI x delta summed: rupees a point NOW, before expiry); gamma_call, gamma_put (OI x gamma);
wpnl_call/put; money_in_call/put; vol/buy/sell by side;
cwall_* = the largest call OI at or above F in the whole chain (K, oi, worth, cost, dist = points from F);
pwall_* = the largest put OI at or below F; c_centroid, p_centroid = OI-weighted mean strike of each side;
fut, fut_ltp, fut_vwap (exchange VWAP of the day), fut_oi, fut_tbq/tsq (resting totals), fut_vol/buy/sell/midv,
spot, vix, basis = fut - spot, fwd_minus_spot; oi2_*/worth2_* = next expiry (13 strikes only).
The dealer/customer split of OI is NOT observable. Any "dealer gamma" needs a stated sign assumption.

## Per strike (strike.parquet; arrays [minute, K, side] in the npz, side 0 = CE, 1 = PE)
oi, oi_src, px, quoted, iv, delta, gamma, cost, money_in, vol, buy, sell, midvol, tbq, tsq, spread.
npz extras: intrinsic, worth, intrinsic_worth, writer_pnl, day_vwap, pain, pain_X, first_seen, and the next expiry
(K2, oi2, px2, ttq2, cost2). Per-second raw arrays, if a minute is too coarse for prices:
research/itm5dec/out/opt_<day>.npz (ltp, bid, ask, avg, oi, ttq, tbq, tsq [22501, K, 2]) and out/aux_<day>.npz
(fut [22501, 10] = ltp, bid, bidq, ask, askq, avg, oi, ttq, tbq, tsq; fbuy, fsell, spot, vix, obuy, osell).

## Load
```python
import numpy as np, pandas as pd
m = pd.read_parquet("research/oiregime13dec/out/minute.parquet")   # 13,912 rows
s = pd.read_parquet("research/oiregime13dec/out/strike.parquet")   # 1.67 M rows
p = np.load("research/oiregime13dec/out/panel_2026-12-11.npz", allow_pickle=True)
```
