# Agent 198 Evidence Dossier — Execution, Depth, Fees & Peak-to-Loss Reversals

- **Cluster**: `10_standalone_retired_and_crosscut`
- **45-day aggregate across all 171 books (overlapping — NOT a portfolio!)**: Closes `72,355`, Losses `38,232` (`52.8%`), Rule Gross `+37,840,572.25`, Modeled Fees `+20,355,358.91`, Modeled Net `+17,485,213.34`, Sweep-legs `5,948` vs Touch-legs `13,846`.
- **28 Dec peak-to-loss census (`docs/220 §6`)**:
  - 171 originals (`1,294` closes, `662` losses): `541` positive modeled mark → loss; **`106` ≥+5%**, **`5` ≥+10%**, **`3` ≥+15%** (64 books / 57 distinct windows).
  - 24 Shadow-24 variants (`316` closes, `161` losses): `116` positive mark → loss; **`30` ≥+5%**, `0` ≥+10%, `0` ≥+15% (26 changed windows missing peaks!).
  - Key examples: `conductor_pf` paid ₹124.45 vs rule ₹120.85, peaked ₹143.90 (+15.63%), 3% rule floor ₹124.4755, sold ~₹124.4292 + ₹277.31 fees → −₹293.56. `conductor_d1` +15.01% → −₹2,153.52 under break-even label. `premium_momentum` ₹87.45 → ₹97.35 → ₹86.35 (−₹556.24). Lead `conductor` 10:14 PE paid ₹2.80 over rule ₹110.80 high; 10:19 CE peaked +40.01% and surrendered ₹12,391.16 before exiting ₹173.20.
- **Historical early-exit damage (`docs/208`)**: `E · Trade state` cost `−₹184,589.60` vs pair and added 32 losses (85→117). Doc 209: early sale cost Summit `−₹173,412.16`.
- **New prospective instrumentation**: `research/audits/doc210/net.py` `NetLedger` now records `observed_peaks` (print & full-size bid peaks separately with timestamps & indicative net).
- **Task**: Design an exact funded break-even + giveback-hazard measurement & exit framework (without naïve early-exit runner destruction), accounting for ask slippage, 5-level depth, round-trip NSE fees (`0.03563%` + `0.15%` STT + stamp + GST), and `observed_peaks` validation protocol.
