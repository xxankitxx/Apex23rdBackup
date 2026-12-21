# Replay 149

[Read the decision and detailed findings](../../../docs/149_FULL_ENGINE_SUMMIT_VS_PAIR_AND_TRIO_19DEC.md) · [Open the comparison](results/comparison.html) · [One row per day](results/comparison.csv) · [Trade ledger](results/trades.csv) · [Checksums](results/verification.json)

The replay finished on 20 December IST. It tested the 18 December 2026 Summit configuration. None of the scripts install a live rule. No broker orders are sent.

## Reproduce from the retained evidence

Run from the ApexOptions root in PowerShell with Python 3.13, the project environment and orjson. The retained engine snapshots and local tick recordings are required. The included HTML opens offline without those files.

1. The 42 complete days are under `data/replay/batch/doc149`. Use `py -3.13 research/audits/doc149/batch.py --go` only for missing sessions, with no driver running. An interrupted session starts in a fresh directory. Only one completed run per date is permitted. The older interrupted folders contain evidence for the restart comparison. The frozen code is an isolated copy with the c20_9x date override documented in frozen.json. All other captured production file hashes were unchanged at the end of the run.
2. `py -3.13 research/audits/doc149/bookcheck.py` validates depth timestamps and scans the original tapes for the alternative exit decisions. Cached evidence is keyed to the input manifest, depth file and script. If the background driver creates a report before this step finishes, rerun the report afterward.
3. `py -3.13 research/audits/doc149/report.py` scores completed dates, produces CSVs, the interactive HTML and Doc 149. The narrative in interpretation.md and sampling.md describes this exact run. If changing the data or rules, revise that text separately.
4. `py -3.13 research/audits/doc149/opposite.py` builds the separate exploratory loss-only test from the scored trades and precomputed packet evidence. It does not change the engine.
5. `py -3.13 research/audits/doc149/variance.py` uses the retained 18 December diagnostic run under the trace subfolder and rereads the original spot packets. If the trace is missing, generate it first with `py -3.13 research/audits/doc149/probe.py`. The probe is a second full pass and checks the captured fills against the original replay.
6. `py -3.13 research/audits/doc149/verify.py` verifies the frozen code, raw tape hashes, raw account files, source links, position continuity, gross P&L and independent decimal recalculation of affordable quantities and charges. It writes verification.json. The check covers 64 input files, 336 account-days and 1,926 closed trades including controls and the quarantined session. It independently checked 1,504 trade valuations using depth. It cannot verify whether real exchange orders would have filled.

## Reading the files

- **conductor** means Summit. **audit_pair** and **audit_trio** are the two requested alternatives. Other accounts are research controls. Use the status column to separate 19 October from the 41 scored sessions.
- **gross** is the paper engine’s last-price P&L. **fees** is a last-price simulation with modeled charges. **touch** buys at the ask and sells at the bid with modeled charges. **depth** prices full quantities across up to five levels with freshness and matching checks. **stress** adds another 25 basis points per side to the touch model. Currency is INR. A blank price means unverified, never zero. The suffixes won and lost refer to profitable and losing trades separately. Charges are already deducted in the net fields.
- **touch_booked_peak** is the highest closed net profit so far, including the initial zero. **touch_from_peak** is that peak less final P&L, so a day that never went positive can still have a positive drawdown. The model resets cash daily and compounds all-in lots within the day. Totals do not assume that a losing day leaves ₹100,000 available without replenishment.
- **runs.csv** flags incomplete files and unavailable rules. **unpriced.csv** records the first event that made each pricing scenario incomplete. **restart_check.csv** compares all 542 captured records from interrupted prefixes. **doc148_vs_engine.csv** distinguishes recorded paper and previous reconstructions from current full-engine results.
- **earlier_days.csv** and **opposite_daily.csv** are conditional calculations on the original entry schedule. Only the latter requires a losing bid at the moment of confirmation. In its displayed scenario only the changed exits require adequate displayed size. Baseline entries and other exits still use the touch model. No hypothetical exit changes the engine’s occupied time, rests or later choices in these calculations.
