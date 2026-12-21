# Summit feature comparison

[Results and findings](../../../docs/150_SUMMIT_THREE_CHANGES_FULL_ENGINE_20DEC.md) · [Day table and trade viewer](results/comparison.html) · [Day-by-day file](results/comparison.csv) · [Verification](results/verification.json)

This directory runs the full engine for the 18 December 2026 policy over the same tape archive as Doc 149. Every strategy changes the state of its own account, including when that account is free to take the next entry. The original Summit and the three changes in all seven combinations share each tape. The default application continues to use its previous policy.

## Code paths

- [Clock, peers and account management](../../../apex/engine/summit_policy.py)
- [Confirmed range reversal](../../../apex/engine/council/summit_turn.py)
- [Per-day wiring, quote sampling and Apex Edge filter](../../../apex/engine_main.py)
- [Configuration](../../../apex/config.py) and [Conductor selection](../../../apex/engine/conductor.py)
- [Focused regression tests](../../../tests/test_summit_policy_20dec.py)

The default feature string is empty. Comparison mode is selected only inside the isolated replay workers through APEX_SUMMIT_COMPARISON. The account factory also supports APEX_SUMMIT_FEATURES for one selected configuration. The two choices are mutually exclusive. No switch has been made to the live account. A feature set is a start-of-session decision. A policy change while restoring an open book is outside this experiment.

## Reference isolation

The forecast calibration feed in `Engine._pred_feed` samples open holdings. Allowing experimental positions into those samples could alter the adaptive crowd voter and therefore change Summit itself. The scored snapshot excludes the new comparison books from that input. A six-date pilot and an interrupted worker were set aside under `data/replay/batch/doc150_preisolation`. The separate startup probe under `doc150_note_check` stopped before trading. Neither directory contributes to any result.

On 3 November the previous study and this study disagreed on the reference. To run that date with no experimental accounts at all, use `py -3.13 research/audits/doc150/reference.py 2026-11-03`. This uses the original Doc 149 engine snapshot and seed, with the same reference policy. Existing control-only results in `data/replay/batch/doc150_control` can be checked without rerunning the engine. The report compares the trade records of every shared book and lists differences in baseline_check.csv. Verification checks the standalone tape, code and paper file hashes and individually matches the Summit and p05_adaptive orders. The paired comparison always uses the Summit instance from the same engine pass as its seven alternatives.

## Repeat the calculation

Use Python 3.13 with the project's dependencies and orjson, from the repository root. Commands refer to the retained local snapshot. The HTML report works without it.

1. The raw results are in data/replay/batch/doc150, separate from live data. Each complete session has run.json, started.json, engine.json, depth.jsonl, gates.jsonl and its own paper output. The batch copies Doc 149’s history seed and uses only prior dates for historical ranges, levels, day history and clock norms. The current noise profile is keyed to the session date. All three changes and combinations are fixed in the frozen code. An early startup assertion originally compared descriptive labels as well as the rules. No trades from that startup are used.
2. Only if a date is missing and no other driver is active, use `py -3.13 research/audits/doc150/batch.py --go`. The driver skips complete dates. An interrupted session gets a new directory. Keep the original frozen.json and code copy for comparisons. To test other code, create a separate study directory instead of mixing snapshots.
3. `py -3.13 research/audits/doc150/bookcheck.py` re-reads raw recorded packets to reconstruct the depth timestamps, verify five-level snapshots and flag early ends. It can also follow the batch with `--follow`. Once done, regenerate the report so the final session’s depth check is included.
4. `py -3.13 research/audits/doc150/report.py` creates the daily CSVs, paired comparisons, detailed interactive HTML and Markdown. The summary in decision.md interprets this particular run only. Source detection and tick processing happen in the full engine. Cost scenarios are chronological revaluations of the engine's fills.
5. `py -3.13 research/audits/doc150/verify.py` checks frozen file hashes, previous replay inputs, packet counts, contract and source identity, holding order, trade amounts, maximum affordable whole lots, charges and balances with separate decimal calculations. It checks the previous Summit ledger on every date. The output includes hashes for the code, report viewer and CSVs.
6. The focused tests can be run with `py -3.13 -m pytest -q tests/test_summit_policy_20dec.py tests/test_summit_16dec.py tests/test_summit_engine_16dec.py tests/test_summit_fixes_17dec.py` in an isolated test data directory.

## Files and conventions

- **comparison.csv** has one row per tape. Summit and Combined each have gross, net, profitable and losing trade amounts, charges, peak booked profit and giveback. Positive deltas favor Combined. The remaining six feature combinations have individual net columns. The first differing order is compared by sequence and can reflect all later changes in account occupancy.
- **daily.csv** contains all eight account ledgers by date. **trades.csv** contains individual contract fills, reasons, signal source, exit plan, prices, quantities and cost scenarios. **conductor** means the unchanged Summit. **trial_clock_plan_pressure** means the complete proposal.
- **gate_readings.csv** records each Apex filter check, even if the account is occupied or later refuses it. **management.csv** records actual management and conditional exit events. **decisions.csv** contains refused and displaced entries.
- **summary.csv** and **paired.csv** contain comparisons. **baseline_check.csv** compares this run’s original Summit to the earlier replay. **runs.csv**, **unpriced.csv** and **depth.csv** retain incomplete file and pricing evidence. **verification.json** records independent verification totals. An empty price is unknown. A zero is a measured zero. INR totals use independently reset days, with compounding inside each day only.
- **entry_pairs.csv** joins each comparison with Summit by tape, contract and exact engine entry time. A delayed entry appears as one missing trade and one added trade. **impact.csv** reconciles each daily difference to additions, omissions, changed exits and changes in later lot counts. The changed-exit category includes any quantity change on that order. The later lot-count category requires matching entry and exit fills and times.
- **contributions.csv** averages each feature's incremental daily net over the six orders of adding the three features. **outcomes.csv** checks big winners, losses, holding times and giveback. The base unit of performance evidence is the market session. Replicated trades across the eight accounts are not independent observations.
