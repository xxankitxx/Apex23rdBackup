# Flow: who is acting at each strike (13 Dec 2026)

Specialist angle: signed option volume, net OI change, resting quantity and premium response, minute by minute, on the
37 taped sessions. Discovery = 23 sessions to 20 Nov (18 normal, 5 expiry). Held-back = 14 sessions from 23 Nov
(11 normal, 3 expiry). Trades were not opened. Everything below is on TAPE strikes only (25-44 strikes round the money).

**The short version.** The decomposition works as bookkeeping (|dOI| <= V holds in 99.1-99.9 % of intervals) and it
describes the tape well, but it does not forecast it. Option flow FOLLOWS the index by one to five minutes; it does
not lead it. One description survives both columns: when the index pushes, the side being run over is closed and the
side left behind is built. No flow regime, wall-approach reading, absorption event or delta-flow regression predicted
the next 5-60 minutes on the held-back days. Three leads read off discovery days all failed held-back.

## 1. Opening versus closing trades

### Method (s1_build.py)
The exchange republishes each strike's OI once a minute, each strike at its own second of the minute. For one strike
and side let t_1 < t_2 < ... be the seconds at which its OI changes. For interval i:

    dOI_i = OI(t_i) - OI(t_{i-1})
    V_i, B_i, S_i = traded, buyer-signed, seller-signed quantity in (t_{i-1} - L, t_i - L],  L = 2 s
    open_i = min(max(dOI_i, 0), V_i)      close_i = min(max(-dOI_i, 0), V_i)      b_i = B_i / (B_i + S_i)
    long opening  LO = open x b          writing            WR = open x (1 - b)
    short covering SC = close x b        long liquidation   LL = close x (1 - b)
    rupees = quantity x mean mid price of the interval

Each interval is credited to grid minute m with 60(m-1) < t_i <= 60m (known at minute m). Files: out/flow_<day>.npz
[minute, tape strike, side] for V, B, S, dOI, LO, WR, SC, LL (units) and LO_r, WR_r, SC_r, LL_r, V_r (rupees);
out/strike_cum.parquet = the day's cumulative rupees per strike and side.

### Alignment test (discovery days only)
Rank correlation, inside each strike-day, of |dOI| at an OI tick with the volume of the 60 s window ending L seconds
before the tick, averaged over 23 days:

| L (s) | -20 | -8 | 0 | 4 | 8 | 20 | 40 | 60 | 120 |
|---|---|---|---|---|---|---|---|---|---|
| corr | 0.497 | 0.536 | 0.556 | 0.554 | 0.548 | 0.518 | 0.452 | 0.383 | 0.317 |

Best lag was 0 s on 11 days, 4 s on 11 days, -4 s on 1 day; L = 2 s was used. On the one-minute grid the best lag was
0 minutes on 23 of 23 days (corr 0.487 at 0, 0.450 at 1, 0.343 at 2, 0.309 at 3, 0.344 at -1). One method, one lag.

### What it shows
- |dOI| > V (impossible if aligned and complete) in 0.1-0.9 % of intervals on every day except 23 Oct (25.8 %, the
  70-minute feed gap day). Those intervals are clipped to V.
- Only 10.9 % of traded quantity (discovery; range 7.7-13.9 %) and 11.3 % (held-back; 8.3-13.3 %) is a net OI change.
  That is the FLOOR on position-changing volume; the ceiling is (V + |dOI|)/2, about 55 %. The other 89 % changed
  hands with no net change inside a minute: day trading, or openings and closings cancelling.
- Average rupees a day classified, all tape strikes: LO 1,508 cr, WR 1,522 cr, SC 1,469 cr, LL 1,526 cr, out of
  52,741 cr turnover. By bucket (crore a day, steps of 50 from the at-the-money strike, counted out of the money:
  itm <= -2, atm -1..1, o13 2..4, o4p >= 5):

| | calls normal | calls expiry | puts normal | puts expiry |
|---|---|---|---|---|
| LO itm / atm / o13 / o4p | 125 / 383 / 129 / 83 | 171 / 560 / 116 / 27 | 136 / 390 / 151 / 91 | 225 / 552 / 98 / 19 |
| WR itm / atm / o13 / o4p | 120 / 378 / 133 / 87 | 187 / 622 / 130 / 30 | 133 / 379 / 153 / 94 | 233 / 581 / 105 / 20 |
| SC itm / atm / o13 / o4p | 367 / 251 / 91 / 57 | 591 / 382 / 42 / 15 | 201 / 204 / 100 / 70 | 480 / 394 / 46 / 12 |
| LL itm / atm / o13 / o4p | 344 / 286 / 106 / 64 | 539 / 388 / 53 / 17 | 185 / 240 / 125 / 80 | 439 / 396 / 55 / 13 |

- "Fresh writing money" and "fresh buying money" are almost the same number at every strike: the writing share of
  opening rupees per minute has median 0.508 (calls) and 0.506 (puts), quartiles 0.43-0.59. Every opened contract
  has a buyer and a writer; the split only says who crossed the spread.

### Error sources, measured where possible
1. **The signing follows the option's own price.** Buyer-signed share of call volume: 0.582 when the index rose more
   than 1 sd in two minutes, 0.479 flat, 0.382 when it fell (up > down on 23 of 23 discovery days and 14 of 14
   held-back days; puts mirror: 0.390 / 0.493 / 0.587). A packet-level rule that calls a print at or above the
   previous ask a buy cannot tell a buyer lifting from a quote that moved up between packets. So LO against WR, and
   SC against LL, largely echo the index's last move. The OI sign (opening against closing) does not have this flaw.
2. OI is netted over the minute; openings and closings inside it cancel.
3. A flow is credited up to 60 s after the trades (the OI tick is the clock). In lead-lag work minute m's flow
   overlaps the index change of minutes m-1 and m; only lag >= 1 is a forecast.
4. No trade tape, no participant codes; a spread or a roll shows as separate legs at each strike; transfers
   (new writer replaces old) leave no trace.

## 2. The money ladder and lead-lag (s2_panel.py, s2_leadlag.py)

out/feat.parquet holds, per minute, rupees of each quadrant by side and bucket. Series tested (fixed before running):
otm_buy = LO_c(o13+o4p) - LO_p(o13+o4p); wr_lean = WR_p(atm+o13) - WR_c(atm+o13); sc_dir = SC_c - SC_p;
sflow = sum (B-S) x delta; fflow = futures buy - sell; r = the index's own one-minute change (price-only baseline).
corr_k = correlation inside a day of x[m] with r[m+k], averaged over days. Normal days, discovery | held-back:

| series | k = -3 (flow after price) | k = -1 | k = 0 | k = +1 | k = +3 | largest abs over k = +1..+10 |
|---|---|---|---|---|---|---|
| otm_buy | -0.171 / -0.168 | +0.280 / +0.277 | -0.053 / -0.063 | -0.008 / -0.007 | -0.028 / +0.014 | 0.054 / 0.039 |
| wr_lean | +0.265 / +0.201 | -0.004 / -0.039 | +0.094 / +0.112 | +0.013 / +0.014 | +0.016 / -0.000 | 0.032 / 0.025 |
| sc_dir | +0.195 / +0.201 | +0.278 / +0.246 | +0.112 / +0.139 | +0.000 / -0.002 | +0.004 / -0.050 | 0.020 / 0.050 |
| sflow | +0.021 / +0.008 | +0.600 / +0.631 | +0.333 / +0.385 | +0.005 / +0.024 | -0.019 / -0.060 | 0.032 / 0.060 |
| fflow | +0.063 / +0.041 | +0.184 / +0.150 | +0.388 / +0.396 | -0.020 / -0.016 | -0.004 / -0.016 | 0.032 / 0.050 |

Placebo (the flow of the next day of the same kind at the same clock minute): every entry within +/-0.05.
Reading: at k <= 0 the correlations are large and the same in both columns (t over days 6 to 30). At k >= 1 the
largest entry is 0.06 against a placebo band of 0.05, and the only cell that keeps its sign and size in both columns
is otm_buy six minutes ahead (+0.054, +0.039): one cell of 50, 0.3 % of variance. **The flow comes after the price.** After a rise, call shorts are covered (sc_dir +),
puts are written and opened underneath (wr_lean +), and OTM opening shifts to the puts (otm_buy -).

Trailing 5 minutes against move_h, per-day correlation: nothing at 5, 15, 30 minutes for any series in either column.
At 60 minutes otm_buy is +0.118 (14/18 days) discovery and +0.127 (8/11) held-back, but the index's own last move
has -0.073 (2/18 days positive) and -0.086 (3/11) by the same measure (a within-day correlation of a move with what
follows it is biased negative), and otm_buy is the mirror of the last move. In the pooled regression of section 5,
which carries the index's own move as a control, adding it LOWERS the held-back fit. Not a finding.

Writers leaning before stalls (atm+o13, trailing 15 minutes, Spearman with the next 30 minutes inside each day):
writing share of turnover against range_30: +0.154 discovery, +0.117 held-back; but the other-day placebo gives
+0.219: it is the clock (more opening and more range in the morning). Against eff_30: -0.074 (6/18 days positive)
discovery, -0.005 held-back. Both-sides writing min(WR_c, WR_p)/turnover: the same picture (+0.140 against +0.142
placebo). **Heavier writing does not come before a stall.** Expiry days (5 and 3): nothing consistent.

## 3. Resting liquidity and premium response at the walls (s3_walls.py, s3_report.py)

    res = d(px) - delta x dF - 0.5 x gamma x dF^2 - theta x dt       (rupees per unit per minute, Black-76, r = 0)
    res_K = a x vega_K + e_K        a = the minute's common volatility shift; e_K = strike-specific residual
    e_K > 0: premium held up at that strike; e_K < 0: held down

Because F is the put-call-parity forward, the call and the put of one strike have the same residual: it is that
strike's volatility change. "Calls held up, puts held down" at one strike is not observable here.
Mean residual per minute on normal days is negative in every bucket (-0.005 to -0.10 % of price): premium decays
faster in trading hours than calendar-time theta says. The strike-specific part averages near zero with a typical
size of 0.2-0.5 % of price a minute near the money, 1 % in the far wing (3-7 % on expiry days): mostly quote noise.

Approach episode (one rule, fixed first): the call wall (largest call OI at or above F), on tape, unchanged 15
minutes, 0 < K - F <= 75, F up >= 10 points in 15 minutes, minute 20-345, first minute after 30 without. Puts
mirrored. Placebo: the same rule on the nearest multiple of 100 beyond F that is NOT the wall.
Walls sit further away than the nearest round strike at the moment of approach (53 against 36 points on discovery), so the
comparison is made in one model, outcome ~ dist + mv15 + is_wall (changed after the first discovery table, before
the held-back run).

| | discovery | held-back |
|---|---|---|
| wall episodes / days | 65 / 15 | 50 / 12 |
| round-number episodes / days | 115 / 23 | 72 / 14 |
| breached within 30 min: wall, round (raw) | 0.29, 0.48 | 0.28, 0.40 |
| is_wall effect on breach at equal distance and speed | -0.004 [-0.130, +0.124] | +0.013 [-0.155, +0.155] |
| is_wall effect on the next 30-minute move toward the strike (points) | +3.1 [-11.8, +19.4] | +3.1 [-11.7, +16.0] |
| is_wall effect on range_30 (points) | -6.9 [-17.9, +5.1] | -8.9 [-20.0, +2.2] |
| sell-side resting quantity of the wall's option, 15-minute log change | +0.014 | -0.018 |
| is_wall effect on that change | -0.036 [-0.094, +0.011] | -0.019 [-0.077, +0.034] |
| strike-specific premium residual over the approach, % of price: is_wall effect | -0.7 [-1.8, +0.1] | -3.2 [-6.1, +0.2] |

- **A wall is breached no less often than a plain round strike at the same distance.** Both columns.
- Sell-side resting quantity in the wall's option neither grows nor is pulled on the way in (+1.4 % and -1.8 % in
  15 minutes; at non-wall round strikes on discovery normal days it grows about 9 %, which is the option becoming
  nearer the money). The bid side grows about 4 % in both columns. Spread is 0.2-0.3 % of price throughout.
- The wall strike's premium is not held down more than a round strike's (the interval includes zero in both columns).

Three leads read off the discovery wall episodes, frozen, then run once on held-back (all days pooled):

| lead (wall episodes) | discovery: breach yes / no, difference | held-back: breach yes / no, difference |
|---|---|---|
| H1 premium held up at the wall on the way in (e > 0) -> more breaches | 0.48 (n 23) / 0.19 (n 42), +0.29 [+0.03, +0.52] | 0.24 (n 17) / 0.30 (n 33), -0.07 [-0.32, +0.19] |
| H2 writing above buying in the wall strike's opening flow -> fewer breaches | 0.07 (n 15) / 0.36 (n 50), -0.29 [-0.48, -0.11]; move_30 -37 [-56, -18] | 0.19 (n 16) / 0.32 (n 34), -0.14 [-0.38, +0.12]; move_30 +5 [-21, +30] |
| H3 sell-side resting grew -> less follow-through (move_30) | -16.8 [-38.2, +8.7] | -6.6 [-28.2, +17.1] |

**All three failed.** H2 keeps its sign on breaches but the interval spans zero and the move reverses sign.
A fourth pattern seen in the placebo set (round strikes: sell-side resting grew -> more breaches, +0.34 discovery,
+0.17 held-back) falls to +0.20 [+0.07, +0.35] and -0.02 [-0.16, +0.12] once distance and speed are held equal.

## 4. Absorption and exhaustion (s4_absorb.py; one definition, run once, nothing tuned)

A. One-way flow event: strike within 4 steps, 5 minutes, |B - S|/(B + S) >= 0.20, turnover >= 1.5 x that strike's
day-so-far mean, one a strike-side per 15 minutes. ABSORBED = the premium residual went against the aggressor;
FOLLOWED = with it. dirn = the index direction the aggressor wants. Normal days:

| | discovery (18 days) | held-back (11 days) |
|---|---|---|
| events, absorbed share | 1,164, 41 % | 721, 50 % |
| dirn x the index move of the LAST 5 minutes | +29.2 [+24.7, +35.3] | +31.5 [+25.4, +39.0] |
| all events, dirn x move_15 | +3.3 [+0.4, +5.9] | -3.4 [-16.8, +4.7] |
| all events, dirn x move_30 | +3.6 [-2.4, +8.5] | +4.4 [-10.9, +15.9] |
| absorbed minus followed, dirn x move_15 | -1.6 [-5.5, +2.2] | -7.3 [-26.5, +4.0] |
| absorbed minus followed, dirn x move_30 | -3.1 [-7.1, +1.1] | -6.3 [-28.1, +8.5] |
| placebo: the index's own last-5-minute direction x move_30 | +5.2 [-1.0, +10.5] | +4.0 [-11.9, +16.8] |

One-way option flow arrives with a 29-31 point index move already behind it. What follows is no different from
what follows the index's own move, and absorbed events are not followed by a move against the aggressor that
clears zero in either column. Expiry days (220 and 119 events on 5 and 3 days): signs differ between columns.

B. A wall's OI collapsing: the wall of 15 minutes ago lost >= 5 % of its OI with F within 75 points or through it;
"covering" if buyer-signed closing rupees exceed seller-signed. Normal days, next-30-minute move in the direction
of the break, covering minus no-collapse baseline: discovery +14.8 [+0.6, +35.9] (22 events on 11 days against 62);
held-back -0.9 [-22.7, +23.1] (18 events on 9 days against 65). **Not repeated.** Expiry days: -3.8 and -2.9, both
intervals span zero. The covering events come with a 50-point move already made (mv15 +50 to +67).

## 5. Informed or not (s5_informed.py; two windows, three models, fixed first, run once)

Rows every 5 minutes from 09:45. y_h = move_h/(sd1 sqrt h). Controls: ret = the index's own last w minutes, ffl =
futures signed flow over w. Tested: odf = sum (B - S) x delta over w. Model C: controls. Model F: C + odf.
Model G: C + opening part + closing part + otm_buy. Fitted on discovery; gain = 1 - SSE(model)/SSE(C) on held-back.
Normal days, w = 15:

| h | odf coefficient, discovery | odf coefficient, held-back | held-back gain of F over C | better on days | gain of G over C |
|---|---|---|---|---|---|
| 5 | +0.128 [+0.054, +0.226] | -0.016 [-0.168, +0.160] | -0.0056 [-0.0201, +0.0056] | 6/11 | -0.0138 |
| 15 | +0.091 [-0.016, +0.190] | +0.013 [-0.157, +0.325] | -0.0014 [-0.0127, +0.0089] | 7/11 | -0.0255 |
| 30 | +0.015 [-0.147, +0.145] | +0.100 [-0.099, +0.477] | +0.0009 [-0.0012, +0.0025] | 6/11 | -0.0324 |
| 60 | +0.037 [-0.118, +0.175] | +0.167 [-0.064, +0.528] | +0.0027 [-0.0028, +0.0061] | 6/11 | -0.0228 |

w = 5: the same (gains -0.0037, -0.0031, -0.0001, +0.0032; better on 4, 5, 5, 6 of 11 days). The controls
themselves explain 0.1-1.7 % of held-back variance. Expiry days (5 and 3): odf positive on discovery at h = 5, 15, 30
(+0.14, +0.18, +0.08, intervals above zero), held-back gains -0.0001, -0.0035, +0.0116, +0.0091 with intervals
spanning zero on 3 days. **Signed option delta flow adds nothing to the next 5-60 minutes beyond the futures flow and
the index's own move.** The in-sample coefficient at 5 minutes did not survive.

## 6. Flow regimes (s6_regimes.py -> labels.parquet, out/episodes.csv)

Zone = strikes from one step in the money to four steps out, each side. Trailing 15 minutes, rupees:
W writing, L long opening, S short covering, Q long liquidation; nop = (W + L) - (S + Q);
z = (F[m] - F[m-15])/(sd1 sqrt 15), sd1 = sd of one-minute changes on the day so far;
act = zone turnover of the last 15 minutes / its median on the day so far. Thresholds fixed first: z 1.0, act 0.6,
three minutes of persistence. First match wins:

| regime | rule |
|---|---|
| UP_CALLWRITE (call writers adding into strength) | z >= 1, nop_c > 0, Wc > Lc |
| UP_CHASE (buyers chasing) | z >= 1, nop_c > 0, Lc >= Wc |
| UP_SQUEEZE (short-covering squeeze) | z >= 1, nop_c <= 0, Sc > Qc |
| UP_TAKEPROFIT (call longs selling out) | z >= 1, nop_c <= 0, Sc <= Qc |
| DN_PUTWRITE, DN_CHASE, DN_SQUEEZE, DN_TAKEPROFIT | the mirror on the put side with z <= -1 |
| QUIET | abs z < 1, act < 0.6 |
| LEAN_BOTH (writers leaning both sides) | abs z < 1, nop_c > 0, nop_p > 0, Wc > Lc, Wp > Lp |
| LIQUIDATION | abs z < 1, nop_c < 0, nop_p < 0, Qc + Qp > Sc + Sp |
| NEUTRAL | anything else; NA = feed gap in the window or before 09:36 |

An episode is a run of >= 3 equal minutes, declared at its third minute. Share of minutes / episodes a day /
median minutes:

| | UP_SQUEEZE | DN_SQUEEZE | UP_CHASE | DN_CHASE | UP_CALLWRITE | DN_PUTWRITE | QUIET | LEAN_BOTH | LIQUIDATION | NEUTRAL |
|---|---|---|---|---|---|---|---|---|---|---|
| discovery normal | 4.9 % / 2.8 / 6 | 2.7 % / 1.6 / 8 | 1.0 % / 1.2 / 4 | 1.1 % / 1.3 / 4 | 0.2 % / 0.3 / 4 | 0 | 10.9 % / 3.8 / 8 | 1.2 % / 1.3 / 4 | 4.0 % / 1.6 / 6 | 44.6 % / 15.5 / 9 |
| held-back normal | 5.1 % / 2.5 / 8 | 3.7 % / 2.4 / 6 | 1.4 % / 1.5 / 5 | 0.9 % / 1.4 / 4 | 0.3 % / 0.6 / 3 | 0.1 % | 11.7 % / 4.0 / 10 | 0.7 % / 0.9 / 4 | 3.6 % / 2.5 / 5 | 41.6 % / 15.8 / 8 |
| discovery expiry | 6.9 % / 3.8 / 7 | 4.7 % / 2.8 / 6 | 0.1 % | 0 | 0.2 % | 0 | 5.0 % / 2.4 / 7 | 1.9 % / 2.8 / 4 | 1.8 % / 1.6 / 6 | 47.5 % / 19.4 / 8 |

### The one description that holds in both columns
Net opening rupees of the zone over 15 minutes (crore), by what the index is doing:

| | push up: calls | push up: puts | push down: calls | push down: puts | no push: calls, puts |
|---|---|---|---|---|---|
| discovery normal (737 up, 523 down minutes) | -21.5 (positive on 3/18 days) | +37.4 (18/18) | +25.2 (18/18) | -13.3 (6/18) | +6.5, +10.4 |
| held-back normal (471, 388) | -12.4 (5/11) | +20.3 (7/11) | +27.3 (10/11) | -13.5 (2/11) | +11.2, +8.4 |
| discovery expiry (224, 161) | -56.7 (0/5) | +50.8 (5/5) | +44.5 (5/5) | -54.7 (0/5) | +13.6, +15.8 |
| held-back expiry (74, 91) | -62.1 (1/3) | +69.2 (2/3) | +56.4 (3/3) | -55.2 (0/3) | +27.9, +4.4 |

In a push the threatened side's OI is falling in 62-69 % of minutes on normal days and 77-92 % on expiry days, and
the other side's OI is rising in 62-79 % and 86-91 %. **Writers do not add into strength at the money; they get
out, and the position is rebuilt behind the move.** "Call writers adding into strength" is 0.2-0.3 % of minutes;
"put writers adding into weakness" is all but absent (one episode in 37 days). The four-way split inside a push
(squeeze / take-profit / chase / write) is mostly decided by the signing, which follows the price (section 1), so
only the OI-up against OI-down half of it should be trusted.

### What the index did after each regime
Trend regimes, outcome = direction x move_h, each state against the other trend onsets (price-only baseline =
"a 1-sd push in 15 minutes, whatever the flow"). Normal days, episode onsets:

| | discovery n, d x move_30, against the rest | held-back n, d x move_30, against the rest |
|---|---|---|
| all trend onsets | 139, +4.2 [-4.3, +13.7] | 101, +2.8 [-7.9, +13.0] |
| SQUEEZE | 78, +7.1, +6.4 [-7.5, +18.1] | 54, +4.7, +3.9 [-12.5, +21.2] |
| CHASE | 45, +2.4, -2.7 [-13.2, +11.2] | 32, +4.3, +2.2 [-12.0, +14.9] |
| WRITE | 5, +1.9, -2.5 [-23.1, +27.9] | 8, -6.9, -10.6 [-48.3, +29.1] |
| TAKEPROFIT | 11, -7.5, -12.7 [-35.1, +12.2] | 7, -7.5, -11.0 [-40.0, +10.9] |

No state separates a push that continues from one that fails, at 15, 30 or 60 minutes, in either column, by
onsets or by minutes. Per-day sign tests: UP_SQUEEZE 10/16 and 5/8 days positive, DN_SQUEEZE 5/13 and 4/9.
Expiry days: after a 1-sd push the index gave back 15.7 points in 30 minutes on discovery (39 onsets, 5 days,
[-40.8, +10.5]) and 15.6 on held-back (12 onsets on 2 days): a price-only fade, the same whatever the flow, and too
few days to call.

Non-trend regimes against NEUTRAL, nrange = range_30/(sd1 sqrt 30), normal days:

| | discovery | held-back | other-day placebo (disc / held) |
|---|---|---|---|
| QUIET, nrange difference | -0.13 [-0.24, -0.02]; at equal past range -0.07 [-0.18, +0.04] | -0.03 [-0.12, +0.07]; +0.06 [-0.03, +0.16] | +0.01 / +0.12 |
| LEAN_BOTH (70 and 25 minutes) | +0.02 [-0.18, +0.26] | +0.19 [-0.22, +0.62] | +0.02 / +0.12 |
| LIQUIDATION | -0.36 [-0.48, -0.26]; at equal past range -0.34 [-0.47, -0.24] | -0.13 [-0.36, +0.03]; -0.20 [-0.45, -0.02] | +0.04 / +0.29 |

- QUIET does not forecast a quiet half hour once the last 15 minutes' own range is held equal; failed held-back.
- LEAN_BOTH: too rare to say anything (1.2 % and 0.7 % of minutes) and no sign of a stall after it.
- LIQUIDATION is mostly the end of the day: half of its minutes fall between 15:03 and 15:19, 9 % before 14:45.
  Both sides are closed out into the close on normal days. Only 55 discovery minutes (8 days) and 32 held-back
  minutes (8 days) have a 30-minute outcome at all; on those the range was lower than NEUTRAL's on 8 of 8 and 7 of 8
  days. It points the same way in both columns but rests on 8 days each and on late-afternoon minutes; treat it as a
  description of the last hour, not as a tool.
- Expiry days: 32 and 9 LIQUIDATION minutes, opposite signs. Nothing.

## What did NOT hold (all of it, in one place)
1. Aggressive OTM buying with OI rising does not show up before index moves (lead-lag flat at every lag >= 1 minute).
2. Aggressive writing with OI rising does not show up before stalls (the raw link is the clock).
3. Walls are not defended in the book: resting sell quantity does not grow on approach, premium is not held down
   more than at a round strike, and a wall is breached as often as a round strike at the same distance.
4. H1, H2, H3 (premium held up, writing above buying, resting growth at the wall) each looked real on discovery and
   failed held-back.
5. Absorbed one-way flow is not followed by a move against the aggressor.
6. Short covering through a wall: +14.8 points on discovery, -0.9 held-back.
7. Signed option delta flow is not informed beyond futures flow and the index's own move.
8. None of the eight trend regimes changes what the index does next. QUIET and LEAN_BOTH change nothing.

## Variants tried before freezing
Lag: one scan, one choice. Ladder: six series and three stall measures, fixed first, no changes. Walls: one episode
rule; one change of the comparison (distance-matched model) after the first discovery table; three hypotheses read
off discovery, each run once on held-back. Absorption and wall collapse: one definition each, discovery and
held-back computed in the same run, nothing changed afterwards. Regression: two windows by three models, fixed
first. Regimes: one rule set with thresholds chosen before outcomes; one control (past 15-minute range) added after
the discovery non-trend table and before the held-back one. No threshold was moved after a held-back number was seen.

## Limits of the data for this angle
- A snapshot feed: several trades in one packet, signed as one; the signing follows the price (0.58 against 0.38).
- OI once a minute per strike, net; 89 % of volume leaves no OI trace.
- No participant codes: "writer" means the seller of an opening contract, not a dealer, a fund or a hedger.
  Hedging and directional demand cannot be told apart. Multi-leg trades look like separate legs.
- Tape strikes only (about 700 points each side); the far wing (o4p) is cut off and the whole-chain OI of other
  strikes has no volume or quotes.
- Call and put premium residuals of one strike are identical by construction (F is the parity forward).
- 37 days, of which 8 expiry days (5 + 3): expiry-day statements are descriptions, not tests.
- 23 Oct, 13 Nov, 3 Dec: feed gaps; those minutes are masked, and 23 Oct's decomposition is unreliable throughout.

## Files
Scripts: flowlib.py, s1_build.py, s2_panel.py, s2_leadlag.py, s3_walls.py, s3_report.py, s4_absorb.py,
s5_informed.py, s6_regimes.py, s7_extra.py (run in that order; s1 `scan` then `build 2`).
labels.parquet: day, minute, expiry_day, F, z15, act15, sd1, the eight 15-minute quadrant sums of the zone in crore
(wr/lo/sc/ll x c/p), nop_c_cr, nop_p_cr, turn15_cr, dflow15 (rupees a point), fflow15, the day's cumulative
quadrants over all tape strikes (cum_*), gap, regime, regime_on, episode_onset, run. All causal, 37 days x 376.
out/: flow_<day>.npz, resid_<day>.npz, feat.parquet, strike_cum.parquet, approach.parquet, absorb_events.parquet,
wall_collapse.parquet, episodes.csv, onsets.csv, and the text tables leadlag_*.txt, walls.txt, absorb.txt,
informed.txt, regimes.txt, extra.txt.

## Dated regime onsets (every episode outside NEUTRAL and QUIET that lasted 10 minutes or more: 84 on 34 days)
These are the onsets the rule held longest, so the label itself is not in doubt. They are descriptions: after the 62
long squeezes the index went on in the same direction over 30 minutes in 21 of 36 (discovery) and 13 of 21
(held-back) cases with an outcome. Set D = discovery, H = held-back. W writing, L long opening, S short covering,
Q long liquidation of the threatened side, crore over the last 15 minutes; moves in index points from the onset.

| day | set | onset | regime | min | F | z | money in the last 15 min (crore) | move 15 / 30 / 60 | range 30 |
|---|---|---|---|---|---|---|---|---|---|
| 2026-10-21 | D | 10:11 | DN_SQUEEZE | 11 | 22981 | -1.5 | puts: W 24 L 26 S 43 Q 40; calls net +62 | -24 / +12 / -27 | 61 |
| 2026-10-21 | D | 11:23 | DN_SQUEEZE | 17 | 22912 | -1.5 | puts: W 11 L 13 S 35 Q 25; calls net +24 | -30 / -81 / -180 | 86 |
| 2026-10-21 | D | 11:42 | DN_SQUEEZE | 10 | 22839 | -1.5 | puts: W 11 L 12 S 33 Q 30; calls net +45 | -20 / -52 / -76 | 56 |
| 2026-10-21 | D | 11:56 | LEAN_BOTH | 10 | 22843 | +0.1 | calls net +55, puts net +22 | -41 / -109 / -78 | 122 |
| 2026-10-21 | D | 12:20 | DN_SQUEEZE | 11 | 22744 | -1.9 | puts: W 10 L 13 S 29 Q 22; calls net +58 | +27 / +14 / +9 | 61 |
| 2026-10-21 | D | 15:19 | LIQUIDATION | 11 | 22733 | +0.3 | calls net -28, puts net -3 | n/a / n/a / n/a | n/a |
| 2026-10-22 | D | 11:47 | DN_SQUEEZE | 16 | 22665 | -2.0 | puts: W 8 L 11 S 26 Q 20; calls net -15 | -13 / -38 / -18 | 50 |
| 2026-10-22 | D | 12:55 | UP_SQUEEZE | 11 | 22774 | +2.1 | calls: W 6 L 6 S 17 Q 12; puts net -12 | -42 / -96 / -98 | 96 |
| 2026-10-22 | D | 15:05 | LIQUIDATION | 16 | 22686 | -0.6 | calls net -6, puts net -17 | +38 / n/a / n/a | n/a |
| 2026-10-23 | D | 10:08 | DN_CHASE | 11 | 22606 | -1.7 | puts: W 97 L 197 S 192 Q 87; calls net -38 | -43 / -67 / -110 | 93 |
| 2026-10-23 | D | 13:41 | UP_SQUEEZE | 12 | 22597 | +2.9 | calls: W 7 L 11 S 38 Q 29; puts net +6 | +41 / +36 / +36 | 73 |
| 2026-10-23 | D | 15:13 | LIQUIDATION | 20 | 22562 | +0.3 | calls net -10, puts net -23 | +5 / n/a / n/a | n/a |
| 2026-10-26 | D | 09:59 | UP_SQUEEZE | 16 | 22724 | +2.7 | calls: W 19 L 20 S 53 Q 39; puts net +129 | +25 / -4 / -37 | 74 |
| 2026-10-26 | D | 15:08 | LIQUIDATION | 22 | 22755 | -0.1 | calls net -23, puts net -14 | +13 / n/a / n/a | n/a |
| 2026-10-27 (exp) | D | 13:11 | DN_SQUEEZE | 16 | 22725 | -1.6 | puts: W 8 L 8 S 49 Q 42; calls net +45 | -26 / -30 / -48 | 53 |
| 2026-10-27 (exp) | D | 14:39 | UP_SQUEEZE | 15 | 22744 | +2.3 | calls: W 10 L 10 S 34 Q 27; puts net +10 | +26 / +21 / n/a | 64 |
| 2026-10-28 | D | 12:46 | UP_SQUEEZE | 19 | 22720 | +1.7 | calls: W 5 L 5 S 36 Q 25; puts net -0 | +76 / +19 / +38 | 79 |
| 2026-10-29 | D | 12:49 | DN_SQUEEZE | 11 | 22818 | -1.4 | puts: W 2 L 2 S 16 Q 13; calls net -2 | +26 / +36 / +66 | 54 |
| 2026-10-29 | D | 14:28 | UP_SQUEEZE | 15 | 22964 | +1.7 | calls: W 8 L 7 S 28 Q 13; puts net +20 | +0 / +5 / +7 | 22 |
| 2026-10-30 | D | 15:02 | LIQUIDATION | 26 | 23019 | -0.3 | calls net -15, puts net -30 | +5 / n/a / n/a | n/a |
| 2026-11-02 | D | 12:13 | UP_SQUEEZE | 14 | 23338 | +2.0 | calls: W 16 L 20 S 59 Q 46; puts net -6 | -2 / -49 / -142 | 70 |
| 2026-11-02 | D | 13:06 | DN_SQUEEZE | 16 | 23247 | -1.8 | puts: W 12 L 18 S 58 Q 45; calls net +46 | -13 / -49 / -8 | 58 |
| 2026-11-02 | D | 14:39 | UP_SQUEEZE | 14 | 23306 | +1.7 | calls: W 8 L 9 S 69 Q 58; puts net +38 | +1 / -7 / n/a | 27 |
| 2026-11-02 | D | 15:07 | LIQUIDATION | 16 | 23294 | -0.3 | calls net -20, puts net -16 | +32 / n/a / n/a | n/a |
| 2026-11-03 (exp) | D | 12:14 | DN_SQUEEZE | 14 | 23649 | -1.3 | puts: W 27 L 31 S 54 Q 48; calls net -11 | +18 / +3 / +42 | 40 |
| 2026-11-03 (exp) | D | 15:21 | UP_SQUEEZE | 12 | 23768 | +2.6 | calls: W 2 L 3 S 45 Q 43; puts net +3 | n/a / n/a / n/a | n/a |
| 2026-11-04 | D | 09:39 | LEAN_BOTH | 14 | 23888 | +0.6 | calls net +79, puts net +109 | +39 / +13 / -66 | 50 |
| 2026-11-04 | D | 10:25 | DN_SQUEEZE | 10 | 23817 | -2.1 | puts: W 15 L 16 S 26 Q 18; calls net -1 | +5 / +6 / +7 | 78 |
| 2026-11-04 | D | 13:38 | UP_SQUEEZE | 11 | 23905 | +1.2 | calls: W 9 L 8 S 48 Q 36; puts net +27 | -17 / -49 / -1 | 72 |
| 2026-11-05 | D | 09:48 | UP_SQUEEZE | 12 | 24395 | +2.4 | calls: W 23 L 25 S 29 Q 21; puts net +94 | -16 / -10 / -38 | 74 |
| 2026-11-05 | D | 13:40 | UP_SQUEEZE | 18 | 24536 | +1.9 | calls: W 6 L 7 S 26 Q 15; puts net +32 | +29 / +38 / +20 | 47 |
| 2026-11-05 | D | 14:23 | DN_SQUEEZE | 11 | 24522 | -2.1 | puts: W 8 L 10 S 19 Q 11; calls net -0 | +34 / +38 / +32 | 56 |
| 2026-11-05 | D | 15:09 | LIQUIDATION | 12 | 24555 | -0.3 | calls net -5, puts net -18 | -8 / n/a / n/a | n/a |
| 2026-11-06 | D | 12:19 | UP_SQUEEZE | 12 | 24669 | +1.8 | calls: W 18 L 22 S 40 Q 30; puts net +11 | +16 / +21 / +80 | 33 |
| 2026-11-06 | D | 13:17 | UP_SQUEEZE | 13 | 24750 | +2.2 | calls: W 26 L 29 S 52 Q 39; puts net +16 | -13 / +62 / +70 | 86 |
| 2026-11-06 | D | 13:47 | UP_SQUEEZE | 16 | 24813 | +1.7 | calls: W 11 L 13 S 50 Q 37; puts net +64 | +31 / +7 / +64 | 58 |
| 2026-11-06 | D | 15:09 | UP_SQUEEZE | 16 | 24999 | +2.1 | calls: W 17 L 15 S 44 Q 29; puts net +34 | +25 / n/a / n/a | n/a |
| 2026-11-09 (exp) | D | 11:37 | UP_SQUEEZE | 14 | 25047 | +2.7 | calls: W 23 L 28 S 66 Q 56; puts net +61 | -68 / -103 / -152 | 164 |
| 2026-11-09 (exp) | D | 13:19 | DN_SQUEEZE | 10 | 24867 | -1.4 | puts: W 15 L 16 S 45 Q 36; calls net +5 | +33 / +74 / +182 | 74 |
| 2026-11-09 (exp) | D | 14:18 | UP_SQUEEZE | 12 | 25075 | +2.8 | calls: W 18 L 15 S 76 Q 57; puts net +79 | -47 / -21 / -44 | 77 |
| 2026-11-11 | D | 15:05 | DN_SQUEEZE | 11 | 25168 | -1.5 | puts: W 11 L 11 S 19 Q 16; calls net +17 | +16 / n/a / n/a | n/a |
| 2026-11-13 | D | 15:08 | LIQUIDATION | 23 | 25131 | +0.0 | calls net -52, puts net -13 | +27 / n/a / n/a | n/a |
| 2026-11-16 | D | 14:53 | LIQUIDATION | 34 | 25229 | -0.3 | calls net -37, puts net -8 | +17 / +24 / n/a | 33 |
| 2026-11-17 (exp) | D | 09:51 | UP_SQUEEZE | 10 | 25373 | +1.5 | calls: W 19 L 22 S 35 Q 29; puts net +100 | +8 / +37 / +29 | 55 |
| 2026-11-17 (exp) | D | 11:59 | UP_SQUEEZE | 14 | 25496 | +1.6 | calls: W 10 L 11 S 61 Q 34; puts net +38 | +10 / +1 / -37 | 26 |
| 2026-11-17 (exp) | D | 13:07 | DN_SQUEEZE | 18 | 25419 | -1.9 | puts: W 10 L 10 S 49 Q 38; calls net +49 | -43 / -29 / +55 | 66 |
| 2026-11-17 (exp) | D | 13:50 | UP_SQUEEZE | 19 | 25423 | +1.3 | calls: W 14 L 12 S 33 Q 32; puts net +32 | +34 / +32 / +9 | 62 |
| 2026-11-18 | D | 13:59 | UP_SQUEEZE | 10 | 25251 | +1.8 | calls: W 7 L 10 S 37 Q 30; puts net -4 | +10 / +20 / -9 | 63 |
| 2026-11-18 | D | 14:44 | LIQUIDATION | 11 | 25247 | -0.5 | calls net -11, puts net -0 | -5 / +2 / n/a | 38 |
| 2026-11-18 | D | 15:08 | LIQUIDATION | 15 | 25236 | -0.4 | calls net -18, puts net -9 | +10 / n/a / n/a | n/a |
| 2026-11-19 | D | 09:45 | UP_SQUEEZE | 13 | 25215 | +1.9 | calls: W 28 L 25 S 41 Q 29; puts net +92 | +57 / +63 / +72 | 76 |
| 2026-11-19 | D | 14:08 | UP_SQUEEZE | 10 | 25454 | +1.1 | calls: W 7 L 7 S 15 Q 12; puts net +11 | +36 / +68 / +47 | 70 |
| 2026-11-19 | D | 15:13 | UP_SQUEEZE | 10 | 25523 | +1.4 | calls: W 3 L 5 S 23 Q 14; puts net -11 | +2 / n/a / n/a | n/a |
| 2026-11-20 | D | 11:59 | UP_SQUEEZE | 14 | 25611 | +1.1 | calls: W 10 L 11 S 66 Q 63; puts net +61 | +20 / +80 / +87 | 87 |
| 2026-11-20 | D | 14:46 | LIQUIDATION | 18 | 25750 | -0.2 | calls net -20, puts net -47 | +21 / +33 / n/a | 66 |
| 2026-11-25 | H | 11:03 | UP_SQUEEZE | 10 | 25957 | +1.6 | calls: W 10 L 12 S 26 Q 14; puts net +48 | +49 / +13 / +13 | 55 |
| 2026-11-25 | H | 12:34 | DN_SQUEEZE | 17 | 25853 | -2.2 | puts: W 7 L 9 S 41 Q 22; calls net -21 | -63 / -147 / -61 | 169 |
| 2026-11-25 | H | 12:59 | DN_SQUEEZE | 16 | 25734 | -1.4 | puts: W 10 L 11 S 38 Q 23; calls net +34 | -54 / +5 / +15 | 89 |
| 2026-11-25 | H | 15:02 | LIQUIDATION | 20 | 25833 | +0.8 | calls net -11, puts net -13 | -8 / n/a / n/a | n/a |
| 2026-11-26 | H | 14:45 | UP_SQUEEZE | 10 | 25933 | +1.6 | calls: W 9 L 9 S 16 Q 13; puts net +16 | +5 / -1 / n/a | 44 |
| 2026-11-27 | H | 11:25 | DN_SQUEEZE | 10 | 25666 | -1.6 | puts: W 24 L 36 S 38 Q 29; calls net +35 | +38 / +18 / +2 | 52 |
| 2026-11-27 | H | 15:20 | LIQUIDATION | 11 | 25601 | +0.2 | calls net -5, puts net -92 | n/a / n/a / n/a | n/a |
| 2026-11-30 | H | 10:23 | UP_CHASE | 11 | 25816 | +1.6 | calls: W 48 L 57 S 7 Q 6; puts net +11 | +19 / +19 / +48 | 39 |
| 2026-11-30 | H | 15:07 | LIQUIDATION | 11 | 25986 | +0.4 | calls net -21, puts net -2 | +28 / n/a / n/a | n/a |
| 2026-12-01 (exp) | H | 12:19 | UP_SQUEEZE | 14 | 26008 | +2.5 | calls: W 27 L 23 S 106 Q 81; puts net +50 | -18 / -81 / -89 | 108 |
| 2026-12-01 (exp) | H | 12:43 | DN_SQUEEZE | 19 | 25952 | -1.5 | puts: W 14 L 15 S 35 Q 33; calls net +17 | -56 / -20 / -33 | 74 |
| 2026-12-02 | H | 12:41 | UP_SQUEEZE | 11 | 25649 | +1.4 | calls: W 7 L 8 S 16 Q 13; puts net -3 | +2 / +31 / -7 | 35 |
| 2026-12-02 | H | 14:35 | UP_SQUEEZE | 14 | 25692 | +1.3 | calls: W 4 L 3 S 15 Q 8; puts net -21 | -16 / -46 / n/a | 66 |
| 2026-12-02 | H | 15:12 | LIQUIDATION | 21 | 25651 | +0.2 | calls net -7, puts net -39 | -2 / n/a / n/a | n/a |
| 2026-12-03 | H | 11:05 | UP_SQUEEZE | 10 | 25684 | +1.3 | calls: W 8 L 8 S 15 Q 8; puts net -3 | +27 / +3 / -86 | 30 |
| 2026-12-03 | H | 11:57 | DN_SQUEEZE | 10 | 25602 | -1.5 | puts: W 6 L 10 S 20 Q 15; calls net +52 | -18 / +0 / -37 | 28 |
| 2026-12-03 | H | 13:11 | UP_SQUEEZE | 10 | 25652 | +2.5 | calls: W 5 L 8 S 24 Q 16; puts net -1 | +1 / +40 / +34 | 85 |
| 2026-12-03 | H | 13:36 | UP_SQUEEZE | 14 | 25702 | +1.9 | calls: W 6 L 6 S 14 Q 8; puts net -4 | -10 / -0 / -12 | 59 |
| 2026-12-03 | H | 15:10 | UP_SQUEEZE | 12 | 25695 | +1.4 | calls: W 5 L 4 S 8 Q 5; puts net -23 | +15 / n/a / n/a | n/a |
| 2026-12-04 | H | 15:09 | LIQUIDATION | 10 | 25803 | +0.4 | calls net -42, puts net -13 | -43 / n/a / n/a | n/a |
| 2026-12-07 | H | 14:51 | UP_SQUEEZE | 24 | 25824 | +2.3 | calls: W 3 L 3 S 74 Q 51; puts net -3 | +42 / +55 / n/a | 82 |
| 2026-12-08 (exp) | H | 10:18 | UP_SQUEEZE | 16 | 26065 | +2.1 | calls: W 23 L 21 S 90 Q 62; puts net +95 | +56 / +20 / +54 | 78 |
| 2026-12-08 (exp) | H | 11:58 | DN_SQUEEZE | 17 | 26073 | -1.5 | puts: W 10 L 12 S 41 Q 38; calls net +55 | -34 / -5 / -32 | 70 |
| 2026-12-09 | H | 14:33 | UP_SQUEEZE | 15 | 25997 | +1.7 | calls: W 8 L 6 S 24 Q 17; puts net -19 | +16 / +9 / n/a | 52 |
| 2026-12-10 | H | 09:50 | DN_SQUEEZE | 13 | 25928 | -1.8 | puts: W 16 L 20 S 29 Q 27; calls net +80 | +5 / -29 / -29 | 60 |
| 2026-12-10 | H | 13:56 | DN_SQUEEZE | 16 | 25802 | -1.1 | puts: W 6 L 6 S 13 Q 9; calls net +21 | -30 / -24 / -20 | 41 |
| 2026-12-11 | H | 12:21 | UP_SQUEEZE | 16 | 25794 | +2.1 | calls: W 10 L 8 S 43 Q 26; puts net -12 | +16 / +92 / +122 | 116 |
| 2026-12-11 | H | 14:07 | UP_SQUEEZE | 13 | 25982 | +2.2 | calls: W 14 L 16 S 26 Q 18; puts net -6 | -17 / -56 / -43 | 76 |
| 2026-12-11 | H | 15:08 | LIQUIDATION | 16 | 25940 | -0.8 | calls net -11, puts net -22 | +23 / n/a / n/a | n/a |