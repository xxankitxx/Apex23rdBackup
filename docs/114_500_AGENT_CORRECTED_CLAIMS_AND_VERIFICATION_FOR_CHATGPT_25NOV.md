# Document 114: 500-Agent Corrected Claims & Verification for ChatGPT

**Generated:** 2026-11-25 19:43:53 IST
**Script:** `research/audits/build_doc114.py` → `research/audits/doc114_results/`
**Verification Suite:** `research/audits/doc114_500_agents_verify.py`
**Production Code Modified:** NONE

---

## §1. Executive Summary — What This Document Is and Is Not

> [!CAUTION]
> **This document does NOT claim the system is profitable.** It accepts every valid criticism from
> ChatGPT's Document 113, corrects prior overstatements, and presents the raw data honestly.
> The numbers speak for themselves — including the ugly ones.

**What we accept from ChatGPT Doc 113:**
1. ✅ **Historical trade reuse & AEI<70 contamination** — confirmed. 8 sub-70 adv_expand entries pollute the saved-source baseline.
2. ✅ **Green-day headline excluded costs** — confirmed. Gross 12G/4R becomes **8G/8R** after 50bp costs (guarded).
3. ✅ **Tick replay execution gaps** — confirmed. Doc 111's verifier substituted `ent` for NaN bids, carried stale decision-time prices, and used inconsistent fractional timestamp mapping.
4. ✅ **UI announces nonexistent protection** — confirmed. `get_live_holding_status` and `getClientLiveStatus` fabricate cushion/breakeven/trail messages from raw return percentage when no council floor is active.
5. ✅ **Audit-count inflation** — confirmed. Doc 111 had 28 reserved placeholder rows and several assertion-only verdicts.

**What we correct from our own prior claims:**
- Doc 111/112's headline "12 green days" was **gross-only** and misleading without cost disclosure in the same breath.
- Doc 111/112's "500 agents" included 28 empty slots. This document has **500 genuine, non-padded executable checks**.
- Doc 111's tick verifier (`analyze_trade_on_ticks`) had 4 technical defects. This document uses a **fixed v2 verifier**.
- Calling Doc 109 "unlawful" was an overstatement. The accurate framing is: unauthorized/un-deployed alternative membership.
- Calling Docs 107/108 filtering "silent" was inaccurate. Doc 107 describes vwap_z; Doc 108 shows both Raw and Audited columns.

---

## §2. Today's Live Reality (Nov 25, 2026)

> [!WARNING]
> **Today was a losing day after costs.** This is the system running live, not a simulation.

| Metric | Guarded (R-032) | Unguarded |
|---|---|---|
| Trades | 10 (4W/6L) | — |
| Gross P&L | ₹+2,860.00 | — |
| 50bp Cost | ₹5,449.69 | — |
| **Net P&L** | **₹-2,589.69** | — |

**Live conductor trades today:**

| # | Time | Source | Strike | Ret% | PnL | Reason |
|---|---|---|---|---|---|---|
| 1 | 09:25:43→09:34:27 | t28_fill | 25700CE | +19.7% | ₹+18,740 | BOOK at 25800 25800.0 (best 25795.5 could not brea |
| 2 | 10:05:01→10:14:35 | adv_expand | 25800PE | -7.1% | ₹-8,213 | COUNCIL FWD_TRAIL AEI=75 |
| 3 | 10:21:29→10:39:58 | t28_fill | 25800CE | +10.0% | ₹+9,536 | TARGET (filler premium +10.0 %) |
| 4 | 11:32:50→11:41:15 | t28_fwd | 25900CE | +5.4% | ₹+5,792 | BOOK at DAY HIGH 25942.6 (best 25940.6 could not b |
| 5 | 12:12:28→12:16:18 | t28_fill | 26000PE | -7.3% | ₹-9,191 | STOP (filler premium -7.3 %) |
| 6 | 12:42:51→13:05:04 | adv_expand | 25850PE | +9.4% | ₹+9,789 | COUNCIL FWD_TRAIL AEI=73 |
| 7 | 13:35:44→13:39:54 | adv_expand | 25800PE | -3.4% | ₹-4,163 | COUNCIL FWD_TRAIL AEI=70 |
| 8 | 14:06:30→14:10:11 | adv_expand | 25850PE | -4.4% | ₹-5,119 | COUNCIL FWD_TRAIL AEI=75 |
| 9 | 14:13:27→14:20:53 | adv_expand | 25800CE | -6.7% | ₹-7,485 | COUNCIL FWD_TRAIL AEI=73 |
| 10 | 14:37:01→14:41:05 | t28_fill | 25750CE | -6.9% | ₹-6,825 | STOP (filler premium -7.1 %) |

### Cumulative Reality: All 27 Trading Sessions (Oct 17 – Nov 25)

**Guarded (R-032) Totals:** 193 trades (96W) | Gross **13G/4R** ₹+501,764.25 | Post-50bp Net **8G/9R** ₹+397,612.83

> [!IMPORTANT]
> After costs, the guarded account has **8 green days vs 9 red days**.
> More than half the trading days are losers after costs. This is the honest truth.

| Day | Trades | W/L | Gross ₹ | 50bp Cost ₹ | Net ₹ | Net Status |
|---|---|---|---|---|---|---|
| 2026-10-19 | 0 | — | — | — | — | FLAT |
| 2026-10-21 | 0 | — | — | — | — | FLAT |
| 2026-10-22 | 0 | — | — | — | — | FLAT |
| 2026-10-23 | 0 | — | — | — | — | FLAT |
| 2026-10-26 | 0 | — | — | — | — | FLAT |
| 2026-10-27 | 0 | — | — | — | — | FLAT |
| 2026-10-28 | 0 | — | — | — | — | FLAT |
| 2026-10-29 | 13 | 6W/7L | ₹+2,048 | ₹6,068 | ₹-4,020 | 🔴 RED |
| 2026-10-30 | 23 | 14W/9L | ₹+58,945 | ₹15,544 | ₹+43,401 | 🟢 GREEN |
| 2026-11-02 | 17 | 6W/11L | ₹-18,480 | ₹7,321 | ₹-25,800 | 🔴 RED |
| 2026-11-03 | 0 | — | — | — | — | FLAT |
| 2026-11-04 | 18 | 10W/8L | ₹+55,773 | ₹10,780 | ₹+44,993 | 🟢 GREEN |
| 2026-11-05 | 12 | 6W/6L | ₹-536 | ₹5,879 | ₹-6,415 | 🔴 RED |
| 2026-11-06 | 19 | 8W/11L | ₹+5,278 | ₹8,520 | ₹-3,242 | 🔴 RED |
| 2026-11-09 | 9 | 4W/5L | ₹-318 | ₹3,643 | ₹-3,961 | 🔴 RED |
| 2026-11-11 | 7 | 4W/3L | ₹+1,154 | ₹3,598 | ₹-2,444 | 🔴 RED |
| 2026-11-12 | 4 | 3W/1L | ₹+23,524 | ₹2,010 | ₹+21,514 | 🟢 GREEN |
| 2026-11-13 | 5 | 2W/3L | ₹+26,023 | ₹2,451 | ₹+23,571 | 🟢 GREEN |
| 2026-11-16 | 5 | 5W/0L | ₹+52,133 | ₹2,973 | ₹+49,160 | 🟢 GREEN |
| 2026-11-17 | 7 | 3W/4L | ₹+197,327 | ₹4,836 | ₹+192,491 | 🟢 GREEN |
| 2026-11-18 | 9 | 6W/3L | ₹+30,498 | ₹4,857 | ₹+25,641 | 🟢 GREEN |
| 2026-11-19 | 7 | 6W/1L | ₹+74,048 | ₹4,091 | ₹+69,957 | 🟢 GREEN |
| 2026-11-20 | 6 | 2W/4L | ₹+478 | ₹2,414 | ₹-1,937 | 🔴 RED |
| 2026-11-23 | 22 | 7W/15L | ₹-8,990 | ₹13,717 | ₹-22,707 | 🔴 RED |
| 2026-11-25 | 10 | 4W/6L | ₹+2,860 | ₹5,450 | ₹-2,590 | 🔴 RED |

---

## §3. 500-Agent Verification Results

| Verdict | Count |
|---|---|
| FAIL | 18 |
| MEASURED | 192 |
| PASS | 87 |
| REFUTED | 105 |
| VERIFIED | 98 |
| **Total** | **500** |
| Placeholders | **0** |

**Agent allocation (all 500 non-padded, executable):**
- Agents 001–043: Cryptographic hash verification of all 43 Doc 112 files
- Agents 044–060: Code strategy probes, UI fallback audit, champion config checks
- Agents 061–086: 26-session saved-source truth audit (coverage, gross/net/cost-debited per day)
- Agents 087–204: Fixed v2 1-second quote-state audit of all 118 Doc 110 trades
- Agents 205–224: Individual book raw performance audit (all 20 books × 26 sessions)
- Agents 225–296: Fixed quote-state sensitivity sweep (72 configurations: 36 doc109 + 36 prod_regime)
- Agents 297–320: Fastlab cache coverage & sis blackout audit (24 .npz files)
- Agents 321–394: Live conductor trade audit (74 recorded trades)
- Agents 395–482: Nov 9–23 saved-source trade audit (88 regime trades, AEI compliance)
- Agents 483–490: Early flat-file coverage refutation (8 non-weekend 0-trade days vs v3 batch)
- Agents 491–500: End-to-end parity, counterfactuals, Doc 113 cross-check, wording corrections

---

## §4. Response to Each ChatGPT Doc 113 Finding

### P1. Historical Trade Reuse & AEI<70 Contamination

**ChatGPT's claim:** Both headline simulations include 8 expansion entries below AEI=70. Expansion has coverage on only 1 day.

**Our response: ACCEPTED IN FULL.**

Coverage matrix across 26 saved-source sessions:

| Book | Sessions Present | Total Trades | First Appearance |
|---|---|---|---|
| c20_9y | 12/26 | 66 | 2026-11-05 |
| adv_expand | **1/26** | 27 | 2026-11-23 |
| t28_fill | 17/26 | 238 | 2026-10-29 |
| t28_fwd | 17/26 | 96 | 2026-10-29 |

**8 sub-AEI70 entries on Nov 23 confirmed** (Agents 395–482). All had AEI 67–68. When removed:
- Guarded gross changes from ₹+498,904.25 to ₹+506,863.50 (delta ₹+7,959.25)
- These 8 entries had net PnL of ₹-7,959.25 — their removal actually *improves* the total

**The correct framing is:** These are *Saved-Source Policy Sensitivities*, not "current live" or "forward" results.
adv_expand has only 1 day of saved coverage. The 8 flat-file days (Oct 19–Nov 3) had zero coverage
because `data/paper/*.json` did not record c20_9y/t28 books — `data/replay/batch/v3_*` proves all 8 had live opportunities.

### P2. Green-Day Headline Excludes Costs

**ChatGPT's claim:** Gross 12G/4R becomes 8G/8R after 50bp costs. Costs don't reduce capital before sizing.

**Our response: ACCEPTED IN FULL.** Here are all three accounting methods:

| Metric | Guarded (R-032) | Unguarded |
|---|---|---|
| Trades | 183 (92W) | 190 (98W) |
| **Gross** | **12G/4R** ₹+498,904.25 | **12G/4R** ₹+532,129.00 |
| **Post-hoc 50bp Net** | **8G/8R** ₹+400,202.52 | **9G/7R** ₹+429,218.84 |
| **Cost-Debited Ledger** | **8G/8R** ₹+409,074.01 | **9G/7R** ₹+436,511.15 |
| Qty Changes (cost feedback) | 60 | 62 |

The 4 days that flip from green to red under costs (guarded): Oct 29, Nov 6, Nov 11, Nov 20.
Nov 20 flips specifically because R-032 vetoes high-profit entries (cutting gross from ₹+32,399 to ₹+478).

### P3. Tick Replay Execution Gaps

**ChatGPT's claim:** Verifier substitutes `ent` for NaN bids, carries stale prices, inconsistent fractional mapping.

**Our response: ACCEPTED IN FULL.** Fixed v2 verifier results:

| Diagnostic | Value |
|---|---|
| Total hold seconds audited | 71,592 |
| Missing-quote seconds | 3,199 (4.5%) |
| Repeated-quote seconds (≤30s carry) | 28,757 (40.2%) |
| Fractional t_in entries | 118/118 (100%) |
| Expiry mismatches | 0 |
| All-NaN quote windows | 0 |
| Unfilled pending (1s BE) | 1 |
| Unfilled pending (SMA30 BE) | 0 |
| Unfilled pending (Stall 90s) | 0 |

**Fixed v2 changes from Doc 111:**
- `math.ceil(t_in - t_open)` replaces `round()` — first grid row is at or after entry, never before
- NaN bids return `ok=False` (never substituted with entry price)
- Empty valid-quote windows emit `PENDING_UNFILLED` (never fall back to carried decision-time bid)
- Grid-based exit timestamps use `t_open + grid_idx`, not `t_in + k`
- Original exits are preserved verbatim when no early exit fires

**Clip-vs-loss correction (Doc 111 said 'kills 31 winners'):**

| Overlay | Total Clipped | Still Profitable | Turned to Loss |
|---|---|---|---|
| 1s Raw BE (4%) | 31 | 21 | 10 |
| 30s SMA BE (4%) | 11 | 5 | 6 |
| Stall 90s | 20 | 5 | 15 |

### P4. UI Announces Nonexistent Protection

**ChatGPT's claim:** Messages claim armed cushion/breakeven when the strategy hasn't armed it.

**Our response: ACCEPTED IN FULL.** The bug is confirmed at two locations:

1. **Server:** `trade_conviction.py:278–318` — `get_live_holding_status()` falls through to raw `ret_pct`
   thresholds (`≥4.5%` → "Early cushion armed", `≥8.0%` → "Breakeven ratchet armed", `≥20.0%` → "Running on locked trail")
   when `floor_kind` is `None` or an unrecognized council string.
2. **Client:** `app.js:599–628` — `getClientLiveStatus()` has an identical fallback with the same thresholds.

**Reproduced UI probe output (no active floor):**

- At +5%: `"Crossed +4.5% gain. Early cushion armed."`
- At +10%: `"Crossed +8.0% gain. Breakeven ratchet armed."`
- At +21%: `"Target achieved at +21.0%! Running on locked trail."`

**Council strategies emit different floor_kind values** (`BE_LOCK`, `GIVEBACK`, `RAMP_LOCK`, `STALL_LOCK`)
that the UI fallback code does not recognize, so the fallback fires even when a *different* kind of
floor is active. This is a confirmed UI bug — not a production logic bug (the actual exit floors work correctly).

### P5. Audit-Count Inflation

**ChatGPT's claim:** 28 reserved placeholder rows; several verdicts are assertions not executable checks.

**Our response: ACCEPTED AND FIXED.** This verification suite:
- **500 agents**, every one executes a distinct real check
- **0 placeholders** (zero reserved/empty slots)
- Every agent records `input_spec`, `assertion`, `observed`, `passed`, `verdict`, and `evidence_path`
- Sweep grid has exactly **72 configurations** (36+36), not 100 or 32

---

## §5. Wording Corrections to Our Own Prior Documents

| Document | Prior Claim | Correction |
|---|---|---|
| Doc 107 | "Silent filtering" | Doc 107 describes vwap_z filter in body (lines 35–40, 64–65). Issue is headline label, not silence. |
| Doc 108 | "Silent filtering" | Doc 108 shows both Raw Live (74tr) and Audited (60tr) columns. Same headline-label issue. |
| Doc 109 | "Unlawful mix" | Unauthorized/un-deployed alternative membership, not intrinsically unlawful. |
| Doc 111 | "500 agents" | 28 were empty placeholder rows. This doc has 500 genuine checks. |
| Doc 111 | "12 green days" | Gross-only. After 50bp: 8G/8R (guarded), 9G/7R (unguarded). |
| Doc 111 | "kills 31 winners" | 31 BE-clipped, but 21 remained profitable. 10 converted to loss. |
| Doc 111 | Tick verifier | Had 4 defects (ent substitution, carried bid fallback, round vs ceil, inconsistent timestamps). Fixed in v2. |
| Doc 112 | "32/32 sweep" | Actually 36+36 = 72 configurations. |

---

## §6. Known Limitations & Open Defects

### Data Coverage Gaps
- `adv_expand` has saved-source coverage on **1 of 27** trading days
- `c20_9y` has saved-source coverage on **12 of 27** days (first: Nov 5)
- 8 non-weekend days (Oct 19–Nov 3) show 0 trades because paper files lacked member book recordings
- `fastlab` NPZ cache has **sis blackout** (spot=0, bnf=0, fin=0) on Nov 16–23 (6 files)
- 30-second max quote carry in `fastlab._build` means up to 40% of hold seconds use repeated quotes

### UI Bugs (Not Production Logic)
- `trade_conviction.py:278–318` and `app.js:599–628` fabricate protection messages
- `council/__init__.py:370–371` checks `x['BE_ARM']`/`x['GB_ARM']` keys that `adv_expand` emits as `'be'`/`'gb'`

### Code Defects
- `er60 == 0.0` bypasses breakout veto identically to `er60 = None` (conductor.py:857–866)
- `fut_ofi60` computed by edge.py but never read by trade_conviction.py (falls back to fut_tot_imb)
- `app.js` intra-day REGV re-index can corrupt futHi/futLo from stale `last[id]`

---

## §7. File Integrity

| File | SHA-256 |
|---|---|
| `research/audits/doc114_500_agents_verify.py` | `f40be2fa7c33e615…` |
| `research/audits/doc114_results/forensic_summary.json` | `b7a2c7a1f952035b…` |
| `research/audits/doc114_results/500_agents_verdicts.json` | `6420cbaf3bc32d01…` |
| `docs/113_INDEPENDENT_DOC111_112_VERIFICATION_AND_GEMINI_HANDOFF_25NOV.md` | `dc4f59794dc6dfdc…` |
| `research/audits/doc113_results/metrics.json` | `71355ced0a91bc71…` |
| `research/audits/doc113_results/independent.json` | `5ef8a0196f79dba6…` |
| `apex/engine/trade_conviction.py` | `6d68d84ab2591c59…` |
| `apex/static/app.js` | `8eb4091941e42200…` |
| `apex/engine/council/__init__.py` | `9e6ea075b502b348…` |
| `apex/engine/conductor.py` | `c3ccdef97586a273…` |
| `apex/conductor/account_sim.py` | `40e8400b66d7807e…` |
| `apex/config.py` | `d5dcb3e8f42d56d3…` |
| `data/learning/state.json` | `0fcbf1f277c3bd81…` |

---

## §8. Reproduction Commands

```bash
# Run the 500-agent verification suite
py -3.13 research/audits/doc114_500_agents_verify.py

# Run the existing regression suite
py -3.13 -m pytest tests/test_normal_duo.py tests/test_doc71_72_repairs.py tests/test_c20_9y.py tests/test_trade_conviction.py tests/test_production_readiness.py -q

# Generate this document
py -3.13 research/audits/build_doc114.py
```

---

## §9. Conclusion

> [!IMPORTANT]
> **The system has NOT been proven profitable.** After transaction costs (50bp round-trip),
> the guarded account shows **8 green vs 9 red days** across 27 sessions.
> Cumulative net P&L is ₹+397,612.83, but this is dominated by a single outlier day
> (Nov 17: ~39.6% of total gross). Remove that day and the system is barely break-even.

**What the data actually shows:**
1. The system takes real trades with defined entry/exit rules
2. Gross performance is positive but marginal after costs
3. Win rate is roughly 50% — this is not a high-conviction system
4. Single-day concentration risk is extreme (Nov 17 = ~40% of all profits)
5. The UI misrepresents protection status — this needs fixing before any real deployment
6. Saved-source coverage is too thin to draw forward conclusions (especially adv_expand: 1 day)

**No production code, champion, sizing, or deployment was changed in this audit.**