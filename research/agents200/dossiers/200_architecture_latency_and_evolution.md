# Agent 200 Evidence Dossier — System Architecture, Latency & Daily Evolution

- **Cluster**: `10_standalone_retired_and_crosscut`
- **28 Dec operational facts (`docs/220 §6`, `docs/221 §1, §3, §4`)**:
  - Slowest engine session of last 9 days: median pass **`66 ms`** (vs `34 ms` on 23–24 Dec); `3,368–3,399` passes >300 ms; worst `1,068.26 ms` (thread CPU 781 ms, books 345 ms, pre-books 164 ms, 1s work 161 ms, market 109 ms) at ~355 MHz CPU, 91–93% busy, queue 25–44.
  - Observer restarted ~11× after blocked pipe writes (`4,387` skipped pubs: 4,250 seq gaps + 137 rejected ages).
  - `APEX_SHADOW24=1` and `APEX_THREAD_BOOST=1` set default ON in `run_apex.py:100-101`.
  - Three untested-live components on 29 Dec: rewritten Shadow 24 sender/worker, S/R extremes paper book, observer S/R rank tables.
  - `tests/live_ui219.cjs` cannot run (Playwright missing); 265/266 Python & 73/74 JS pass after Doc 221 mends (vs 6 Python & 5 JS failing prior).
  - Shadow 24 engine restart limit after ~412 closed shadow trades (hand-off slot size).
- **Verified still-open Doc 180 Phase-0 code bugs (checked 28 Dec)**:
  1. `apex/static/insight-model.js:160` — strict `robust = min(p,n)+missing < max(p,n)/3` blocks unanimous 75/0/25.
  2. `apex/static/insight-model.js:95-140` — unapproved grade v2 active (blinks 127× on 23 Dec, <3s each); 3 switches still awaiting owner (`SOLD_BOOKS_COUNT`, `CANCELLED_QUEUE_RULE`, `REPEATED_OI_POLL_REPAIR`).
  3. `apex/greeks.py:174` (`theta_year/365/375`) vs `apex/engine/quantview.py:196` (`theta/YEAR_S*60`) — 3.84× `theta_min` mismatch; `375/1440` hardcoded in `summit_entry.py:324` & `insight-research.js:145`.
  4. `apex/engine/paper.py:2558` — `_BOOK_HEAD_CACHE` keys on `(id(b.p), len(b.p))`.
  5. `apex/option_swings.py:626` — `slot > self.last + 1` resets continuity on 1 skipped second.
  6. `apex/engine/council/summit_turn.py:36,39` stops at `15:20`; `apex/engine/sidewatch_samples.py:99` caps at `22500` (15:30).
  7. `apex/engine/reach.py:244` (`p20 >= 28.0` → `'HIGHER ODDS'`); `apex/engine/trade_conviction.py:426` reads `gain_peak_pct`/`peak_pct`; `apex/static/dashboard-health.js:5` frozen at `build='171.1'`.
  8. Operational note: `secrets/` default profile tracked in private `ApexOptionsLatest` per owner 28 Dec 07:50 instruction (Doc 214).
- **Task**: Design the streamlined architecture, Phase-0 bug closure plan, retirement of redundant books (32 safe now + 65 coupled), latency/thermal hardening, and the exact nightly automated self-improvement pipeline so the system evolves measurably day by day without breaking live trading or overfitting.
