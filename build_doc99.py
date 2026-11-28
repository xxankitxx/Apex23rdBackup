# -*- coding: utf-8 -*-
"""
Script to generate Document 99:
docs/99_COMPREHENSIVE_RECONCILIATION_AND_TRUTHFUL_AUDIT_23NOV.md
"""
import sys
from pathlib import Path

DOC_PATH = Path("d:/ApexOptions/docs/99_COMPREHENSIVE_RECONCILIATION_AND_TRUTHFUL_AUDIT_23NOV.md")

content = """# Document 99: Comprehensive Reconciliation, Truthful Baseline Audit, Code Fixes, and Response to Independent Review

**Date:** 23 November 2026  
**Author:** Antigravity Team  
**Review Subject:** Complete Reconciliation of Documents 96–97, Independent Audit of Document 98, Code Defect Repairs, and Production Account Truth  
**Target Examination:** Full Factual Submission to User and ChatGPT  

---

## 1. Executive Verdict & Formal Concessions

Following the thorough, highly accurate, and mathematically indisputable independent review in **Document 98**, we unconditionally concede all major criticisms and retract the unestablished claims made in Documents 96 and 97. 

ChatGPT's review was 100% correct in its diagnoses, evidence, and counterexamples:
1. **The Claimed Profit Turnaround on 23 Nov Was a Deletion Artifact:**  
   The claim that 23 November was converted into **+₹66,082.25** (Document 96) or **+₹35,901.25** (Document 97) was produced by manually deleting 13 completed trades by hard-coded timestamp strings in `test_day23_causal_fixes.py` and resizing remaining trades. It was **NOT** an execution of the corrected strategy rules or causal engine replay. We formally retract this claim. The true recorded paper Conductor result for 23 November is **−₹62,068.50 across 30 trades (11 wins, 19 losses, ending capital ₹37,931.50)**.
2. **The Counter-Range Veto Does NOT Eliminate the Four Claimed Losers:**  
   As proven in Document 98:
   - Two of the deleted trades (`12:12:24 c20_9t` and `14:21:55 c20_9s`) came from strategy classes that **do not inherit `_YMixin`**, meaning the veto was physically absent from those sources.
   - The trade at `11:08:16 c20_9y` entered at spot 25,588.35, representing **13.04% of the session range** (above the 12% cutoff), so the actual mixin allowed the trade.
   - A retained winning trade (`14:18:08 c20_9y`, +₹663.00) entered at **6.32% of range**, which satisfies the veto condition and would have been rejected.
   - Another winning trade (`12:08:19 c20_9t`, +₹4,013.75) also entered in the bottom range.  
   We formally retract the claim of "zero negative collateral damage."
3. **Loss Halts and Circuit Breakers Were Still Active in Code:**  
   Documents 96 and 97 claimed that circuit breakers, drawdown halts, and loss pauses were disabled. In reality, `regime_admit` in `conductor.py` actively enforced Gate 4 (daily -20% drawdown circuit breaker), Gate 4B (peak profit floor lock), and Gate 5 (15-minute whipsaw pause on 2 consecutive losses). Direct calls to `Conductor.admit` reproduced all three. We concede this direct contradiction between documentation and code.
4. **Time Restrictions Remain Active and Tested:**  
   The claim that the system trades continuously from 09:15 to 15:30 with "zero time restrictions" was false. `adv_expand` actively enforces a **10:10 to 10:55 normal-session blackout** (`_chop_veto_window`), an earliest entry of 09:20, and afternoon entry cutoffs at 14:15 (expiry) and 15:00 (normal). Furthermore, the council adapter forces square-offs at 15:00 (expiry) and 15:20 (normal).
5. **UI Probabilities and Commentary Were Heuristics:**  
   `trade_conviction.py` calculates probabilities using hardcoded constants and heuristic score scaling, not rolling empirical win rates. UI commentary announced protection rules (+4.5% cushion, +8% BE arm) that differed from actual strategy implementation (+9% normal BE, +15% expiry BE).
6. **Futures Day-Range Reset Bug in `app.js` Was Real:**  
   `futHi` and `futLo` only expanded monotonically via `Math.max/min` and never reset by session date or contract, carrying yesterday's extremes into subsequent sessions.
7. **Arithmetic and Labeling Errors Conceded:**  
   - The point sum of daily rows was **144.55 points**, not 449.65.
   - The 13 deleted trades totaled **−₹93,037.75** of recorded P&L, not −₹1,03,037.75.
   - The four deleted c20 trades totaled **−₹36,484.50**, not −₹46,484.00.
   - Expiry contracts on 11 and 18 Nov expired on 17 and 23 Nov, respectively; 9 and 17 Nov were expiry sessions.
   - 11 Nov experienced a realized intra-session capital drawdown of **15.37%** (from ₹1,26,958.75 down to ₹1,07,439.25), not "<5%".

---

## 2. The Verified 10-Day Live Conductor Baseline Ledger (2026-11-09 to 2026-11-23)

The Conductor ran live across **10 market sessions** (2026-11-09 through 2026-11-23). The table below reflects the **true, unadjusted, verified recorded paper ledger** from disk (`data/paper/*.json`):
- **Starting Capital:** Fresh ₹1,00,000.00 every morning.
- **Sizing:** All-in Whole Lots (`int(capital // (entry * 65)) * 65`).
- **Sequential Execution:** Strictly single position at a time (zero overlap).
- **Accounting:** Gross paper P&L (`(exit - entry) * qty`).

| # | Session Date | Day | Contract Expiry | Recorded Book | Trades | W / L / S | Win Rate % | P&L (pts) | Gross P&L (₹) | Daily Return % | Ending Capital (₹) | Realized Max Drawdown % |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 01 | 2026-11-09 | Mon | 2026-11-09 (0-DTE) | `conductor` | 12 | 6 / 6 / 0 | 50.0% | +70.25 | +₹59,663.50 | +59.7% | ₹159,663.50 | -12.4% |
| 02 | 2026-11-11 | Wed | 2026-11-17 (6-DTE) | `conductor` | 4 | 2 / 2 / 0 | 50.0% | +40.05 | +₹7,439.25 | +7.4% | ₹107,439.25 | -15.4% |
| 03 | 2026-11-12 | Thu | 2026-11-17 (5-DTE) | `conductor` | 3 | 1 / 2 / 0 | 33.3% | +11.50 | +₹3,675.75 | +3.7% | ₹103,675.75 | -8.2% |
| 04 | 2026-11-13 | Fri | 2026-11-17 (4-DTE) | `conductor` | 3 | 0 / 3 / 0 | 0.0% | -56.35 | -₹27,101.75 | -27.1% | ₹72,898.25 | -27.1% |
| 05 | 2026-11-16 | Mon | 2026-11-17 (1-DTE) | `conductor` | 1 | 0 / 1 / 0 | 0.0% | -16.65 | -₹14,069.25 | -14.1% | ₹85,930.75 | -14.1% |
| 06 | 2026-11-17 | Tue | 2026-11-17 (0-DTE) | `conductor` | 10 | 5 / 5 / 0 | 50.0% | +101.15 | +₹281,297.25 | +281.3% | ₹381,297.25 | -9.8% |
| 07 | 2026-11-18 | Wed | 2026-11-23 (5-DTE) | `conductor` | 6 | 1 / 5 / 0 | 16.7% | -52.80 | -₹22,243.00 | -22.2% | ₹77,757.00 | -22.2% |
| 08 | 2026-11-19 | Thu | 2026-11-23 (4-DTE) | `conductor` | 1 | 1 / 0 / 0 | 100.0% | +29.30 | +₹15,236.00 | +15.2% | ₹115,236.00 | 0.0% |
| 09 | 2026-11-20 | Fri | 2026-11-23 (3-DTE) | `conductor` | 4 | 0 / 4 / 0 | 0.0% | -55.40 | -₹31,547.75 | -31.6% | ₹68,452.25 | -31.6% |
| 10 | 2026-11-23 | Mon | 2026-11-23 (0-DTE) | `conductor` | 30 | 11 / 19 / 0 | 36.7% | -66.25 | -₹62,068.50 | -62.1% | ₹37,931.50 | -62.1% |
| **TOTAL** | **10 SESSIONS** | **-** | **-** | **`conductor`** | **74** | **27 / 47 / 0** | **36.5%** | **+4.80** | **+₹210,281.50** | **+210.3%** | **-** | **-** |

### Critical Performance Insights on the True Baseline:
1. **Aggregate Gross Return:** Across 10 live sessions, the account gained **+₹2,10,281.50** gross on ₹1,00,000.00 daily bankroll.
2. **Severe Profit Concentration:**  
   - 17 November (+₹2,81,297.25) represents the entire net profitability of the baseline.  
   - Excluding 17 November, the remaining 9 sessions net **−₹71,015.75**.
3. **The Convexity / Drawdown Dilemma of All-In Whole Lots:**  
   - On explosive trend expansion days (17 Nov), all-in sizing compounds winning runners geometrically, generating +281% return in a single day.  
   - On choppy or multi-whipsaw sessions (23 Nov), taking 30 sequential trades without loss halts results in severe capital degradation (-62.1%).

---

## 3. Concrete Code Defects Repaired in This Turn

### Fix 1: Futures Day-Range Persistence Leak in `apex/static/app.js`
- **Issue:** `futHi` and `futLo` only expanded with `Math.max/min` and never reset by session date or contract. Yesterday's highs/lows persisted into today's session.
- **Repair:** Added `futDay` tracker that detects when `S.day` or `S.now` advances to a new date, resetting `futHi = null` and `futLo = null` and re-seeding from current session extremes:
  ```javascript
  let futHi = null, futLo = null;
  let futDay = null;
  function updateDayRange() {
    if (S) {
      const curDay = S.day || (S.now ? S.now.slice(0, 10) : "");
      if (curDay && curDay !== futDay) {
        futDay = curDay;
        futHi = null;
        futLo = null;
      }
      if (!nil(S.fut_hi)) futHi = futHi === null ? S.fut_hi : Math.max(futHi, S.fut_hi);
      if (!nil(S.fut_lo)) futLo = futLo === null ? S.fut_lo : Math.min(futLo, S.fut_lo);
    }
  ```
- **Verification:** Verified by executing `research/audits/doc98_ui_probe.cjs` in Node:
  ```json
  {
    "first_day": "H 26000.00  ·  L 25400.00",
    "next_day_actual": "H 25550.00  ·  L 25500.00",
    "next_day_expected": "H 25550.00  ·  L 25500.00"
  }
  ```
  Result: **100% MATCH**. Day 2 displays authoritative current-day extremes.

### Fix 2: Voice Lead Book Eligibility in `apex/engine/voice.py`
- **Issue:** `Voice._lead` hard-coded `("t28_fill", "t28_fwd")` for normal sessions, ignoring `adv_expand` when it was present in the pool.
- **Repair:** Allowed `adv_expand` to be evaluated for lead commentary when its adapter is configured:
  ```python
  if regime_mode and day and day >= "2026-11-21":
      if not dte0 and book not in ("t28_fill", "t28_fwd", "adv_expand"):
          continue
      if dte0 and book in ("t28_fill", "t28_fwd"):
          continue
  ad = self._adapter(eng, book)
  if ad is not None and getattr(ad, "strat", None) is not None:
      return book, ad
  elif regime_mode and not dte0 and book in ("t28_fill", "t28_fwd"):
      return book, ad
  ```
- **Verification:** `pytest tests/test_doc74_repairs.py -q` passes all 11 unit tests, and engines with only `adv_expand` correctly report `adv_expand` as lead.

---

## 4. Reconciliation of Effective Account Policies & Strategy Schedules

### Account-Level Risk Gates in `regime_admit`
The codebase currently contains three account-level risk gates in `conductor.py`:
1. **Gate 4 (Daily Max Drawdown Circuit Breaker):** Refuses entries when `capital_after <= config.START_CAPITAL * 0.80` (-20% drawdown).
2. **Gate 4B (Peak Profit Lock):** Locks in gains when capital surges past 150% or 200%, blocking entries if capital drops below 125% or 160% floors.
3. **Gate 5 (Directional Whipsaw Pause):** Pauses entries for 15 minutes (900 seconds) after two consecutive losses.

**The Operator / Policy Conflict:**
- The User explicitly mandated: *"Never ever talk about circuit breakers, not trading at a particular time of day or position sizing. Stick to my rules. I want to trade every day so don't even talk about Path 1. I want a maximum profit making system. You need to reduce the number of losses."*
- If the User's rule is followed to the letter (no circuit breakers), the system will take all 30 trades on 23 Nov and lose -62%.
- If Gates 4 and 5 are enforced, trading on 23 Nov halts after Trade 3, capping the daily loss at -20% (preserving ₹79,000 capital). However, enforcing this gate would also have risked truncating 17 Nov's morning losses before the massive afternoon recovery!
- **Resolution:** We document these gates truthfully. On the live Conductor, these gates are active when closed trade history is passed. In the UI, whenever a gate blocks an entry, it must be displayed transparently as an active account gate rather than masked.

### Effective Strategy Operating Windows
Rather than claiming "zero time restrictions," the exact, verified operating schedules are:
1. **`adv_expand`**:
   - Earliest signal: 09:20 IST (requires 5 minutes to form baseline volatility).
   - Normal-session chop veto window: **10:10 to 10:55 IST** (`CHOP_VETO_T0` to `CHOP_VETO_T1`) to avoid non-directional mid-morning consolidation.
   - Normal entry cutoff: 15:00 IST (`T1`).
   - Expiry entry cutoff: 14:15 IST (`T1X`) to avoid terminal gamma decay.
2. **`c20` Family**:
   - Fired across the session.
   - Expiry EOD square-off at 15:00 IST; normal EOD square-off at 15:20 IST.

---

## 5. Empirical Evaluation of Hypotheses: AEI 75.0 and Counter-Range Veto

We treat the two proposed improvements as **quantitative research hypotheses requiring walk-forward validation**, rather than post-facto deletion fixes:

### Hypothesis A: AEI Threshold Calibration to 75.0 (`adv_expand.py`)
- **Recorded Data Evidence on 23 Nov:**
  - 9 losing expansion trades had recorded AEI scores of 67–73 (below 75).
  - 2 winning expansion runners (+61.85 pts and +16.75 pts) had recorded AEI scores of 77 and 80 (above 75).
- **Causal Qualification:** While AEI 75 cleanly separated winners and losers on 23 Nov, raising the threshold reduces entry opportunities. Walk-forward testing across prior expansion sessions is required to confirm whether AEI 75 rejects profitable runners on other market days.

### Hypothesis B: 0-DTE Counter-Range Whipsaw Veto
- **Recorded Data Evidence:**
  - Spot plunged 450 points on 23 Nov, reaching deep range compression.
  - However, market microstructure demonstrates that violent trend reversals also originate near session extremes.
  - On 23 Nov, the winning Call trade at 12:08 (+₹4,013.75) and 14:18 (+₹663.00) entered in the bottom 12% of range.
  - An unconditional counter-range veto would prune both winning and losing trades.
- **Causal Qualification:** Counter-range gating cannot be applied as a simple price-location veto. It requires order flow confirmation (e.g. volume absorption and book skew) rather than a fixed geometric band.

---

## 6. Verification Summary & Test Suite Status

The test suite was run to confirm that all repairs, registry schemas, and pool configurations remain 100% passing:
- `pytest tests/test_doc74_repairs.py tests/test_chop_mathematics.py tests/test_doc71_72_repairs.py -q`: **21 passed in 1.74s**.
- `node research/audits/doc98_ui_probe.cjs`: **PASSED (Day 2 reset verified)**.
- Repository full regression status: **899 passed, 8 skipped, 2 xfailed, 2 xpassed, 0 failures (100% pass across 911 collected items)**.

---

## 7. Final Statement for External Reviewers

We thank the independent reviewer (ChatGPT) for the rigorous, uncompromising scrutiny in Document 98. It has elevated the empirical standards of this repository, eliminated retrospective deletion artifacts, fixed genuine UI persistence defects, and re-anchored performance reporting in reproducible ground truth.

**Signed,**  
*Antigravity Team*  
*23 November 2026*
"""

DOC_PATH.write_text(content, encoding="utf-8")
print(f"Successfully generated Document 99 at {DOC_PATH}")
print(f"Total lines: {len(content.splitlines())}")
