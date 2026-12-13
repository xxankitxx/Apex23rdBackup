# What the data itself says a regime is, and whether open-interest money adds anything to price (statistician, 13 Dec 2026)

37 taped NIFTY sessions, 19 Oct to 11 Dec 2026. Discovery = 23 sessions to 20 Nov (18 normal, 5 expiry).
Held-back = 14 sessions from 23 Nov (11 normal, 3 expiry). The unit of evidence everywhere is the day.
Trades were never opened. Everything below is rerunnable, in this order: `s1_price.py`, `s2_oistate.py`,
`s3a_predict.py --held`, `s3b_events.py --held`, `s3c_joint.py --held`, `s4_ledger.py`, `s5_labels.py`,
`s6_figs.py`, `s7_bigtrends.py`, `s8_findings.py`.

## The answer in six lines

1. **From price alone, the index has volatility regimes but no detectable direction regimes.** One-minute changes of F
   are uncorrelated (lag-1 autocorrelation -0.009 +- 0.013, 37 days). A hindsight segmentation finds 3.81 "trends" a day;
   the same days with their minutes shuffled give 3.94 (95 % range 3.57-4.38). A hidden Markov model on one-minute
   changes wants exactly two states, quiet and active, both with zero drift.
2. **The 30 open-interest-money variables are about 9 independent dimensions, and the large ones are the index's own
   path restated.** Writers' P&L imbalance, premium put/call ratio, call and put premium worth: 80-90 % of their
   one-minute change is explained by the index's last 11 one-minute changes. OI counts, max-pain level, walls, futures
   OI and basis are the parts that are not price (0-12 %).
3. **The OI-money state does not predict the next 15, 30 or 60 minutes beyond what price already predicts.** 0 of 300
   partial effects survive false-discovery control (11 had p < 0.05, 15 expected by chance); the discovery effects
   have correlation -0.19 with their held-back values. The nested-model gain for the 15-minute move is +0.5 % of
   variance on held-back normal days (95 % interval -0.6 to +1.7 %), no better than the same model fed another day's
   open interest.
4. **The money follows the index; it does not lead it.** After the index moves, put OI rises relative to call OI in
   the direction of the move for the next 5 to 30 minutes (strongest at 5 minutes). 18 "price leads OI" rows pass
   false-discovery control and 14 repeat on held-back days (discovery and held-back values correlate 0.94).
   Of 72 "OI leads price" rows, 0 pass, and their held-back values correlate -0.13 with discovery.
5. **Nothing in the open interest tells a pivot that starts a trend from a pivot that does not** (72 tests, 3 with
   p < 0.05 in discovery, 2 on held-back days, none the same row).
6. **Power:** on 18 + 11 normal days an OI effect with a partial correlation of about 0.13 (roughly 2-3 % of the
   variance of a 30-minute move, or 4-6 points of hit rate) would have been seen. Smaller effects cannot be ruled out.
   On expiry days (5 + 3) nothing below a partial correlation of about 0.3 could have been seen: expiry days are
   effectively untested.

## 1. The index from F alone (`s1_price.py`, `price_segments.csv`, `price_causal.parquet`)

### 1a. Retrospective segmentation (NOT causal; it is the "truth" to explain)

`s_d` = 1.4826 x median |one-minute change of F| of the day (a robust one-minute sigma, 5.9 to 12.5 points).
Zig-zag pivots of F with reversal size `theta_d = 6 s_d` (35 to 75 points, median 51). A leg of at least `2 theta_d`
(70 to 150 points) is a TREND (up or down); runs of shorter legs are merged into one RANGE segment.
efficiency = |points| / sum of |one-minute changes| inside the segment.
Nine variants were looked at on discovery days (reversal {4, 6, 8} s_d, trend leg {1.5, 2, 3} theta); the middle
one was frozen before any open-interest work.

| sample | kind | segments | median minutes | median points | median efficiency |
|---|---|---|---|---|---|
| discovery (23 days) | up | 44 | 62 | 159 | 0.37 |
| discovery | down | 37 | 51 | 140 | 0.40 |
| discovery | range | 57 | 47 | 50 | 0.16 |
| held-back (14 days) | up | 33 | 43 | 135 | 0.41 |
| held-back | down | 27 | 62 | 157 | 0.35 |
| held-back | range | 33 | 35 | 33 | 0.11 |

Every day's segments (231 rows: start, end, points, efficiency) are in Appendix A.

**The benchmark that matters:** the same procedure on the same days with the one-minute changes shuffled inside the
day (a random walk with that day's own changes) gives 3.94 trends a day against 3.81 real, and 64.8 % of minutes
inside a trend against 65.0 % real. By count, length and share, the index's intraday "trends" in these 37 days are
what a driftless random walk produces. This does not say a trend is worthless to a buyer who is in one; it says
their number and length carry no evidence of persistence, so a method that claims to call them in advance starts
from a base rate of no edge.

### 1b. Causal description

- Volatility scale: `sigma_t = shape(minute) x sqrt(v_{t-1})`; `shape` = clock profile of |change| from discovery
  days (opening minutes about 1.8x); `v` = exponentially weighted mean of (change/shape)^2, half-life 120 minutes,
  carried across days, seeded with the VIX-implied value. `z_t = (F_t - F_{t-1}) / sigma_t` (sd 1.02 discovery,
  1.03 held-back).
- **Direction label (two-sided Page CUSUM):** `g+ = max(0, g+ + z - k)`, `g- = max(0, g- - z - k)`, z clipped at +-4,
  reset each morning. Up when `g+ >= h`, down when `g- >= h`; a state ends when the opposite statistic reaches
  `h_exit`. 24 variants tried on discovery days; chosen by agreement (kappa) with 1a: **k = 0.15, h = 4, h_exit = 4**.
- **Volatility label:** two-state Gaussian hidden Markov model on z, fitted on discovery days, forward-filtered
  (causal). Quiet: sd 0.82, expected stay 14.5 minutes. Active: sd 1.39, expected stay 5.3 minutes. Held-out
  likelihood (5 folds of discovery days): 2 states beat 1 (t = 4.4 over 23 days); a third state adds nothing
  (t = -0.6) and when forced is two one-minute "jump" states, not drift. On 5-minute bars more states keep helping,
  but they differ only in volatility; every state mean is within 0.16 sd of zero.

| the direction label against 1a | discovery (23 days) | held-back (14 days) |
|---|---|---|
| agreement kappa, minute by minute | 0.26 | 0.25 |
| retrospective trends caught (same-way entry inside) | 69 of 81 (85 %) | 56 of 60 (93 %) |
| median delay from the pivot | 11 min | 10 min |
| median points already gone at the alarm / median trend size | 67 / 155 | 70 / 147 |
| median points left after the alarm, in the caught trends | 88 | 81 |
| entries NOT inside a same-way retrospective trend | 90 (3.9 a day) | 50 (3.6 a day) |
| all entries: signed points over the next 30 minutes, per-day mean | +0.5 +- 3.5 | +6.9 +- 6.2 |
| all entries: share with the next 30 minutes in the label's direction | 43 % | 46 % |
| holding the label one minute ahead, points a day | +36 +- 32 (p = 0.27) | +11 +- 57 (p = 0.85) |

Read this table plainly: the label finds most hindsight trends about ten minutes and about 70 points late, and
there are 1.3 false alarms for each true one in discovery (0.9 on held-back days). Averaged over all alarms the
next 30 minutes are a coin. The label is a causal *description* of which side the last stretch belonged to. It is
not a forecast. Entries a day: 7.16 real against 7.92 on shuffled minutes (discovery p = 0.02, held-back p = 0.61;
not carried).

Volatility label: active minutes are 14 % (discovery) and 16 % (held-back) of the day. The next-30-minute range is
4.6 +- 3.3 points wider after an active minute than after a quiet one in discovery and 1.7 +- 3.4 on held-back days:
once the slow level `v` is known, the fast state adds little.

## 2. The OI-money state vector (`s2_oistate.py`, `oi_state.parquet`)

`rem = F x atm_iv x sqrt(T)` = remaining expected move to expiry in index points (T = calendar years to expiry,
floored at 30 minutes; atm_iv = Black-76 volatility at the strike nearest F, MODELLED). All inputs are as of minute m.
A value is blank in the first 5 minutes, when the chain snapshot is older than 200 s, and (changes only) when the
window touches a feed gap. 84 % of minutes have all 30.

| name | formula | unit |
|---|---|---|
| mp_gap | (F - maxpain) / rem | remaining expected moves |
| pain_tilt | pain_slope / (oi_call + oi_put) | share of OI in the money, calls minus puts |
| wpnl_imb | (wpnl_call - wpnl_put) / (worth_call + worth_put) | writers' gain per rupee of premium, calls minus puts (MODELLED cost book) |
| cwall_d, pwall_d | cwall_dist / rem, pwall_dist / rem | remaining expected moves |
| gam | (gamma_call + gamma_put) x rem / (oi_call + oi_put) | delta turned over per remaining expected move per unit OI (MODELLED) |
| pcr_oi, pcr_worth | ln(oi_put / oi_call), ln(worth_put / worth_call) | log ratio |
| basis_dev, fwd_dev | basis (and F - spot) minus its own median so far today | index points |
| d_worth_c, d_worth_p (15, 30) | change of ln worth over w minutes | log change |
| d_oi_c, d_oi_p (15, 30) | change of ln OI over w minutes | log change |
| d_cc, d_pc (15, 30) | change of the OI-weighted mean strike / rem | remaining expected moves |
| d_mi (15, 30) | change of (money_in_call - money_in_put) / (worth_call + worth_put) | share of standing premium |
| d_mp (15, 30) | change of maxpain / rem | remaining expected moves |
| foi, foi_signed (15, 30) | change of ln fut_oi; the same x sign of the futures' move | log change |

Standardised copies `z_<name>` in `labels.parquet` use the median and 1.4826 x MAD of EARLIER days only (blank on the
first three days). Models in section 3 use discovery-day mean and sd, frozen for held-back days.

**Distributions** (discovery, normal days; 5 % / median / 95 %): mp_gap -0.37 / +0.11 / +0.49; pain_tilt
-0.09 / +0.03 / +0.15; wpnl_imb -0.75 / -0.18 / +0.55; cwall_d 0.16 / 1.07 / 2.18; pwall_d 0.09 / 0.65 / 3.35;
gam 0.17 / 0.20 / 0.24; pcr_oi -0.34 / -0.14 / +0.30; d_oi_c_30 -8 % / +0.7 % / +8 %; d_oi_p_30 -8 % / +0.8 % / +12 %;
foi_30 -1.0 % / 0 / +1.0 %. Expiry days are wider on every change (for example d_worth_p_30 -58 % to +29 %).
Full table in `s2_out.txt`.

**Between days or within the day?** Share of variance that is between days (normal discovery days): pcr_worth 98 %,
wpnl_imb 93 %, gam 91 %, pcr_oi 84 %, mp_gap 79 %, pain_tilt 78 %, walls 35-38 %, basis 7 %, all changes 1-23 %.
The level variables mostly say what kind of day and how far from expiry it is. With 23 days that is very little
independent evidence.

**Persistence within the day** (minutes until the autocorrelation falls below 0.5; normal / expiry):
gam 56 / 41, pcr_oi 48 / 45, wpnl_imb 38 / 30, pcr_worth 24 / 21, mp_gap 23 / 8, walls 17-18 / 4-11, pain_tilt 17 / 7;
30-minute changes 10-19 (overlap alone gives 15); 15-minute changes 6-12; basis 4; signed futures OI 3-5.
An OI-money *level* state lasts roughly 20-55 minutes on a normal day and mostly under 10 minutes on an expiry day,
except the put/call OI ratio, gamma and the writers' P&L imbalance.

**Collinearity** (principal components, discovery): 30 variables, effective dimensions 9.0 (8.7 within the day);
10 components for 80 % of the variance, 14 for 90 %. The 10 levels are 4.7 dimensions; the ten 30-minute changes 4.7.
PC1 (26 %) is "the index went up": money_in to puts, centroids and max pain up, index above max pain.
PC2 (12-13 %) is put-side OI and premium growth. PC3 is call-side premium and OI. Futures OI is its own component.

**How much is the index's own history restated?**

| series | R2 of its ONE-MINUTE change on the index's last 11 one-minute changes (normal / expiry) |
|---|---|
| wpnl_imb | 0.90 / 0.88 |
| pcr_worth | 0.88 / 0.90 |
| ln worth_put, ln worth_call | 0.84, 0.80 / 0.84, 0.81 |
| mp_gap | 0.61 / 0.54 |
| net money_in (call - put) | 0.31 / 0.54 |
| pain_tilt | 0.21 / 0.21 |
| pcr_oi | 0.12 / 0.14 |
| ln oi_put, ln oi_call | 0.11, 0.06 / 0.06, 0.06 |
| centroids | 0.07-0.08 / 0.16-0.17 |
| maxpain, walls, gam, basis, futures OI | 0.00-0.02 / 0.00-0.07 |

Within the day, the index's path (15- and 30-minute return, move from the open, clock) explains 60 % of mp_gap,
71 % of pcr_worth, 57 % of wpnl_imb, 56 % of gam, 55-65 % of the worth, centroid and money_in changes, 34-46 % of
the OI-count changes, and under 3 % of the call wall, basis and futures OI (`oi_price_share.csv`).

## 3. The central question

### 3a. Does the OI-money state at minute m predict what follows? (`s3a_predict.py`)

Sample: every 5th minute from 09:50, complete cases, feed-gap minutes dropped: 1,395 discovery and 891 held-back
rows for the 15-minute outcome. Outcomes as in COMMON.md, divided by the causal volatility level x sqrt(h).
BASE = 17 price-only features (returns over 5/15/30/60 minutes, realised volatility 15/30, past efficiency, place
in the day's range, range so far, move from the open, clock, distance to the round 100, the two CUSUM statistics,
the volatility state). FULL = BASE + the 30 OI variables. Ridge, penalty by leave-one-day-out (LODO) on discovery
days. "Gain" = fall in squared error from BASE to FULL as a share of the outcome's variance, one number a day.

Normal days (18 discovery, 11 held-back):

| outcome | R2 of BASE, discovery LODO / held-back | gain, discovery LODO | gain, held-back (95 % bootstrap over days) | placebo: another day's OI, held-back, range of 20 draws | detectable gain (80 % power), discovery / held-back |
|---|---|---|---|---|---|
| move_15 | +0.5 % / -0.6 % | +0.70 % +- 0.51 (p 0.19) | +0.52 % (-0.63 to +1.65) | -1.2 to +0.9 % | 1.5 % / 1.9 % |
| move_30 | +0.6 % / -0.3 % | +0.78 % +- 0.96 (p 0.43) | +0.46 % (-1.50 to +2.13) | -2.4 to +1.5 % | 2.9 % / 3.0 % |
| move_60 | +0.2 % / -0.3 % | +0.04 % +- 0.68 (p 0.95) | -0.15 % (-1.82 to +1.30) | -3.1 to +0.9 % | 2.0 % / 2.6 % |
| ln range_30 | +3.0 % / +4.5 % | +0.36 % +- 0.77 (p 0.65) | -0.44 % (-2.13 to +1.31) | -2.8 to +1.7 % | 2.3 % / 2.9 % |
| eff_30 | -0.1 % / +0.3 % | -0.39 % +- 0.22 (p 0.10) | -0.19 % (-0.60 to +0.25) | -2.2 to +0.9 % | 0.7 % / 0.7 % |

Direction (ridge-logistic; a coin has log-loss 0.6931):

| normal days | log-loss BASE / FULL, discovery LODO | log-loss BASE / FULL, held-back | hit rate BASE / FULL, held-back | hit-rate gain, held-back (95 %) | detectable hit-rate gain, discovery / held-back |
|---|---|---|---|---|---|
| up_15 | 0.6911 / 0.6879 | 0.6948 / 0.6923 | 49.9 % / 51.8 % | +1.9 pts (-0.8 to +4.7) | 3.7 / 4.6 pts |
| up_30 | 0.6933 / 0.6912 | 0.6972 / 0.6957 | 50.8 % / 51.3 % | +0.7 pts (-4.3 to +5.7) | 5.7 / 8.1 pts |
| up_60 | 0.6855 / 0.6814 | 0.7009 / 0.7021 | 53.3 % / 52.6 % | -0.7 pts (-2.6 to +1.3) | 4.5 / 3.2 pts |

Expiry days (5 discovery, 3 held-back): every gain is negative in discovery (-0.4 to -1.4 %) and on held-back days
(-0.2 to -1.6 %); FULL's held-back hit rate is 43 %, 35 %, 29 % at 15/30/60 minutes against BASE 43 %, 34 %, 27 %
(both worse than a coin: three days). All days pooled: gains -0.8 % to +0.8 % in discovery, -1.0 % to 0.0 % held-back.
Boosted trees (one setting, normal days) give negative R2 for the 30-minute move and for efficiency with or without
the OI variables, in discovery folds and on held-back days; for the range they are negative in discovery folds and
+4.1 % on held-back days with either feature set.

**Per-variable (ledger family A, 300 tests = 30 variables x 5 outcomes x normal/expiry):** partial effect of each
variable given BASE, day-clustered. p < 0.05 in discovery: 11 (15 expected by chance). After Benjamini-Hochberg:
0. Of the 11, 6 keep their sign on held-back days. Across all 300, sign agreement between discovery and held-back
is 47 % and the correlation of effect sizes is -0.19. Two rows deserve a mention because they repeated although
they were not carried: basis_dev and fwd_dev against the next 15 minutes (partial r -0.075 and -0.078 in discovery;
-0.083 and -0.120 held-back, one-sided p 0.045 and 0.007). They say the forward gives back a few points when it is
dear against the cash index. That is a price relation, not open interest, and it is about 3-4 points.
The discovery "best" row, mp_gap against move_60 (r +0.155, p 0.015), reversed on held-back days (r -0.164).

**So:** the only consistently positive entries are the 15- and 30-minute move on normal days, +0.5 % of variance on
held-back days, inside the range that another day's open interest produces. If it is real it is a correlation of
about 0.07 between the OI block and the next move, worth about 2 points of hit rate.

### 3b. Does the money lead the change-points or follow them? (`s3b_events.py`, `fig_event_study.png`, `fig_lead_lag.png`)

A retrospective trend onset is a pivot: by construction the index moved the OTHER way into it (on average 61 points
against the coming trend over the 30 minutes before, 76 with it over the 30 after; 41 discovery and 27 held-back
onsets on normal days, 15 and 9 on expiry days, after dropping the first 35 and last 30 minutes). So every series
is also used as a RESIDUAL: its one-minute change minus the part explained by the index's own last 11 one-minute
changes (coefficients from discovery days), re-summed. Units: sd of that series' 30-minute change. Sign: the
direction of the trend that follows. Permutation: the day's event times redrawn at random, 2,000 times.

**After the onset (the money follows), normal days, residual series, 15 minutes after:**

| series | discovery (17 days) | held-back (11 days) | reading |
|---|---|---|---|
| ln(put OI / call OI) | -0.51 (p < 0.001) | -0.56 (p < 0.001) | still moving the way of the PRIOR leg |
| net money_in, calls - puts | +0.56 (p < 0.001) | +0.41 (p < 0.001) | same |
| writers' P&L imbalance | -0.34 (p < 0.001) | -0.64 (p < 0.001) | option convexity that the linear residual leaves in |
| ln put OI | -0.32 (p < 0.001) | -0.19 (p 0.02) | |
| ln call OI | +0.20 (p 0.008, not carried) | +0.40 (p < 0.001) | |
| max-pain level (30 min after) | -0.42 (p 0.003) | -0.60 (p < 0.001) | max pain is still drifting the old way |

19 "follow" rows passed false-discovery control and 16 repeated. Note the sign: for the first 15-30 minutes of a
new trend the put/call OI ratio is still moving in the direction of the leg that has just ENDED. The money is
that late.

**Before the onset (would be a lead):** 72 tests, 7 with p < 0.05 in discovery, 1 carried: the writers' P&L
imbalance over the 15 minutes before (+0.24; held-back +0.40, p 0.001). It is not a lead. Its sign is that of the
leg running INTO the pivot, the series is 90 % price, and the same quantity does not separate pivots that start a
trend from pivots that do not (next paragraph: +0.36, p 0.13 in discovery; -0.04, p 0.82 held-back).
On held-back days 16 of the 72 pre-onset rows have p < 0.05 for the same reason: slow reaction to the old leg.

**The discriminating test (B2):** all zig-zag pivots (99 discovery, 64-67 held-back on normal days), those that
started a trend (37 / 26-27) against those that did not, residual series over the 15 minutes before and the 10
minutes after. 72 tests: 3 with p < 0.05 in discovery, 0 carried, 2 with p < 0.05 on held-back days, no row in both.
Discovery and held-back differences correlate -0.36. Smallest detectable difference: about 0.15-0.55 sd.

**At a causal alarm (B3):** 96 discovery and 68 held-back CUSUM entries on normal days. The signed move of the next
30 minutes averages -0.05 and +0.02 sd. The residual OI change of the last 15 minutes against that move: 36 tests,
2 with p < 0.05 in discovery, 0 carried.

**Lead-lag of 5-minute changes (B4), normal days, raw series; mean of per-day correlations:**

| series | same 5 min | with the index change 5 / 10 / 15 min EARLIER (discovery) | sum of the three, discovery / held-back | with the index change 5-15 min LATER, sum, discovery / held-back |
|---|---|---|---|---|
| ln(put OI / call OI) | -0.12 | +0.36 / +0.19 / +0.18 | +0.73 / +0.75 | +0.02 / +0.03 |
| ln put OI | -0.12 | +0.27 / +0.15 / +0.17 | +0.58 / +0.69 | +0.13 / -0.09 |
| ln call OI | +0.05 | -0.22 / -0.12 / -0.09 | -0.42 / -0.36 | +0.12 / -0.12 |
| net money_in, calls - puts | -0.24 | -0.49 / -0.33 / -0.22 | -1.03 / -1.05 | +0.03 / +0.06 |
| max-pain level | +0.14 | +0.23 / +0.14 / +0.09 | +0.45 / +0.39 | -0.03 / -0.01 |
| put centroid | +0.39 | +0.20 / +0.21 / +0.08 | +0.48 / +0.59 | +0.04 / -0.14 |
| futures OI | +0.01 | -0.02 / -0.01 / -0.04 | -0.07 / +0.13 | +0.05 / -0.02 |
| basis | +0.17 | 0.00 / +0.01 / -0.04 | -0.03 / +0.04 | -0.09 / -0.03 |

The response of the put/call OI ratio to an index move is still +0.12 at 20 minutes and +0.08 at 30. "OI leads
price": 72 tests, 8 with p < 0.05 in discovery, 0 carried, 2 with p < 0.05 on held-back days, none the same row;
the discovery call-OI and put-OI "leads" of +0.12 and +0.13 became -0.12 and -0.09. A lead one fifth the size of
the follow (a sum of about 0.11-0.19) would have been detected.

On the 33 retrospective trends of 200 points or more (Appendix C; 28 with the full window), ln(put OI / call OI)
moved with the trend in 33 % of cases over the 30 minutes before the pivot, 58 % over the first 30 minutes after,
and 76 % over minutes 30-60.

### 3c. An unsupervised regime model on the OI-money vector (`s3c_joint.py`, `joint_states.parquet`)

Observation every 5 minutes: the first 6 principal components of the 30 variables (69 % of variance), alone ("OI")
or with ret15, ret30 and realised volatility ("JOINT"). Sticky diagonal-Gaussian hidden Markov model; number of
states by held-out likelihood on 5 folds of discovery days (the largest K whose gain over K-1 has day-clustered
p < 0.05): **K = 4 for both.** (Price-only wants 7 or more: its likelihood keeps rising.)

OI model, states in order of time share (each cell: discovery / held-back):

| state | what it is (largest z-means) | share of time | days present | median run | expiry-day share | next-30 move against the rest of the same day, sd |
|---|---|---|---|---|---|---|
| 0 | far from both walls, high gamma per OI, calls in the money: early in the expiry week | 28 % / 16 % | 12 of 23 / 6 of 14 | 80 / 60 min | 0 % / 0 % | +0.06 / -0.32 |
| 1 | close to the walls, more put than call OI: late in the week and expiry days | 33 % / 33 % | 17 / 12 | 40 / 35 min | 40 % / 35 % | +0.11 / -0.17 |
| 2 | index below max pain, puts in the money, call writers in profit | 17 % / 30 % | 9 / 10 | 68 / 25 min | 2 % / 2 % | +0.44 / +0.45 (see below) |
| 3 | centroids and max pain shifting up, money flowing to puts: "the index has just risen" | 21 % / 21 % | 23 / 14 | 20 / 20 min | 38 % / 44 % | -0.27 / -0.03 |

- Three of the four OI states are day types. 46 % (discovery) and 42 % (held-back) of the state indicator's
  variance is between days; a day visits 3 states and switches 6 times (4 on held-back days).
- Stability: held-back likelihood per observation -6.73 against -6.82 in discovery (no worse). But a model refitted
  on held-back days alone matches the discovery states only loosely: correlations of matched state means
  -0.56, 0.76, 0.85, 0.39 (OI) and 0.28, 0.61, 0.94, 0.86 (JOINT). The two JOINT states that are stable are the two
  that are defined by the price columns ("index just fell", "index just rose"). The price-only model's states
  re-appear with correlations 0.95-1.00.
- What the index does inside each state (ledger family C, 32 tests, within-day difference from the rest of the
  day): 4 with p < 0.05 in discovery, 0 carried. JOINT state 3 ("just rose"): next 30 minutes -0.25 sd
  (p 0.008) in discovery, -0.05 (p 0.77) held-back. No state differs in range or efficiency in both samples.
- **One row repeated and I do not believe it as stated.** OI state 2: next-30-minute move +0.44 sd above the rest of
  the same day in discovery (9 days, p 0.020) and +0.45 held-back (8 days, p 0.016), about +25 points both times.
  A check made AFTER the held-back run (post hoc, marked as such): the minutes outside the state on those days
  average -53 to +17 points, negative on most, because the fall that puts the index below max pain happens in them.
  Inside the state the index's own mean next-30 move is +13 +- 8 points per day in discovery (9 days, p 0.12) and
  +18 +- 11 held-back (10 days, p 0.15). So "index below max pain with puts in the money: the fall pauses" is a
  lead for a pre-registered re-test, at most +13 to +18 points, not a finding.

## 4. The ledger (`ledger.csv`, `s4_out.txt`)

758 hypotheses, every one written down with its statistic, discovery p, Benjamini-Hochberg q over the whole ledger,
and the held-back value computed by the same frozen code. 97 had discovery p < 0.05 (38 expected by chance).
38 were carried (q <= 0.10). 31 were confirmed (same sign and held-back p < 0.05).

| family | tests | discovery p < 0.05 | carried | confirmed | sign agreement, held-back | correlation discovery v held-back |
|---|---|---|---|---|---|---|
| S price only (random walk, shuffles, label P&L) | 4 | 1 | 0 | 0 | | |
| A one OI variable predicts the next move / range / efficiency beyond price | 300 | 11 | 0 | 0 | 47 % | -0.19 |
| N all 30 OI variables improve the model beyond price | 24 | 0 | 0 | 0 | 75 % | 0.47 |
| B1 residual OI moves BEFORE a trend onset | 72 | 7 | 1 (prior-leg artefact) | 1 | 46 % | -0.09 |
| B1 residual OI moves AFTER a trend onset | 72 | 32 | 19 | 16 | 78 % | 0.77 |
| B2 OI separates trend pivots from other pivots | 72 | 3 | 0 | 0 | 44 % | -0.36 |
| B3 OI at a causal alarm predicts continuation | 38 | 2 | 0 | 0 | 66 % | 0.27 |
| B4 OI change leads the index by 5-15 min | 72 | 8 | 0 | 0 | 39 % | -0.13 |
| B4 the index leads the OI change by 5-15 min | 72 | 29 | 18 | 14 | 85 % | 0.94 |
| C hidden-state forward behaviour | 32 | 4 | 0 | 0 | 62 % | 0.22 |

Every confirmed row is "the money moves after the index has moved". Every family that asks whether the money moves
first, or says what comes next, has discovery results that do not reappear. (Family N's sign agreement is mostly
agreement on NEGATIVE gains.)

Variants tried before freezing: 9 segmentations, 24 CUSUM settings, 1 OI-variable set, 1 feature set (8 ridge
penalties and 5 logistic penalties by leave-one-day-out), 1 boosted-tree setting, 1 residualisation (11 lags),
K = 1-7 for each hidden Markov model with 1 choice of components and stickiness. The held-back columns of s3a, s3b
and s3c were produced by one run each after freezing (s3b had crashed once on discovery days on a read-only array
before that; no definition changed). s1 printed its held-back columns in its only full run, with the CUSUM setting
chosen by the script on discovery days. One analysis was added after seeing held-back numbers (the decomposition
of OI state 2 above) and is labelled post hoc.

## 5. Power: how large an effect could have been seen

| headline | smallest true effect detectable with 80 % power at 5 % |
|---|---|
| the OI block improves the 15 / 30-minute move model, normal days | 1.5 % / 2.9 % of variance in discovery, 1.9 % / 3.0 % held-back (a correlation of about 0.12-0.17) |
| the OI block improves the direction hit rate, normal days | 3.7-5.7 points in discovery, 3.2-8.1 held-back |
| one OI variable, partial correlation, normal days (18 days) | median 0.13 (0.08-0.36 by variable and outcome) |
| one OI variable, expiry days (5 days) | median 0.29: expiry days are nearly untested |
| residual OI change in the 15 minutes before a trend onset | 0.11-0.41 sd of a 30-minute change (median 0.25) |
| trend pivots against other pivots | 0.15-0.55 sd |
| OI change leads the index by 5-15 minutes | sum of three correlations 0.11 (discovery), 0.19 (held-back); the follow is 0.4-1.0 |
| the hidden-state forward move | 0.25-0.9 sd of a 30-minute move (13-47 points), by state |
| the direction label earns points | 93 points a day: this test can say nothing either way |
| more or fewer trends than a random walk | 0.7 trends a day |

So "nothing found" means: no OI-money effect on the next 15-60 minutes larger than about 2-3 % of variance on
normal days, and no lead larger than about a fifth of the measured follow. An effect of 1 % of variance (about 5
points of a 30-minute move per sd of signal) could be there and would need roughly 100 or more days to show.
Nothing can be said about expiry days from 8 of them.

## 6. The labels I would defend, and the verdict

`labels.parquet` (13,912 rows, all 37 days, every column causal):

- `regime_dir` (+1 / -1 / 0) and `dir_onset`: the CUSUM direction label. 265 onsets, 7.2 a day, listed for every
  day in Appendix B and with the money's state at each in `onsets.csv`. Defended as a description of which side
  holds the tape, about 10 minutes and 70 points after a hindsight pivot. Not defended as a forecast.
- `regime_vol` (0 quiet / 1 active), `p_active`, `vol_onset`: the two-state volatility label (active when the
  filtered probability passes 0.7, quiet below 0.3; thresholds fixed without tuning). This is the only regime the
  data itself asks for.
- `oi_state` (0-3), `joint_state` (0-3): filtered states of the 4-state models, carried forward between 5-minute
  points (blank before 09:50). Defended as a compact description of the positioning backdrop (stage of the expiry
  week, index against max pain, "the index has just moved"). Not stable enough between the two samples to be called
  regimes of the market, and with no forward content that repeated.
- `sigma`, `z`, `cus_up`, `cus_dn`, and `z_<the 30 OI variables>` standardised on earlier days only.

**Verdict.** On these 37 days, open-interest money does not identify when the market takes a regime.
Lead: none measurable; the measured lead is negative, the money trails the index by 5 to 30 minutes, and for the
first 15-30 minutes of a new trend the put/call OI ratio is still moving the old way. Reliability: the trailing
relation is the most repeatable thing in the whole study (correlation 0.94 between samples); every forward-looking
relation fails to repeat. The part that is the index's own history restated: 80-90 % of the minute-to-minute
movement of the premium-based quantities (worth, writers' P&L, premium put/call ratio), about 60 % of the max-pain
gap, 10-30 % of the OI counts and money_in; the remainder (OI counts, max-pain level, walls, futures OI) is real
information about positioning, but it describes what the index has already done and what kind of day and week it is.

What that does and does not license for phase two: the OI state can be used to describe the conditions a trade was
taken in; holding trades against `oi_state` or `mp_gap` is a fair question. It should not be expected to time
entries, and any trade-level pattern found against these labels starts with the prior that, in 758 tests, the
forward-looking ones were noise.

## Limits

- 37 days, 8 expiry days, one eight-week stretch with a rising index (22,900 to 25,950). The level variables have
  about 23 independent observations.
- The exchange updates OI once a minute and the wider chain is up to 90 s older; "the money trails by 5 minutes"
  includes one to two minutes of reporting delay. The 10-30-minute tail of the response does not.
- OI change is net: writing and covering inside a minute cancel. The dealer/customer split is unobserved. Signed
  volume was not used here (the flow specialist's ground).
- wpnl, cost, gamma and the far-wing premium are modelled; rem uses a modelled at-the-money volatility.
- The retrospective segmentation is one of many reasonable ones; the event study depends on it. The lead-lag
  correlations (B4) and the nested models (3a) do not.
- The residual removes only the LINEAR effect of the last 11 one-minute index changes. Option convexity and slower
  reactions remain in it, which is why "before the onset" rows are read through B2 and B4 rather than on their own.
- The within-day comparison used for the hidden states is biased for states that the index enters by moving
  (shown above for OI state 2).
- The price-only hidden Markov model's seventh state is feed-gap minutes (a flat forward), not a market state.

## Files

Scripts `lib.py hmm.py features.py s1_price.py s2_oistate.py s3a_predict.py s3b_events.py s3c_joint.py s4_ledger.py
s5_labels.py s6_figs.py s7_bigtrends.py s8_findings.py`; printed results `s1_out.txt s2_out.txt s3a_out_held.txt
s3b_out_held.txt s3c_out_held.txt s4_out.txt s5_out.txt`; tables `price_segments.csv onsets.csv ledger.csv
oi_persistence.csv oi_price_share.csv s3a_*_held.csv s3b_*_held.csv s3c_states_held.csv`; data `labels.parquet
oi_state.parquet price_causal.parquet joint_states.parquet`; figures `fig_event_study.png fig_lead_lag.png`.


## Appendix A. Every day's retrospective segments (non-causal; E = expiry day)

| day | expiry | kind | start | end | minutes | points | efficiency |
|---|---|---|---|---|---|---|---|
| 2026-10-19 | E | down | 09:15 | 09:29 | 14 | -218 | 0.58 |
| 2026-10-19 | E | up | 09:29 | 09:38 | 9 | +204 | 1.00 |
| 2026-10-19 | E | down | 09:38 | 10:00 | 22 | -133 | 0.55 |
| 2026-10-19 | E | range | 10:00 | 11:12 | 72 | +49 | 0.08 |
| 2026-10-19 | E | down | 11:12 | 14:28 | 196 | -235 | 0.20 |
| 2026-10-19 | E | range | 14:28 | 15:30 | 62 | +46 | 0.10 |
| 2026-10-21 |  | up | 09:15 | 09:36 | 21 | +120 | 0.50 |
| 2026-10-21 |  | down | 09:36 | 10:13 | 37 | -186 | 0.49 |
| 2026-10-21 |  | range | 10:13 | 11:05 | 52 | +72 | 0.17 |
| 2026-10-21 |  | down | 11:05 | 12:24 | 79 | -294 | 0.43 |
| 2026-10-21 |  | range | 12:24 | 13:00 | 36 | +70 | 0.23 |
| 2026-10-21 |  | down | 13:00 | 14:47 | 107 | -121 | 0.17 |
| 2026-10-21 |  | range | 14:47 | 15:30 | 43 | +66 | 0.27 |
| 2026-10-22 |  | range | 09:15 | 10:05 | 50 | -33 | 0.05 |
| 2026-10-22 |  | up | 10:05 | 10:36 | 31 | +187 | 0.41 |
| 2026-10-22 |  | range | 10:36 | 11:18 | 42 | +20 | 0.05 |
| 2026-10-22 |  | down | 11:18 | 12:19 | 61 | -197 | 0.35 |
| 2026-10-22 |  | up | 12:19 | 12:55 | 36 | +164 | 0.45 |
| 2026-10-22 |  | down | 12:55 | 13:27 | 32 | -133 | 0.44 |
| 2026-10-22 |  | range | 13:27 | 15:30 | 123 | +82 | 0.11 |
| 2026-10-23 |  | range | 09:15 | 09:17 | 2 | +47 | 1.00 |
| 2026-10-23 |  | down | 09:17 | 09:36 | 19 | -118 | 0.53 |
| 2026-10-23 |  | range | 09:36 | 09:43 | 7 | +46 | 0.80 |
| 2026-10-23 |  | down | 09:43 | 10:18 | 35 | -260 | 0.73 |
| 2026-10-23 |  | range | 10:18 | 10:26 | 8 | +62 | 0.72 |
| 2026-10-23 |  | down | 10:26 | 11:00 | 34 | -99 | 0.35 |
| 2026-10-23 |  | range | 11:00 | 11:20 | 20 | +82 | 0.45 |
| 2026-10-23 |  | down | 11:20 | 11:58 | 38 | -86 | 0.32 |
| 2026-10-23 |  | range | 11:58 | 13:17 | 79 | -23 | 0.04 |
| 2026-10-23 |  | up | 13:17 | 13:45 | 28 | +222 | 0.69 |
| 2026-10-23 |  | down | 13:45 | 14:54 | 69 | -140 | 0.75 |
| 2026-10-23 |  | range | 14:54 | 15:30 | 36 | +56 | 0.27 |
| 2026-10-26 |  | range | 09:15 | 09:26 | 11 | -117 | 0.55 |
| 2026-10-26 |  | up | 09:26 | 10:09 | 43 | +340 | 0.49 |
| 2026-10-26 |  | down | 10:09 | 11:35 | 86 | -199 | 0.21 |
| 2026-10-26 |  | range | 11:35 | 12:50 | 75 | +33 | 0.05 |
| 2026-10-26 |  | up | 12:50 | 15:30 | 160 | +159 | 0.15 |
| 2026-10-27 | E | range | 09:15 | 09:20 | 5 | -10 | 0.16 |
| 2026-10-27 | E | up | 09:20 | 10:04 | 44 | +154 | 0.28 |
| 2026-10-27 | E | down | 10:04 | 10:24 | 20 | -123 | 0.56 |
| 2026-10-27 | E | range | 10:24 | 11:23 | 59 | +27 | 0.08 |
| 2026-10-27 | E | up | 11:23 | 12:45 | 82 | +111 | 0.25 |
| 2026-10-27 | E | down | 12:45 | 14:17 | 92 | -200 | 0.35 |
| 2026-10-27 | E | up | 14:17 | 15:21 | 64 | +174 | 0.36 |
| 2026-10-27 | E | range | 15:21 | 15:30 | 9 | -58 | 0.64 |
| 2026-10-28 |  | down | 09:15 | 09:31 | 16 | -115 | 0.45 |
| 2026-10-28 |  | up | 09:31 | 09:51 | 20 | +111 | 0.65 |
| 2026-10-28 |  | down | 09:51 | 10:22 | 31 | -163 | 0.45 |
| 2026-10-28 |  | up | 10:22 | 13:01 | 159 | +305 | 0.28 |
| 2026-10-28 |  | down | 13:01 | 13:25 | 24 | -106 | 0.65 |
| 2026-10-28 |  | range | 13:25 | 15:30 | 125 | +18 | 0.02 |
| 2026-10-29 |  | range | 09:15 | 09:23 | 8 | +22 | 0.18 |
| 2026-10-29 |  | up | 09:23 | 10:31 | 68 | +205 | 0.39 |
| 2026-10-29 |  | range | 10:31 | 12:54 | 143 | -85 | 0.11 |
| 2026-10-29 |  | up | 12:54 | 15:30 | 156 | +161 | 0.23 |
| 2026-10-30 |  | range | 09:15 | 09:52 | 37 | +65 | 0.18 |
| 2026-10-30 |  | down | 09:52 | 10:35 | 43 | -123 | 0.34 |
| 2026-10-30 |  | up | 10:35 | 12:05 | 90 | +207 | 0.33 |
| 2026-10-30 |  | down | 12:05 | 14:00 | 115 | -111 | 0.15 |
| 2026-10-30 |  | range | 14:00 | 15:30 | 90 | +56 | 0.13 |
| 2026-11-02 |  | range | 09:15 | 12:17 | 182 | +107 | 0.11 |
| 2026-11-02 |  | down | 12:17 | 13:16 | 59 | -163 | 0.43 |
| 2026-11-02 |  | range | 13:16 | 13:40 | 24 | -2 | 0.01 |
| 2026-11-02 |  | up | 13:40 | 15:30 | 110 | +139 | 0.31 |
| 2026-11-03 | E | up | 09:15 | 10:36 | 81 | +152 | 0.33 |
| 2026-11-03 | E | range | 10:36 | 11:33 | 57 | -46 | 0.16 |
| 2026-11-03 | E | up | 11:33 | 12:01 | 28 | +78 | 0.51 |
| 2026-11-03 | E | range | 12:01 | 12:20 | 19 | -66 | 0.47 |
| 2026-11-03 | E | up | 12:20 | 13:41 | 81 | +113 | 0.31 |
| 2026-11-03 | E | range | 13:41 | 14:27 | 46 | -67 | 0.28 |
| 2026-11-03 | E | up | 14:27 | 15:30 | 63 | +137 | 0.36 |
| 2026-11-04 |  | up | 09:15 | 09:55 | 40 | +160 | 0.40 |
| 2026-11-04 |  | down | 09:55 | 10:30 | 35 | -145 | 0.40 |
| 2026-11-04 |  | range | 10:30 | 11:21 | 51 | +60 | 0.13 |
| 2026-11-04 |  | down | 11:21 | 12:16 | 55 | -144 | 0.36 |
| 2026-11-04 |  | up | 12:16 | 13:42 | 86 | +229 | 0.40 |
| 2026-11-04 |  | range | 13:42 | 15:30 | 108 | +9 | 0.02 |
| 2026-11-05 |  | range | 09:15 | 09:33 | 18 | -14 | 0.11 |
| 2026-11-05 |  | up | 09:33 | 09:55 | 22 | +129 | 0.79 |
| 2026-11-05 |  | range | 09:55 | 10:45 | 50 | -76 | 0.23 |
| 2026-11-05 |  | up | 10:45 | 13:51 | 186 | +231 | 0.26 |
| 2026-11-05 |  | range | 13:51 | 15:30 | 99 | -50 | 0.10 |
| 2026-11-06 |  | up | 09:15 | 10:30 | 75 | +319 | 0.37 |
| 2026-11-06 |  | down | 10:30 | 11:01 | 31 | -131 | 0.40 |
| 2026-11-06 |  | up | 11:01 | 15:30 | 269 | +453 | 0.22 |
| 2026-11-09 | E | range | 09:15 | 10:45 | 90 | -161 | 0.14 |
| 2026-11-09 | E | up | 10:45 | 11:38 | 53 | +237 | 0.41 |
| 2026-11-09 | E | down | 11:38 | 12:31 | 53 | -186 | 0.38 |
| 2026-11-09 | E | range | 12:31 | 13:18 | 47 | -23 | 0.06 |
| 2026-11-09 | E | up | 13:18 | 14:18 | 60 | +213 | 0.41 |
| 2026-11-09 | E | range | 14:18 | 15:30 | 72 | -30 | 0.04 |
| 2026-11-11 |  | range | 09:15 | 11:50 | 155 | +63 | 0.06 |
| 2026-11-11 |  | down | 11:50 | 12:40 | 50 | -132 | 0.41 |
| 2026-11-11 |  | range | 12:40 | 12:52 | 12 | +58 | 0.48 |
| 2026-11-11 |  | down | 12:52 | 13:54 | 62 | -171 | 0.34 |
| 2026-11-11 |  | up | 13:54 | 14:08 | 14 | +130 | 1.00 |
| 2026-11-11 |  | range | 14:08 | 15:30 | 82 | -117 | 0.17 |
| 2026-11-12 |  | up | 09:15 | 10:01 | 46 | +267 | 0.56 |
| 2026-11-12 |  | down | 10:01 | 12:36 | 155 | -196 | 0.16 |
| 2026-11-12 |  | range | 12:36 | 15:30 | 174 | +82 | 0.07 |
| 2026-11-13 |  | range | 09:15 | 09:23 | 8 | -55 | 0.74 |
| 2026-11-13 |  | up | 09:23 | 09:57 | 34 | +158 | 0.36 |
| 2026-11-13 |  | range | 09:57 | 10:47 | 50 | +29 | 0.06 |
| 2026-11-13 |  | down | 10:47 | 12:25 | 98 | -164 | 0.50 |
| 2026-11-13 |  | range | 12:25 | 13:20 | 55 | +59 | 0.19 |
| 2026-11-13 |  | down | 13:20 | 14:21 | 61 | -90 | 0.24 |
| 2026-11-13 |  | up | 14:21 | 15:30 | 69 | +88 | 0.29 |
| 2026-11-16 |  | range | 09:15 | 09:29 | 14 | -80 | 0.36 |
| 2026-11-16 |  | up | 09:29 | 09:56 | 27 | +123 | 0.57 |
| 2026-11-16 |  | down | 09:56 | 10:47 | 51 | -140 | 0.36 |
| 2026-11-16 |  | up | 10:47 | 12:12 | 85 | +104 | 0.23 |
| 2026-11-16 |  | down | 12:12 | 14:08 | 116 | -133 | 0.21 |
| 2026-11-16 |  | up | 14:08 | 15:30 | 82 | +95 | 0.26 |
| 2026-11-17 | E | range | 09:15 | 09:37 | 22 | -33 | 0.20 |
| 2026-11-17 | E | up | 09:37 | 10:23 | 46 | +128 | 0.43 |
| 2026-11-17 | E | range | 10:23 | 10:41 | 18 | -38 | 0.40 |
| 2026-11-17 | E | up | 10:41 | 12:16 | 95 | +125 | 0.32 |
| 2026-11-17 | E | down | 12:16 | 13:12 | 56 | -155 | 0.52 |
| 2026-11-17 | E | up | 13:12 | 14:09 | 57 | +131 | 0.43 |
| 2026-11-17 | E | down | 14:09 | 15:08 | 59 | -86 | 0.32 |
| 2026-11-17 | E | range | 15:08 | 15:30 | 22 | -11 | 0.06 |
| 2026-11-18 |  | range | 09:15 | 09:25 | 10 | +59 | 0.30 |
| 2026-11-18 |  | down | 09:25 | 09:46 | 21 | -151 | 0.50 |
| 2026-11-18 |  | range | 09:46 | 15:30 | 344 | +20 | 0.01 |
| 2026-11-19 |  | range | 09:15 | 09:19 | 4 | +45 | 1.00 |
| 2026-11-19 |  | down | 09:19 | 09:30 | 11 | -114 | 0.76 |
| 2026-11-19 |  | up | 09:30 | 10:19 | 49 | +211 | 0.43 |
| 2026-11-19 |  | range | 10:19 | 10:30 | 11 | -54 | 0.44 |
| 2026-11-19 |  | up | 10:30 | 12:37 | 127 | +160 | 0.23 |
| 2026-11-19 |  | range | 12:37 | 13:13 | 36 | -45 | 0.24 |
| 2026-11-19 |  | up | 13:13 | 14:38 | 85 | +155 | 0.33 |
| 2026-11-19 |  | range | 14:38 | 15:30 | 52 | -3 | 0.01 |
| 2026-11-20 |  | up | 09:15 | 09:19 | 4 | +112 | 1.00 |
| 2026-11-20 |  | range | 09:19 | 09:28 | 9 | -56 | 0.44 |
| 2026-11-20 |  | up | 09:28 | 09:57 | 29 | +110 | 0.32 |
| 2026-11-20 |  | range | 09:57 | 11:08 | 71 | -25 | 0.04 |
| 2026-11-20 |  | up | 11:08 | 14:25 | 197 | +310 | 0.24 |
| 2026-11-20 |  | range | 14:25 | 15:30 | 65 | -23 | 0.06 |
| 2026-11-23 | E | down | 09:15 | 09:35 | 20 | -412 | 0.74 |
| 2026-11-23 | E | up | 09:35 | 09:39 | 4 | +155 | 1.00 |
| 2026-11-23 | E | down | 09:39 | 11:05 | 86 | -204 | 0.20 |
| 2026-11-23 | E | up | 11:05 | 11:18 | 13 | +137 | 0.73 |
| 2026-11-23 | E | down | 11:18 | 15:30 | 252 | -300 | 0.15 |
| 2026-11-25 |  | range | 09:15 | 09:17 | 2 | -20 | 1.00 |
| 2026-11-25 |  | up | 09:17 | 11:45 | 148 | +298 | 0.24 |
| 2026-11-25 |  | down | 11:45 | 13:17 | 92 | -356 | 0.36 |
| 2026-11-25 |  | up | 13:17 | 13:32 | 15 | +153 | 0.71 |
| 2026-11-25 |  | range | 13:32 | 15:30 | 118 | +31 | 0.03 |
| 2026-11-26 |  | range | 09:15 | 09:33 | 18 | +52 | 0.17 |
| 2026-11-26 |  | down | 09:33 | 09:46 | 13 | -121 | 0.58 |
| 2026-11-26 |  | up | 09:46 | 10:56 | 70 | +269 | 0.38 |
| 2026-11-26 |  | range | 10:56 | 12:13 | 77 | -19 | 0.03 |
| 2026-11-26 |  | down | 12:13 | 13:59 | 106 | -189 | 0.22 |
| 2026-11-26 |  | up | 13:59 | 15:30 | 91 | +147 | 0.23 |
| 2026-11-27 |  | range | 09:15 | 10:10 | 55 | +57 | 0.08 |
| 2026-11-27 |  | down | 10:10 | 11:31 | 81 | -227 | 0.35 |
| 2026-11-27 |  | range | 11:31 | 15:30 | 239 | -67 | 0.04 |
| 2026-11-30 |  | up | 09:15 | 09:42 | 27 | +175 | 0.61 |
| 2026-11-30 |  | down | 09:42 | 10:07 | 25 | -122 | 0.64 |
| 2026-11-30 |  | up | 10:07 | 13:21 | 194 | +236 | 0.23 |
| 2026-11-30 |  | range | 13:21 | 14:37 | 76 | -48 | 0.13 |
| 2026-11-30 |  | up | 14:37 | 15:30 | 53 | +94 | 0.41 |
| 2026-12-01 | E | range | 09:15 | 09:18 | 3 | -33 | 0.93 |
| 2026-12-01 | E | up | 09:18 | 09:31 | 13 | +135 | 0.50 |
| 2026-12-01 | E | down | 09:31 | 11:29 | 118 | -220 | 0.24 |
| 2026-12-01 | E | up | 11:29 | 12:26 | 57 | +169 | 0.40 |
| 2026-12-01 | E | down | 12:26 | 13:52 | 86 | -159 | 0.24 |
| 2026-12-01 | E | up | 13:52 | 15:15 | 83 | +140 | 0.23 |
| 2026-12-01 | E | down | 15:15 | 15:30 | 15 | -121 | 0.75 |
| 2026-12-02 |  | down | 09:15 | 10:51 | 96 | -166 | 0.26 |
| 2026-12-02 |  | up | 10:51 | 11:42 | 51 | +92 | 0.32 |
| 2026-12-02 |  | range | 11:42 | 12:08 | 26 | -89 | 0.70 |
| 2026-12-02 |  | up | 12:08 | 13:33 | 85 | +126 | 0.21 |
| 2026-12-02 |  | range | 13:33 | 15:30 | 117 | -48 | 0.07 |
| 2026-12-03 |  | range | 09:15 | 09:33 | 18 | +32 | 0.14 |
| 2026-12-03 |  | down | 09:33 | 10:09 | 36 | -202 | 0.56 |
| 2026-12-03 |  | range | 10:09 | 10:48 | 39 | -16 | 0.06 |
| 2026-12-03 |  | up | 10:48 | 11:15 | 27 | +97 | 0.43 |
| 2026-12-03 |  | down | 11:15 | 12:51 | 96 | -176 | 0.38 |
| 2026-12-03 |  | up | 12:51 | 14:03 | 72 | +195 | 0.38 |
| 2026-12-03 |  | down | 14:03 | 14:54 | 51 | -98 | 0.29 |
| 2026-12-03 |  | range | 14:54 | 15:30 | 36 | +57 | 0.35 |
| 2026-12-04 |  | range | 09:15 | 09:22 | 7 | -30 | 0.26 |
| 2026-12-04 |  | up | 09:22 | 09:28 | 6 | +105 | 1.00 |
| 2026-12-04 |  | range | 09:28 | 10:03 | 35 | -7 | 0.02 |
| 2026-12-04 |  | down | 10:03 | 10:06 | 3 | -200 | 1.00 |
| 2026-12-04 |  | up | 10:06 | 10:23 | 17 | +251 | 0.56 |
| 2026-12-04 |  | range | 10:23 | 10:27 | 4 | -60 | 0.94 |
| 2026-12-04 |  | up | 10:27 | 10:48 | 21 | +124 | 0.66 |
| 2026-12-04 |  | range | 10:48 | 11:14 | 26 | +2 | 0.01 |
| 2026-12-04 |  | down | 11:14 | 13:04 | 110 | -118 | 0.14 |
| 2026-12-04 |  | range | 13:04 | 15:30 | 146 | +33 | 0.04 |
| 2026-12-07 |  | range | 09:15 | 09:30 | 15 | +3 | 0.02 |
| 2026-12-07 |  | up | 09:30 | 09:47 | 17 | +75 | 0.56 |
| 2026-12-07 |  | down | 09:47 | 10:17 | 30 | -109 | 0.48 |
| 2026-12-07 |  | up | 10:17 | 11:19 | 62 | +108 | 0.23 |
| 2026-12-07 |  | down | 11:19 | 12:21 | 62 | -119 | 0.46 |
| 2026-12-07 |  | up | 12:21 | 15:30 | 189 | +174 | 0.20 |
| 2026-12-08 | E | range | 09:15 | 09:17 | 2 | -48 | 1.00 |
| 2026-12-08 | E | up | 09:17 | 10:29 | 72 | +259 | 0.52 |
| 2026-12-08 | E | range | 10:29 | 10:42 | 13 | -75 | 0.72 |
| 2026-12-08 | E | up | 10:42 | 11:32 | 50 | +94 | 0.33 |
| 2026-12-08 | E | down | 11:32 | 12:22 | 50 | -146 | 0.43 |
| 2026-12-08 | E | range | 12:22 | 13:02 | 40 | -23 | 0.07 |
| 2026-12-08 | E | up | 13:02 | 13:14 | 12 | +88 | 0.66 |
| 2026-12-08 | E | down | 13:14 | 14:21 | 67 | -115 | 0.23 |
| 2026-12-08 | E | range | 14:21 | 15:30 | 69 | -32 | 0.10 |
| 2026-12-09 |  | up | 09:15 | 09:17 | 2 | +77 | 1.00 |
| 2026-12-09 |  | range | 09:17 | 09:20 | 3 | -38 | 0.56 |
| 2026-12-09 |  | up | 09:20 | 09:48 | 28 | +94 | 0.38 |
| 2026-12-09 |  | down | 09:48 | 10:47 | 59 | -157 | 0.42 |
| 2026-12-09 |  | up | 10:47 | 11:40 | 53 | +82 | 0.29 |
| 2026-12-09 |  | range | 11:40 | 12:43 | 63 | +16 | 0.05 |
| 2026-12-09 |  | down | 12:43 | 13:57 | 74 | -126 | 0.32 |
| 2026-12-09 |  | up | 13:57 | 14:40 | 43 | +128 | 0.57 |
| 2026-12-09 |  | range | 14:40 | 15:30 | 50 | -47 | 0.24 |
| 2026-12-10 |  | up | 09:15 | 09:17 | 2 | +111 | 1.00 |
| 2026-12-10 |  | range | 09:17 | 09:21 | 4 | -43 | 0.71 |
| 2026-12-10 |  | up | 09:21 | 09:31 | 10 | +79 | 0.75 |
| 2026-12-10 |  | down | 09:31 | 09:55 | 24 | -144 | 0.74 |
| 2026-12-10 |  | range | 09:55 | 10:09 | 14 | +60 | 0.56 |
| 2026-12-10 |  | down | 10:09 | 10:43 | 34 | -78 | 0.35 |
| 2026-12-10 |  | range | 10:43 | 12:17 | 94 | +55 | 0.11 |
| 2026-12-10 |  | down | 12:17 | 14:22 | 125 | -173 | 0.30 |
| 2026-12-10 |  | range | 14:22 | 15:30 | 68 | +3 | 0.01 |
| 2026-12-11 |  | range | 09:15 | 09:17 | 2 | -14 | 1.00 |
| 2026-12-11 |  | up | 09:17 | 09:56 | 39 | +157 | 0.36 |
| 2026-12-11 |  | down | 09:56 | 10:51 | 55 | -122 | 0.33 |
| 2026-12-11 |  | range | 10:51 | 11:16 | 25 | +11 | 0.07 |
| 2026-12-11 |  | up | 11:16 | 14:08 | 172 | +324 | 0.31 |
| 2026-12-11 |  | range | 14:08 | 15:30 | 82 | -30 | 0.07 |


## Appendix B. Causal onsets, every day

Direction onsets of the CUSUM label with the signed index move over the next 30 minutes (+ = the label's way; - = too late in the day to measure), and onsets of the active-volatility state.

| day | causal direction onsets: time, side (signed points over the next 30 minutes) | active-volatility onsets |
|---|---|---|
| 2026-10-19 E | 09:26 down (-24); 09:33 up (+38); 09:59 down (-42); 14:45 up (-11); 15:08 down (-); 15:17 up (-); 15:27 down (-) | 09:16, 10:01, 12:05, 13:23, 14:03, 15:14 |
| 2026-10-21 | 09:53 down (+82); 12:34 up (-39); 13:03 down (+9); 15:04 up (-) | 09:16, 10:02, 10:13, 11:16, 11:41, 11:57, 12:34, 13:00, 15:12 |
| 2026-10-22 | 09:40 up (-11); 10:04 down (-171); 10:13 up (+64); 10:50 down (-69); 11:08 up (-38); 11:35 down (+107); 12:28 up (+72); 13:21 down (+10); 14:35 up (-33); 14:50 down (-12) | 09:16, 09:40, 09:51, 10:13, 10:33, 10:53, 11:46, 12:28, 12:53, 13:27, 14:44 |
| 2026-10-23 | 09:52 down (+134); 11:18 up (-19); 11:58 down (-4); 13:39 up (+65); 14:54 down (-31) | 09:16, 10:16, 10:35, 11:02, 12:23, 12:47, 13:37, 14:53, 15:01 |
| 2026-10-26 | 09:22 down (-87); 09:30 up (+188); 10:39 down (-4); 10:43 up (-58); 11:34 down (-73); 12:00 up (+17); 12:44 down (-47); 13:03 up (+15) | 09:16, 09:30, 09:54, 10:07, 10:39, 11:33, 14:09 |
| 2026-10-27 E | 10:02 up (-69); 10:21 down (-72); 12:43 up (-116); 12:53 down (+100); 14:20 up (+66); 15:23 down (-) | 09:16, 10:01, 10:21, 12:43, 13:09, 14:16, 14:32, 14:37, 14:55, 15:22 |
| 2026-10-28 | 09:46 up (-76); 10:02 down (+72); 11:01 up (+33); 13:17 down (-24); 13:29 up (-8); 14:24 down (-31); 14:28 up (-18); 14:38 down (-28); 14:53 up (-19) | 09:16, 10:17, 13:00, 13:29, 14:26, 14:41 |
| 2026-10-29 | 10:08 up (+70); 11:12 down (-28); 11:18 up (+3); 12:46 down (-34); 13:07 up (+28) | 09:16, 09:22, 11:20, 12:46, 14:26 |
| 2026-10-30 | 09:32 up (-4); 09:55 down (+63); 10:44 up (+51); 13:30 down (+45); 13:52 up (-2); 13:57 down (-56); 14:17 up (-4); 14:47 down (+7) | 09:16, 09:29, 09:52, 10:02, 10:36, 11:02, 11:30, 11:57, 13:09, 13:33, 13:44, 14:23 |
| 2026-11-02 | 10:27 up (+2); 11:47 down (-66); 12:10 up (-16); 12:33 down (+34); 13:20 up (-27) | 09:16, 12:07, 12:33, 12:55, 13:10, 13:33, 14:37 |
| 2026-11-03 E | 09:26 up (+19); 11:05 down (-10); 11:26 up (+26); 11:32 down (-66); 11:37 up (+31); 12:11 down (-12); 12:28 up (+23); 14:18 down (-10); 14:37 up (-20) | 09:16, 11:05, 11:32, 12:11, 12:51, 13:18, 14:18, 14:35, 14:48, 15:21 |
| 2026-11-04 | 09:20 up (+72); 10:18 down (+25); 10:48 up (-15); 10:58 down (-9); 11:17 up (-50); 11:32 down (+44); 12:25 up (+45); 12:34 down (-48); 12:42 up (+12); 14:03 down (-32); 14:18 up (+22) | 09:16, 10:20, 10:45, 10:52, 11:02, 11:11, 11:37, 11:43, 12:17, 14:17 |
| 2026-11-05 | 09:39 up (-2); 10:07 down (-8); 11:31 up (-1); 13:56 down (+18); 14:06 up (-23); 14:20 down (-26); 14:34 up (-15); 15:01 down (-); 15:11 up (-) | 09:16, 09:32, 13:03, 13:38, 13:56, 14:25, 15:01 |
| 2026-11-06 | 09:18 up (+148); 09:39 down (-127); 09:46 up (+54); 10:38 down (+30); 11:04 up (+5); 12:04 down (-104); 12:11 up (+65); 14:09 down (-91); 14:31 up (+53) | 09:16, 09:28, 09:38, 09:47, 10:11, 10:29, 10:54, 11:27, 11:31, 12:11, 13:01, 13:11, 13:46, 14:10, 14:36, 15:07 |
| 2026-11-09 E | 09:41 down (-54); 09:46 up (-18); 10:41 down (+18); 10:49 up (+19); 11:43 down (+73); 13:06 up (-60); 13:15 down (-2); 14:13 up (+28); 14:26 down (+18); 15:02 up (-); 15:21 down (-); 15:27 up (-) | 09:16, 09:43, 11:15, 11:34, 12:02, 13:06, 14:13, 15:18 |
| 2026-11-11 | 12:13 down (+49); 12:52 up (-41); 13:09 down (+60); 13:59 up (+24); 14:17 down (+34); 14:31 up (-89); 14:46 down (+73); 15:18 up (-) | 09:16, 13:32, 14:29, 14:45, 15:10, 15:23 |
| 2026-11-12 | 09:18 up (+99); 11:13 down (+34); 12:48 up (-37); 13:20 down (-50) | 09:16, 11:52, 12:29, 13:40, 13:54, 14:33 |
| 2026-11-13 | 09:37 up (+35); 11:01 down (+31); 14:31 up (+17) | 09:16, 10:36, 12:24, 12:39, 13:21, 13:48, 13:59, 14:32 |
| 2026-11-16 | 09:18 down (-83); 09:40 up (+10); 10:31 down (+22); 11:06 up (-12); 12:22 down (+0); 14:21 up (-0) | 09:16, 10:41, 12:10, 12:19, 13:54, 14:01 |
| 2026-11-17 E | 09:45 up (+31); 12:37 down (+48); 13:16 up (+24); 14:18 down (+16); 15:10 up (-); 15:26 down (-) | 09:16, 11:56, 12:06, 13:06, 13:39, 14:18, 14:33, 15:08 |
| 2026-11-18 | 09:28 down (-6); 09:54 up (-32); 11:56 down (-19); 12:17 up (-95); 12:23 down (+40); 13:19 up (-37) | 09:16, 09:54, 10:28, 10:58, 11:09, 11:27, 11:34, 11:46, 11:57, 12:46, 15:05 |
| 2026-11-19 | 09:29 down (-161); 09:37 up (+101); 14:45 down (-38); 15:05 up (-) | 09:16, 09:41, 14:01, 14:26, 15:05, 15:11 |
| 2026-11-20 | 09:19 up (-15); 11:01 down (-12); 11:23 up (+22); 14:33 down (-36); 14:52 up (+9) | 09:16, 09:46, 10:10, 12:23, 12:45, 14:33, 15:04 |
| 2026-11-23 E (held-back) | 09:18 down (+222); 09:37 up (-23); 09:41 down (+39); 11:09 up (-10); 11:20 down (+51); 14:19 up (-47); 14:52 down (+38) | 09:16, 09:59, 10:07, 10:52, 11:09, 11:16, 13:53, 14:22, 14:55, 15:17 |
| 2026-11-25 (held-back) | 09:34 up (-41); 12:10 down (+116); 12:16 up (-148); 12:31 down (+157); 13:25 up (+32); 13:36 down (-77); 14:02 up (-43); 14:23 down (-25) | 09:16, 11:07, 12:10, 12:31, 12:58, 13:20, 13:49, 14:00, 14:10, 14:23, 14:43 |
| 2026-11-26 (held-back) | 09:43 down (-88); 09:52 up (+65); 13:13 down (+11); 13:19 up (-33); 13:33 down (+46); 14:09 up (+52); 14:15 down (-135); 14:24 up (+71); 14:54 down (-8) | 09:16, 10:15, 11:57, 13:13, 13:47, 14:09, 14:26, 14:53 |
| 2026-11-27 (held-back) | 10:24 down (+48); 12:01 up (-25); 12:06 down (-3); 12:29 up (-50); 12:37 down (+0); 12:49 up (-50); 13:08 down (-4); 13:46 up (-15); 13:50 down (-42); 14:13 up (-55); 14:41 down (+62) | 09:16, 09:51, 11:28, 12:02, 12:37, 13:46, 14:13, 14:41 |
| 2026-11-30 (held-back) | 09:17 up (+49); 10:05 down (-53); 10:32 up (-20); 14:22 down (-9); 15:10 up (-) | 09:16, 12:03, 12:15, 12:49, 13:16, 14:22, 14:47 |
| 2026-12-01 E (held-back) | 09:29 up (-19); 09:34 down (+47); 12:09 up (+33); 12:32 down (+89); 14:27 up (+31); 15:22 down (-) | 09:16, 10:06, 11:22, 12:09, 12:45, 13:16, 13:33, 14:36, 15:03, 15:21 |
| 2026-12-02 (held-back) | 10:47 down (-35); 11:04 up (+27); 11:49 down (+19); 12:13 up (+27); 12:16 down (-81); 12:39 up (+21); 13:36 down (+29); 14:32 up (-15); 14:56 down (-2) | 09:16, 11:30, 12:16, 12:48, 13:26, 13:35, 14:32, 14:48, 15:02, 15:10 |
| 2026-12-03 (held-back) | 09:41 down (+110); 11:01 up (+40); 11:36 down (+78); 13:02 up (+73); 14:11 down (-1); 15:05 up (-) | 09:16, 11:00, 11:14, 11:36, 13:08, 13:35, 14:03, 14:35, 14:46 |
| 2026-12-04 (held-back) | 09:26 up (+5); 10:05 down (-200); 10:08 up (+107); 11:50 down (+11); 13:12 up (+41); 13:49 down (-4); 14:39 up (+22); 15:23 down (-) | 09:16, 10:04, 10:52, 11:09, 11:56, 12:37, 13:41, 14:24, 14:35 |
| 2026-12-07 (held-back) | 10:16 down (-40); 11:03 up (-21); 12:19 down (-61); 12:27 up (+41) | 09:16, 11:02, 12:19, 12:33, 14:49, 15:08 |
| 2026-12-08 E (held-back) | 10:16 up (+30); 10:41 down (-47); 10:51 up (+16); 11:39 down (+99); 12:27 up (-9); 12:35 down (-5); 13:05 up (-27); 13:19 down (+10); 14:29 up (-27); 15:01 down (-) | 09:16, 10:16, 10:27, 10:41, 11:57, 12:26, 13:02, 13:14, 14:29, 15:01 |
| 2026-12-09 (held-back) | 09:43 up (-64); 10:05 down (+32); 11:39 up (-20); 12:50 down (+44); 14:10 up (+85); 14:56 down (+9) | 09:16, 11:23, 12:31, 14:26, 14:30, 14:39, 14:56 |
| 2026-12-10 (held-back) | 09:17 up (-82); 09:37 down (+40); 10:08 up (-52); 10:20 down (+1); 12:10 up (-37); 12:20 down (+24); 14:27 up (-11); 15:26 down (-) | 09:16, 11:14, 11:22, 12:10, 14:07, 15:01, 15:24 |
| 2026-12-11 (held-back) | 09:21 up (+66); 10:16 down (+54); 10:59 up (-18); 11:13 down (-38); 11:22 up (+24); 14:30 down (-11); 14:41 up (-7); 15:03 down (-); 15:22 up (-) | 09:16, 09:26, 09:41, 09:55, 10:15, 10:59, 11:11, 11:30, 11:43, 12:19, 12:26, 12:37, 12:57, 14:04 |


## Appendix C. The 33 retrospective trends of 200 points or more

When the causal label caught each one, and what ln(put OI / call OI) did, signed by the trend (+ = moved the trend's way: puts added on a rise, calls on a fall).

| day | retrospective trend | points | eff | causal alarm | delay min | points given up | points left | (F-maxpain)/rem at alarm | signed change of ln(put OI/call OI): 30 min before pivot | first 30 min after | next 30 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 2026-10-19 E | down 09:15-09:29 | -218 | 0.58 | 09:26 | 11 | 117 | 101 | -0.22 | +nan | -0.009 | +nan |
| 2026-10-19 E | up 09:29-09:38 | +204 | 1.00 | 09:33 | 4 | 86 | 118 | +0.21 | -0.155 | +0.166 | +nan |
| 2026-10-19 E | down 11:12-14:28 | -235 | 0.20 | label already on this side | - | - | - | - | +0.022 | +0.068 | +0.072 |
| 2026-10-21 | down 11:05-12:24 | -294 | 0.43 | label already on this side | - | - | - | - | -0.020 | +0.071 | +0.063 |
| 2026-10-23 | down 09:43-10:18 | -260 | 0.73 | 09:52 | 9 | 81 | 179 | -0.28 | -0.001 | +0.117 | -0.071 |
| 2026-10-23 | up 13:17-13:45 | +222 | 0.69 | 13:39 | 22 | 119 | 103 | -0.09 | -0.017 | +0.006 | +nan |
| 2026-10-26 | up 09:26-10:09 | +340 | 0.49 | 09:30 | 4 | 86 | 254 | -0.07 | -0.032 | -0.015 | +0.191 |
| 2026-10-27 E | down 12:45-14:17 | -200 | 0.35 | 12:53 | 8 | 50 | 151 | -0.13 | -0.026 | +0.072 | +0.067 |
| 2026-10-28 | up 10:22-13:01 | +305 | 0.28 | 11:01 | 39 | 91 | 213 | -0.04 | -0.051 | +0.008 | +0.052 |
| 2026-10-29 | up 09:23-10:31 | +205 | 0.39 | 10:08 | 45 | 108 | 97 | +0.25 | +0.006 | +0.026 | +0.143 |
| 2026-10-30 | up 10:35-12:05 | +207 | 0.33 | 10:44 | 9 | 49 | 158 | +0.11 | -0.088 | -0.024 | +0.095 |
| 2026-11-04 | up 12:16-13:42 | +229 | 0.40 | 12:25 | 9 | 50 | 179 | +0.11 | -0.016 | -0.039 | +0.012 |
| 2026-11-05 | up 10:45-13:51 | +231 | 0.26 | 11:31 | 46 | 58 | 173 | +0.58 | +0.020 | -0.024 | +0.063 |
| 2026-11-06 | up 09:15-10:30 | +319 | 0.37 | 09:18 | 3 | 69 | 250 | - | +nan | -0.065 | +0.103 |
| 2026-11-06 | up 11:01-15:30 | +453 | 0.22 | 11:04 | 3 | 44 | 409 | +0.24 | +0.010 | -0.094 | -0.001 |
| 2026-11-09 E | up 10:45-11:38 | +237 | 0.41 | 10:49 | 4 | 54 | 183 | -0.06 | -0.050 | +0.042 | +0.061 |
| 2026-11-09 E | up 13:18-14:18 | +213 | 0.41 | 14:13 | 55 | 132 | 81 | +0.80 | +0.012 | -0.031 | +0.175 |
| 2026-11-12 | up 09:15-10:01 | +267 | 0.56 | 09:18 | 3 | 124 | 142 | - | +nan | +0.150 | +0.027 |
| 2026-11-19 | up 09:30-10:19 | +211 | 0.43 | 09:37 | 7 | 69 | 143 | -0.10 | -0.014 | +0.140 | +0.109 |
| 2026-11-20 | up 11:08-14:25 | +310 | 0.24 | 11:23 | 15 | 53 | 257 | +0.28 | -0.009 | -0.022 | +0.196 |
| 2026-11-23 E (held-back) | down 09:15-09:35 | -412 | 0.74 | 09:18 | 3 | 104 | 308 | - | +nan | +0.300 | +nan |
| 2026-11-23 E (held-back) | down 09:39-11:05 | -204 | 0.20 | 09:41 | 2 | 73 | 131 | -0.02 | +0.312 | -0.014 | +0.047 |
| 2026-11-23 E (held-back) | down 11:18-15:30 | -300 | 0.15 | 11:20 | 2 | 58 | 243 | -0.04 | +0.062 | +0.002 | +0.133 |
| 2026-11-25 (held-back) | up 09:17-11:45 | +298 | 0.24 | 09:34 | 17 | 106 | 192 | +0.20 | +nan | +0.112 | +0.013 |
| 2026-11-25 (held-back) | down 11:45-13:17 | -356 | 0.36 | 12:10 | 25 | 81 | 275 | +0.22 | -0.010 | -0.045 | +0.071 |
| 2026-11-26 (held-back) | up 09:46-10:56 | +269 | 0.38 | 09:52 | 6 | 94 | 174 | +0.03 | +0.091 | -0.027 | +0.034 |
| 2026-11-27 (held-back) | down 10:10-11:31 | -227 | 0.35 | 10:24 | 14 | 87 | 140 | -0.13 | +0.003 | +0.020 | +0.093 |
| 2026-11-30 (held-back) | up 10:07-13:21 | +236 | 0.23 | 10:32 | 25 | 96 | 140 | +0.19 | +0.031 | -0.044 | +0.032 |
| 2026-12-01 E (held-back) | down 09:31-11:29 | -220 | 0.24 | 09:34 | 3 | 60 | 160 | +0.13 | +0.005 | +0.181 | +0.057 |
| 2026-12-03 (held-back) | down 09:33-10:09 | -202 | 0.56 | 09:41 | 8 | 75 | 127 | +0.02 | -0.044 | +0.031 | -0.009 |
| 2026-12-04 (held-back) | up 10:06-10:23 | +251 | 0.56 | 10:08 | 2 | 143 | 109 | +0.00 | -0.095 | +0.136 | +nan |
| 2026-12-08 E (held-back) | up 09:17-10:29 | +259 | 0.52 | 10:16 | 59 | 174 | 84 | +0.75 | +nan | +0.213 | +0.224 |
| 2026-12-11 (held-back) | up 11:16-14:08 | +324 | 0.31 | 11:22 | 6 | 33 | 290 | -0.15 | -0.071 | -0.041 | +0.060 |
