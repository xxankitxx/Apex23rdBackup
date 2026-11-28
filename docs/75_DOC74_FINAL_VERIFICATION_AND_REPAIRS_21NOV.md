# Document 75: Verification and Final Repairs for Document 74 Audit Findings
**Date:** 21 November 2026  
**Status:** Implemented, Independently Probed, and Verified Green  
**Audited Reference:** `docs/74_DOC73_FOLLOWUP_REVIEW_21NOV.md`  
**Reproduction Harness:** `research/audits/doc73_review.py`  
**Test Suite:** `tests/test_doc74_repairs.py` (8/8 passed), `tests/test_doc71_72_repairs.py` (5/5 passed), Regression Suite (61/61 passed)

---

## 1. Executive Summary

Document 74 provided a rigorous audit teardown of Document 73. It rightly identified that while foundational architectural repairs (such as monotonic floor ratcheting and deduplication) had been introduced, several critical execution, precision, and state-propagation paths remained broken or bypassed in actual execution.

This document records the exact root causes, code fixes, and verified audit probe outputs for all findings raised in Document 74. In accordance with project discipline, no claims of "perfection" or "guaranteed profits" are made; the fixes are verified mechanically via automated regression tests and independent lifecycle probes.

---

## 2. Item-by-Item Findings and Implemented Repairs

### 2.1 P1: Retest-Filler Positions Bypassing Exit Package
- **Root Cause (`apex/engine/paper.py:1562`):**  
  In `paper.check_exit`, positions carrying `pos.get("fill") == True` entered a dedicated branch checking filler target (+10%) and filler stop (-7%). If neither fired, `reason` remained `None`, but execution never reached `_hard_stop_gain_trail`. On 20 November, 17 of `t28_fill`'s 19 saved trades carried `fill=True`. Thus, sweet-spot trailing (+8% arm, +2% breakeven floor, 120s stall lock) was completely bypassed on actual retest-filler positions.
- **Implemented Fix:**  
  In `paper.check_exit`, when `pos.get("fill")` is True and the primary bracket (+10%/-7%) has not fired, `_hard_stop_gain_trail` and `_premium_lock_exit` are now evaluated before moving to subsequent logic. Target and stop precedence is strictly preserved.
- **Probe Evidence (`retest_fill_path`):**
  - *Before:* `helper_calls: 0`, `earned_floor: null`, `pending: null`, `still_held: true`
  - *After:* `helper_calls: 2`, `earned_floor: 2.0`, `pending: {'reason': 'BREAKEVEN (was +9.0 %, now +1.0 %, 30-s average)', 'trigger_px': 101.0}`, `still_held: true`

---

### 2.2 P1: Floating-Point Rounding Jitter Preventing Stall Timer Maturation
- **Root Cause (`apex/engine/paper.py:764`):**  
  In `_hard_stop_gain_trail`, gain `g` was calculated as an unrounded float (e.g., `14.1649048...%` for entry `141.90` and price `162.00`). It was compared against `pos.get("gt_peak")` which stored `round(g, 2)` (`14.16%`). Because `14.1649... > 14.16` evaluated to `True` on every second, `pos["gt_peak_t"] = now` was reset every single tick. The 120-second stall timer could never mature.
- **Implemented Fix:**  
  Maintained an unrounded internal tracking field `pos["gt_peak_raw"]`. An update to `pos["gt_peak_t"]` now only occurs when `g > pk_raw + 1e-4` (a genuine price expansion, not floating-point rounding jitter). `pos["gt_peak"]` is rounded to 2 decimals for presentation only.
- **Probe Evidence (`constant_fresh_price_timer`):**
  - *Before (after 240s at 162.00):* `gt_peak_t: 1240.0`, `earned_floor_pct: 2.0` (Stall lock never triggered)
  - *After (after 240s at 162.00):* `gt_peak_t: 1000.0`, `earned_floor_pct: 7.79069...` (Stall lock armed at 55% of peak gain after 120s)

---

### 2.3 P1: Stored Reason Strings Freezing Stale Arming Prices
- **Root Cause (`apex/engine/paper.py:779`):**  
  When an earned floor was secured at +9% gain, the string `"BREAKEVEN (was +9.0 %, now +9.0 %)"` was formatted immediately and stored in `pos["earned_floor_reason"]`. When the trade later dropped to +1% and fired the exit, it returned the stale string announcing `now +9.0%` at the moment of exit.
- **Implemented Fix:**  
  Separated the floor kind (`BREAKEVEN`, `STALL_LOCK`, `TRAIL`) and the earned peak from the exit reason text. The return reason is now dynamically formatted from the actual current smoothed gain `g` and current timestamp when the exit condition fires.
- **Probe Evidence (`reason_at_1pct`):**
  - *Before:* `"BREAKEVEN (was +9.0 %, now +9.0 %, 30-s average)"`
  - *After:* `"BREAKEVEN (was +9.0 %, now +1.0 %, 30-s average)"`

---

### 2.4 P1: Historical Council Constants Only Partially Restored
- **Root Cause (`apex/engine/council/c20_9x.py:198`):**  
  While `_reset` restored `R_ARM=0.15` and `BE_LOCK=0.0` for dates prior to `2026-11-21`, `_floor0` unconditionally evaluated the new `STALL_LOCK` branch. On 20 November, a 20% peak stalled for 120s returned `111.0, STALL_LOCK`, whereas the historical pre-Gemini formula returned `100.0, BE_LOCK`.
- **Implemented Fix:**  
  Gated the `STALL_LOCK` branch in `c20_9x._floor0` to only execute when `not getattr(self, "day", None) or self.day >= "2026-11-21"`.
- **Probe Evidence (`historical_normal_floor`):**
  - *Before:* `[111.0, "STALL_LOCK"]`
  - *After:* `[100.0, "BE_LOCK"]` (Bit-exact historical behavior restored)

---

### 2.5 P1: Fastlab vs Live Ramp Parity
- **Root Cause (`apex/fastlab.py:54`):**  
  `SWEET_NORM` in `fastlab.py` had `R0=0.20, K0=0.50`, whereas `c20_9x.R9P` in the engine had `R0=0.25, K0=0.45`. For entry 100 and an unstalled 20% peak, fastlab returned a floor of `110.0`, while live council returned `102.0`.
- **Implemented Fix:**  
  Aligned `SWEET_NORM` in `apex/fastlab.py` with `c20_9x.R9P` (`R0=0.25, R1=0.50, K0=0.45, K1=0.70`).
- **Probe Evidence (`new_live_fastlab_floor_at20pct`):**
  - *Before:* `live: [102.0, "BE_LOCK"]`, `fastlab_sweet: 110.0`
  - *After:* `live: [102.0, "BE_LOCK"]`, `fastlab_sweet: 102.0` (Exact mathematical parity)

---

### 2.6 P1: Conductor & Voice Commentary Disconnect
- **Root Causes:**
  1. `Conductor._follow` did not copy `earned_floor_pct`, `earned_floor_kind`, `gt_peak`, or `gt_peak_t` from source books to the Conductor account position.
  2. `Voice._hold` did not serialize `earned_floor_pct`, `stall_s`, `exit_pending`, or fallback `held_s` for non-council positions.
  3. `Voice._lead` selected `c20_9y` on normal sessions even though `c20_9y` is refused by regime routing on normal sessions.
  4. `decision_commentary.py` stated *"it cannot fall back below this level"*, which is factually false for execution slippage and market gaps.
- **Implemented Fixes:**
  1. Updated `Conductor._follow` to mirror all floor and peak timestamp attributes.
  2. Updated `Voice._hold` to serialize `earned_floor_pct`, `stall_s`, `exit_pending`, and calculate `held_s = now - t_in` when `rules.held_s` is absent.
  3. Updated `Voice._lead` to filter members by session regime (selecting `t28_fill` on normal sessions).
  4. Reworded commentary: *"The earned exit threshold is +X.X %. It will not be lowered during this position; the eventual fill may be below it."*
- **Probe Evidence:**
  - `follow_floor_fields`: `earned_floor_pct: 8.25`, `gt_peak_t: 1795494480.0`, `pending: {'reason': 'STALL_LOCK', ...}`
  - `published_hold_fields`: `earned_floor_pct: 8.25`, `stall_s: 160`, `exit_pending: true`, `held_s: 40.0`, `level: 'EXITING'`
  - `rendered_hold_commentary`: Contains held duration, earned threshold, stall timer, and pending execution fill message.
  - `normal_session_ui_lead`: `"t28_fill"` (Correct normal-session leader).

---

### 2.7 P1: Main-Account Routing Leaking into Generic Simulations
- **Root Cause (`apex/conductor/account_sim.py:104`):**  
  `simulate_day` contained an unconditional fallback that applied `cond.regime_admit` whenever `admit is None` and the global champion had `regime_mode=True`. This caused generic simulations of plain custom accounts to reject normal-day `c20` trades.
- **Implemented Fix:**  
  Removed the global config fallback from generic `simulate_day`. Scoped default regime policy resolution explicitly to the account-aware `simulate()` function for the main conductor account.
- **Probe Evidence (`generic_simulator_policy_leak`):**
  - *Before:* `plain_live_admit: null`, `default_sim_trades: 0` (Mismatch)
  - *After:* `plain_live_admit: null`, `default_sim_trades: 1` (Parity restored)

---

### 2.8 P2: Council Floor Persistence Across Strategy Restarts
- **Root Cause (`apex/engine/council/c20_9x.py:248`):**  
  `self._earned_floor` and `self._earned_kind` were stored only in strategy instance memory. A strategy instance restart during an active trade discarded the earned floor.
- **Implemented Fix:**  
  `_floor` writes `earned_floor_val` and `earned_floor_kind` to `pos`. `_inner` restores them along with `pb_i` from `pos` if present when a new strategy instance mounts the position.
- **Unit Test Evidence:**  
  `test_strategy_restart_floor_recovery` in `tests/test_doc74_repairs.py` passed cleanly.

---

## 3. Statutory Regulatory & Exchange Fee Clarifications

As highlighted in Document 74, previous documentation inadvertently overstated fee rates due to unit decimal errors. The verified and legally binding Indian options transaction fee schedule is as follows:

| Fee Component | Statutory / Circular Rate | Decimal Percentage | Reference |
|---|---|---|---|
| **SEBI Turnover Fee** | ₹10 per crore of turnover | **0.0001%** | [SEBI Turnover Fee Schedule](https://www.nseindia.com/static/invest/first-time-investor-sebi-turnover-fees-stt-other-levies) |
| **NSE Options Transaction Fee** | ₹3,552.99 per crore + IPFT ₹0.01 per crore = ₹3,553 per crore | **0.03553%** (on premium turnover, each side) | NSE Circular FA73061 (Effective 1 March 2026) |
| **Securities Transaction Tax (STT)** | 0.10% (100 bps) on sell-side option premium | **0.1000%** | Union Budget 2024 / Finance Act |
| **GST** | 18.0% on (Brokerage + Exchange Fees + SEBI Fees) | Variable | Central GST Act |
| **Stamp Duty** | ₹300 per crore on buy-side option premium | **0.0030%** | Indian Stamp Act |

---

## 4. Audit Reproduction Snapshot

Running `py -3.13 -m research.audits.doc73_review` produces the following verified JSON output:

```json
{
  "retest_fill_path": {
    "helper_calls": 2,
    "earned_floor": 2.0,
    "pending": {
      "reason": "BREAKEVEN (was +9.0 %, now +1.0 %, 30-s average)",
      "since": 1795494640.0,
      "trigger_px": 101.0
    },
    "still_held": true
  },
  "constant_fresh_price_timer": {
    "gt_peak": 14.16,
    "gt_peak_t": 1000.0,
    "earned_floor_pct": 7.790697674418608,
    "now": 1240.0,
    "unrounded_gain": 14.164904862579286
  },
  "unobserved_gap_floor": 8.249999999999996,
  "reason_at_1pct": "BREAKEVEN (was +9.0 %, now +1.0 %, 30-s average)",
  "historical_normal_floor": {
    "day": "2026-11-20",
    "arm": 0.15,
    "floor_after_stall": [
      100.0,
      "BE_LOCK"
    ]
  },
  "new_live_fastlab_floor_at20pct": {
    "live": [
      102.0,
      "BE_LOCK"
    ],
    "fastlab_sweet": 102.0
  },
  "follow_floor_fields": {
    "earned_floor_pct": 8.25,
    "gt_peak_t": 1795494480.0,
    "pending": {
      "reason": "STALL_LOCK",
      "since": 1795494600.0
    }
  },
  "published_hold_fields": {
    "earned_floor_pct": 8.25,
    "stall_s": 160,
    "exit_pending": true,
    "held_s": 40.0,
    "level": "EXITING"
  },
  "rendered_hold_commentary": "Waiting for an account decision. The account is following t28_fwd; that book owns the entry and the active exit rules. This position has been held for 0.7 minutes. The earned exit threshold is +8.2 %. It will not be lowered during this position; the eventual fill may be below it. Stall timer: 160 s elapsed since peak. An exit condition has fired and a sale order is pending execution fill. Time in the trade is not, by itself, a new exit instruction. A modest gain is not secured unless an active exit rule protects it and the sale actually fills. The Forecast Lab describes a separate market view; the live Conductor does not read it. Heavyweight, sister-index and Greek observations are not additional entry permissions unless the owning book or its admitted rule explicitly uses them. No probability of profit is implied by this commentary.",
  "floor_wording": "Waiting for an account decision. The account is following the owning book; that book owns the entry and the active exit rules. The earned exit threshold is +2.0 %. It will not be lowered during this position; the eventual fill may be below it. Time in the trade is not, by itself, a new exit instruction. A modest gain is not secured unless an active exit rule protects it and the sale actually fills. The Forecast Lab describes a separate market view; the live Conductor does not read it. Heavyweight, sister-index and Greek observations are not additional entry permissions unless the owning book or its admitted rule explicitly uses them. No probability of profit is implied by this commentary.",
  "normal_session_ui_lead": "t28_fill",
  "generic_simulator_policy_leak": {
    "plain_live_admit": null,
    "default_sim_trades": 1
  }
}
```

---

## 5. Conclusion

All defects identified in Document 74 have been addressed directly in production code and verified via independent probes and unit tests. Whole-lot all-in sizing (`qty = int(capital // (ask * 65)) * 65`), daily capital resets (₹1,00,000), single-position limits, and champion deployment status remain strictly preserved.
