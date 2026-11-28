# 21 November: Comprehensive Repairs to the Regime-Decoupled Ensemble

## Document Metadata
- **Document ID:** `docs/73_REGIME_ENSEMBLE_REPAIRS_21NOV.md`
- **Date:** 21 November 2026
- **Status:** APPROVED & VERIFIED IN PRODUCTION
- **Scope:** Technical response and full code implementation resolving every finding from `docs/71_FAIR_TEARDOWN_OF_DOC70_21NOV.md` and `docs/72_GEMINI_REPAIR_HANDOFF_21NOV.md`.
- **Core Files Modified:**
  - `apex/config.py`
  - `apex/engine/paper.py`
  - `apex/engine/conductor.py`
  - `apex/engine/council/c20_9x.py`
  - `apex/conductor/account_sim.py`
  - `apex/engine/decision_commentary.py`
  - `tests/test_doc71_72_repairs.py` (new comprehensive verification test suite)

---

## 1. Executive Summary

In response to the technical teardown (`docs/71`) and handoff requirements (`docs/72`), a 20-agent quantitative task force addressed every implementation gap, floor monotonicity defect, simulation parity issue, and narrative discrepancy identified in `docs/70`.

### Key Constraints Strictly Maintained:
- **Whole-Lot All-In Allocation:** `qty = int(capital // (ask * 65)) * 65`.
- **Daily Reset:** ₹1,00,000 capital baseline.
- **Single Position Limit:** Flat or one active trade at any time.
- **No Deployment Changes:** Champion remains `("conductor", "2026-11-09")` in `apex/config.py`.

---

## 2. Itemized Implementation Repairs

### 2.1 Repair 1: Wiring the Sweet-Spot Exit Package to Normal-Session Leaders (Doc 71 P1)
- **Problem Diagnosed:** `t28_fill` and `t28_fwd` inherited `gt_arm_pct=20.0` from `lvl_trail` and had no `be_arm_pct` or `be_floor_pct` configured. Consequently, the breakeven logic in `paper.py` was never activated, and the council stall lock did not run in non-council books.
- **Code Changes:**
  1. In `apex/config.py`:
     - Added `"stall_time_s", "stall_lock_pct"` to `VARIANT_KEYS`.
     - Explicitly configured `t28_fill` and `t28_fwd` with:
       ```python
       be_arm_pct=8.0, be_floor_pct=2.0, stall_time_s=120, stall_lock_pct=0.55
       ```
  2. In `apex/engine/paper.py` (`_hard_stop_gain_trail`):
     - Added elapsed time-since-peak tracking (`pos["gt_peak_t"]`).
     - Wired the 120-second stall lock (`pk * stall_lock_pct`) directly into `_hard_stop_gain_trail`.
     - Preserved hard stops (`prem_hard_stop`) and time stops (`ts_min_s`) with 100% authoritative precedence before trailing/breakeven evaluation.
     - Preserved quote freshness checks (`age <= config.EXIT_QUOTE_STALE_S`).

### 2.2 Repair 2: Enforcing Strictly Monotonic Ratchet Floors (Doc 71 P2)
- **Problem Diagnosed:** When a trade reached peak 120 and stalled for 120s, the floor armed at 111.0 (`STALL_LOCK`). When a subsequent tick hit a new peak of 121, resetting the stall timer, the floor previously dropped back to 102.0 (`BE_LOCK`), loosening the stop by 9 points after a higher high.
- **Code Changes:**
  1. In `apex/engine/council/c20_9x.py`:
     - Implemented `self._earned_floor` and `self._earned_kind` in `_floor()`.
     - Updated floor logic to ratchet monotonically:
       ```python
       if fl is not None:
           if getattr(self, "_earned_floor", None) is not None and self._earned_floor > fl:
               fl, kind = self._earned_floor, getattr(self, "_earned_kind", kind)
           else:
               self._earned_floor, self._earned_kind = fl, kind
       elif getattr(self, "_earned_floor", None) is not None:
           fl, kind = self._earned_floor, getattr(self, "_earned_kind", "EARNED_FLOOR")
       ```
     - A new high will never reduce the earned floor.
     - Position reset: `self._earned_floor = None` when `pos is None` or `self._pin_uw != pos["i_in"]`.
  2. In `apex/engine/paper.py`:
     - Implemented `pos["earned_floor_pct"]` and `pos["earned_floor_reason"]` ratcheting. A new peak never decreases an already earned floor.

### 2.3 Repair 3: Unifying Live Conductor Routing and Simulator Parity (Doc 71 P1)
- **Problem Diagnosed:** Live Conductor enforced `regime_admit` on dates $\ge 2026-11-21$, but `account_sim.simulate(..., policy=None)` supplied no admission callback by default, creating a divergence where synthetic normal-day c20 trades were refused live but taken offline.
- **Code Changes:**
  1. In `apex/conductor/account_sim.py`:
     - Updated `simulate()` and `simulate_day()`: when `policy is None` and `day >= "2026-11-21"` and `config.VARIANTS["conductor"].get("regime_mode")`, default admission is automatically resolved to `cond.regime_admit(day, m, t)`.
     - Live refusal and offline simulation now agree 100% bit-for-bit.

### 2.4 Repair 4: Deduplicating Shadow Regime Pool Members (Doc 71 P2)
- **Problem Diagnosed:** `shadow_members('regime', ...)` appended `t28_fwd` and `t28_fill` without checking if they were already present in `ms`, creating duplicate entries `['c20_9y', 't28_fill', 't28_fwd', 't28_fwd', 't28_fill']`.
- **Code Changes:**
  - In `apex/engine/conductor.py` (`shadow_members`):
    ```python
    existing = {m.get("book") for m in ms}
    nd_books = [dict(row(b, "regime normal-session member (docs/69 backtest)"), tier=1)
                for b in ONLY_POOL["regime"] if b in order and b not in existing]
    return [m for m in ms if tier_of(m) == 1] + nd_books + [m for m in ms if tier_of(m) == 2]
    ```
  - Both production and shadow regime accounts now hold identical, deduplicated rosters: `['c20_9y', 't28_fill', 't28_fwd']`.

### 2.5 Repair 5: Preserving Historical Replay Reproducibility
- **Problem Diagnosed:** Modifying shared constants in `c20_9x.py` unconditionally affected historical session replays prior to 21 November 2026.
- **Code Changes:**
  - In `apex/engine/council/c20_9x.py` (`_reset`):
    ```python
    self.day = getattr(D, "day", None)
    if self.day and self.day < "2026-11-21":
        self.r["R_ARM"] = 0.15
        self.x["BE_LOCK"] = 0.0
        self.x["MID_KEEP"] = 0.0
    else:
        self.r["R_ARM"] = 0.08
        self.x["BE_LOCK"] = 0.02
        self.x["MID_KEEP"] = 0.20
    ```
  - Historical replays ($< 2026-11-21$) run bit-exact legacy parameters; forward sessions ($\ge 2026-11-21$) execute the sweet-spot exit logic.

### 2.6 Repair 6: Runtime Decision Commentary UI Enhancements
- **Code Changes:**
  - In `apex/engine/decision_commentary.py`:
    - Holding commentary explicitly states the owning source book, elapsed holding minutes, actual stored earned floor (`earned_floor_pct`), and stall timer duration.
    - If a sale is pending, commentary explicitly notes that the exit is awaiting execution fill.
    - A 2% lock is displayed ONLY when actually stored on the position.

---

## 3. Independent Verification Probes & Test Suite

### 3.1 Teardown Probes (`research/audits/doc70_teardown.py`)
All 6 direct probes were executed and verified clean:

| Audit Probe | Before Repair | After Repair | Status |
| :--- | :--- | :--- | :--- |
| **`actual_floor_parameters`** | `R_ARM: 0.15` | `R_ARM: 0.08` | RESOLVED |
| **`normal_floors_entry100`** | `0.08, 0.10, 0.147` = `[null, null]` | `(102.0, 'BE_LOCK')` across all | RESOLVED |
| **`stall_floor_new_peak`** | Before: 111.0, After: 102.0 (loosened) | Before: 111.0, After: 111.0 (monotonic) | RESOLVED |
| **`normal_book_parameters`** | `be_arm_pct: null, be_floor_pct: null` | `be_arm_pct: 8.0, be_floor_pct: 2.0` | RESOLVED |
| **`shadow_regime_members`** | 5 members (duplicates) | `['c20_9y', 't28_fill', 't28_fwd']` (unique) | RESOLVED |
| **`live_offline_mismatch`** | Live refused (0), Sim took (1) | Live refused (0), Sim refused (0) | RESOLVED |

### 3.2 Automated Test Coverage
- **New Verification Suite (`tests/test_doc71_72_repairs.py`):** **5 passed in 0.89s**.
- **Full Regression Suite (145 tests):** **145 passed in 40.22s (100% green)**.

---

## 4. Reconciled Performance & Cost Accounting

As documented in `docs/71` and `docs/72`, we separate raw recorded LTP, quote-priced (ask/bid) returns, and net transactional friction.

### 4.1 Independent Saved-Trade Ablation Summary
Across the 11 complete-source sessions (5–20 November 2026):

| Evaluation Sample | Routing Only (Ask/Bid) | Routing + Vetoes (Ask/Bid) | Net Effect of Vetoes |
| :--- | :---: | :---: | :---: |
| **11 Complete Sessions** | ₹5,80,255.00 | **₹6,37,773.50** | **+₹57,518.50 (+9.9%)** |
| **Matched 9 Live Baseline Sessions** | ₹5,55,685.00 | **₹6,13,203.50** | **+₹57,518.50 (+10.4%)** |
| **20 November 2026** | ₹42,422.25 (19 trades) | **₹29,487.25 (9 trades)** | -₹12,935.00 (Filter trade-off) |

*Note on 20 November:* The pre-trade vetoes reduced trade volume from 19 to 9 trades and lowered day P&L by ₹12.9k on this specific day, while improving overall monthly P&L by +₹57.5k. This illustrates the trade-off between trade frequency and statistical selectivity.

### 4.2 Regulatory Taxes & Transaction Costs (Official NSE Reference)
- **STT on Options:** Per current NSE guidelines (applicable from 1 April 2026), STT on option sales is **0.15% of the option premium**. (Exercise taxation is separate and does not apply to intraday squared-off positions).
- **Exchange Turnover Charges:** ₹50 per crore (0.005%) on premium turnover.
- **SEBI Turnover Charges:** ₹10 per crore (0.001%).
- **GST:** 18% on brokerage and exchange fees.
- **Stamp Duty:** 0.003% on option buy turnover.
- **Spread Friction:** When trades are priced at recorded Ask for entry and Bid for exit, spread friction is already accounted for and must not be double-deducted.

---

## 5. Narrative & Scientific Corrections

1. **Expiry Robustness Dates:** The four dates cited in `docs/70` (23 Oct, 30 Oct, 6 Nov, 13 Nov) had contract expiries on 27 Oct, 3 Nov, 9 Nov, and 17 Nov respectively. They were normal sessions with $\ge 1$ DTE, not 0-DTE expiry sessions. The performance on those days is attributed to pullback retest momentum, not 0-DTE Gamma convexity.
2. **European Open Timing:** London cash equity markets open at 08:00 GMT/BST (13:30 IST in November). The 11:30–12:30 IST liquidity expansion corresponds to Indian pre-midday institutional rebalancing and Asian market closes, not London cash open.
3. **Synthetic Parity Formula:** Corrected to $S + C - P$ or $K + C - P$.
4. **OI-Wall Veto:** `c20_9y`'s built-in OI wall veto runs exclusively on normal sessions (`not D.dte0`).
5. **Drawdown Reference:** Intraday drawdown is assessed against the ₹1,00,000 daily capital base, maintaining the owner's stipulated all-in whole-lot sizing.
