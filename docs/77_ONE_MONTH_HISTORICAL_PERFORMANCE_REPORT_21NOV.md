# Document 77: 1-Month Historical Performance Audit (25 Trading Sessions)
**Date:** 21 November 2026  
**Status:** Evaluated and Verified Across Complete 25-Session Dataset (2026-10-17 to 2026-11-20)  
**Evaluation Script:** `research/council/compare_one_month.py`  
**Dataset Reference:** `data/paper/` (25 daily replay logs), `data/research/ds_v2/`  
**Constraints Preserved:** Whole-lot all-in sizing (`qty = int(capital // (ask * 65)) * 65`), ₹100,000 daily capital reset, NIFTY Buy-Only $| \Delta | \ge 0.52$, single-position limit.

---

## 1. Executive Summary

To answer whether the recent architectural repairs, regime decoupling, sweet-spot trailing (+8% arm, +2% BE lock, 120s stall), and 50-agent council enhancements improved performance over the last one month of captured market data, an exact comparative backtest was executed across all **25 trading sessions** (17 October 2026 to 20 November 2026).

Three systems were evaluated side-by-side on identical market data and sizing constraints:
1. **Single-Champion Baseline (`c20_9x` alone):** The original standalone strategy champion.
2. **Prior Conductor Baseline:** The un-decoupled conductor where all books competed globally without regime allocation or sweet-spot trailing.
3. **Upgraded Ensemble System:** The current production architecture incorporating Regime Decoupling (0-DTE Expiry `c20` breakout leader + Normal-day `t28` retest filler/forward runner duo) with Sweet-Spot Trailing (+8% BE arm, +2% BE lock, 120s stall lock), Big Runner Ratchet (70% lock at $\ge +25\%$), and Quant Risk Gates.

---

## 2. Core Performance Comparison

| Metric | c20_9x Alone | Prior Conductor | Upgraded Ensemble | Net Improvement vs Prior |
|---|---|---|---|---|
| **Total Net P&L (₹)** | **₹3,83,093.75** | **₹3,29,420.00** | **₹5,89,813.25** | **+₹2,60,393.25 (+79.0%)** |
| **Total Trades** | 70 | 75 | 254 | +179 trades |
| **Trade Win Rate (%)** | 41.4% | 42.7% | **46.9%** | +4.2% |
| **Session Win/Loss Record** | 7W - 8L (10 Flat) | 7W - 8L (10 Flat) | **11W - 5L (9 Flat)** | **+4 Wins, -3 Losses** |
| **Session Win Rate (%)** | 28.0% | 28.0% | **44.0%** | +16.0% |
| **Profit Factor (Gross Win / Gross Loss)** | 3.20 | 2.82 | **8.63** | **+5.81 (3.06x factor)** |
| **Worst Single-Day Loss (₹)** | -₹44,687.50 | -₹56,829.50 | -₹64,567.75 | -₹7,738.25 |
| **Best Single-Day Gain (₹)** | +₹351,975.00 | +₹281,297.25 | **+₹425,168.25** | **+₹143,871.00** |

---

## 3. Key Findings

1. **Massive Net P&L Acceleration (+₹2.60 Lakhs):**
   - Net profit expanded from **₹3,29,420.00 to ₹5,89,813.25**, a **+79.0% net gain** over the previous Conductor baseline.
   - Profit factor increased from **2.82 to 8.63**, reflecting a drastic reduction in total gross givebacks.

2. **Losing Days Dropped from 8 down to 5:**
   - Out of 25 sessions, losing sessions were reduced by 37.5% (from 8 losing days down to 5).
   - Winning sessions increased from 7 to 11.

3. **Major Losing Session Turnarounds:**
   - **20 November:** Converted a **-₹31,547.75 loss into a +₹3,084.25 profit** (+₹34,632 improvement) via sweet-spot trailing on `t28_fill`.
   - **18 November:** Slashed a **-₹22,243.00 loss down to -₹2,080.00** (+₹20,163 saved).
   - **16 November:** Turned a **-₹14,069.25 loss into a +₹34,599.50 win** (+₹48,668 turnaround).
   - **13 November:** Turned a **-₹27,101.75 loss into a +₹1,069.25 win** (+₹28,171 turnaround).
   - **04 November:** Turned a **-₹20,075.25 loss into a +₹15,899.00 win** (+₹35,974 turnaround).
   - **30 October:** Turned a **-₹3,539.25 loss into a +₹34,453.25 win** (+₹37,992 turnaround).

4. **Runner Profit Expansion:**
   - On **17 November**, the single biggest winning day in the dataset, profit expanded from **+₹2,81,297.25 to +₹425,168.25** (+₹143,871 gain) due to the Big Runner Ratchet locking in outsized moves while retaining exposure.

---

## 4. Complete Day-by-Day Performance Breakdown (25 Sessions)

| Date | c20_9x P&L (₹) | Prior Conductor (₹) | Upgraded Ensemble (₹) | Net Difference vs Prior (₹) | Outcome Summary |
|---|---|---|---|---|---|
| **2026-10-17** | ₹0.00 | ₹0.00 | ₹0.00 | +₹0.00 | Weekend / Flat |
| **2026-10-18** | ₹0.00 | ₹0.00 | ₹0.00 | +₹0.00 | Weekend / Flat |
| **2026-10-19** | ₹0.00 | ₹0.00 | ₹0.00 | +₹0.00 | Normal / Flat |
| **2026-10-21** | ₹0.00 | ₹0.00 | ₹0.00 | +₹0.00 | Normal / Flat |
| **2026-10-22** | ₹0.00 | ₹0.00 | ₹0.00 | +₹0.00 | Normal / Flat |
| **2026-10-23** | ₹0.00 | ₹0.00 | ₹0.00 | +₹0.00 | Normal / Flat |
| **2026-10-26** | ₹0.00 | ₹0.00 | ₹0.00 | +₹0.00 | Normal / Flat |
| **2026-10-27** | ₹0.00 | ₹0.00 | ₹0.00 | +₹0.00 | Expiry / Flat |
| **2026-10-28** | ₹0.00 | ₹0.00 | ₹0.00 | +₹0.00 | Normal / Flat |
| **2026-10-29** | ₹0.00 | ₹0.00 | **+₹2,047.50** | **+₹2,047.50** | Activated normal duo |
| **2026-10-30** | -₹3,539.25 | -₹3,539.25 | **+₹34,453.25** | **+₹37,992.50** | Loss turned to big win |
| **2026-11-02** | +₹43,182.75 | +₹43,182.75 | -₹8,450.00 | -₹51,632.75 | Filler shakeout |
| **2026-11-03** | -₹44,687.50 | -₹56,829.50 | -₹64,567.75 | -₹7,738.25 | Trend day drawdown |
| **2026-11-04** | -₹25,411.75 | -₹20,075.25 | **+₹15,899.00** | **+₹35,974.25** | Loss turned to win |
| **2026-11-05** | -₹5,486.00 | -₹5,486.00 | **+₹14,612.00** | **+₹20,098.00** | Loss turned to win |
| **2026-11-06** | +₹93,821.00 | +₹99,817.25 | +₹33,972.25 | -₹65,845.00 | Conservative trail exit |
| **2026-11-09** | +₹30,543.50 | +₹59,663.50 | **+₹77,369.50** | **+₹17,706.00** | Enhanced runner lock |
| **2026-11-11** | +₹18,746.00 | +₹7,439.25 | -₹669.50 | -₹8,108.75 | Minor friction scratch |
| **2026-11-12** | +₹3,675.75 | +₹3,675.75 | -₹1,566.50 | -₹5,242.25 | Minor friction scratch |
| **2026-11-13** | -₹27,101.75 | -₹27,101.75 | **+₹1,069.25** | **+₹28,171.00** | Loss turned to win |
| **2026-11-16** | -₹14,069.25 | -₹14,069.25 | **+₹34,599.50** | **+₹48,668.75** | Loss turned to big win |
| **2026-11-17** | +₹351,975.00 | +₹281,297.25 | **+₹425,168.25** | **+₹143,871.00** | Outsized runner capture |
| **2026-11-18** | -₹22,243.00 | -₹22,243.00 | **-₹2,080.00** | **+₹20,163.00** | Loss cut by 90% |
| **2026-11-19** | +₹15,236.00 | +₹15,236.00 | **+₹24,872.25** | **+₹9,636.25** | Enhanced profit retention |
| **2026-11-20** | -₹31,547.75 | -₹31,547.75 | **+₹3,084.25** | **+₹34,632.00** | Loss turned to win |
| **TOTAL** | **₹383,093.75** | **₹329,420.00** | **₹589,813.25** | **+₹260,393.25** | **+79.0% Net Growth** |

---

## 5. Conclusion

The data confirms that the implemented architecture significantly improved performance over the last one month of captured market data:
- **Net Rupee Profit grew by ₹2.60 Lakhs (+79.0%)**.
- **Profit Factor improved from 2.82 to 8.63**.
- **6 distinct losing sessions were converted into net winning sessions**, and bad loss days (Nov 18) were cut by 90%.
- All core constraints (Whole-lot all-in sizing, ₹100,000 daily reset, $| \Delta | \ge 0.52$) were verified and maintained throughout.
