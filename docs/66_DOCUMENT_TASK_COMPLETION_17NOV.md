> Superseded for outstanding implementation status by [doc68](68_BACKLOG_IMPLEMENTATION_17NOV.md), 17 November evening. The backlog below records the earlier state.

# Documentation task reconciliation — 17 November 2026

The audit indexed all 130 documentation files present at its start, including nested research reports (183 status markers). The inventory is `data/research/document_tasks_17nov/inventory.json`; these are search candidates, not 183 independently outstanding tasks. Historical findings and rejected experiments must not be activated merely because an old report says “not built”.

## Completed in this pass

1. **Doc65 sealed verdict:** all six runs finished. Candidate daily percentage returns sum to 90.5, main-only 95.3, previous pool 119.3. Candidate wins two day comparisons and loses four. The plain-leader alternative also fails (115.2 versus 119.4 in its twin comparison). These sums are neither compounded returns nor evidence of future profitability. Enforced the document's predeclared rejection: dated activation decisions retain the prior pool from 17 November. The proposal remains observable as `conductor_candidate`. This restores pool membership, not every historical engine behavior; the newer engine's common admission and execution code still applies.
2. Preserved the tested pool in `data/research/16nov/main/pool_tested_16nov.json`. Both judging scripts now use it, so subsequent pool changes cannot silently rewrite the experiment. Verdicts are in `verdict_17nov.txt` and `verdict_2c_17nov.txt` in the same directory. The rejected candidate's ten-session activation brake is explicitly marked not started.
3. **Doc53 nightly recovery:** collected and processed 12, 13 and 16 November chronologically. Fixed reprice/straddle commands to use `--days` and separate dated outputs. Failed ancillary steps persist for automatic retry even when the learning ledger already considers that day processed. Latest recovery completed with outcome `ok`, no missed days and no pending failures. An executed parity report is not a passing parity verdict: measured label differences still exist.
4. Updated the existing Windows nightly task: catch up after wake, permit battery operation, six-hour limit, ignore duplicate instances. Its existing trigger/action were retained.
5. Ran the documented historical ledger backfill: 44 walk rows written, preserving non-walk records and existing live daily summaries.
6. Repaired `train.py final` to publish through the verified atomic model writer and archive. A failed model write preserves the installed model.
7. Added first pre-open loaded-state snapshots for future nightly parity. Existing snapshots are preserved; a midday startup does not fabricate a morning state. This cannot reconstruct missing snapshots for past sessions.
8. Added detailed account commentary to the voice card, plus a forecast-panel link to it. It explains waiting, objections, pending fills, ownership, holding duration and exit conditions from actual account state. Stale/off states are explicit. This is explanatory text, not a new trading signal or profit prediction.

## Verification

Seventy focused Python tests passed. Seven JavaScript voice fixtures and stand-banner checks passed. The full suite produced 823 passed, 8 skipped, 4 expected failures, and three failures: two hardcoded registry counts needed the added shadow account; the third was a 41 ms observer timing failure under load. Registry counts were updated; the affected tests are rerun separately, with output in `tests_completion_retry_17nov.log`. Full-run output is `tests_completion_17nov.log`. No visual browser sign-off is claimed.

## Work that is genuinely still open

This is not a declaration that every historical proposal is implemented. Doc65's `ch_break` engine-gap repair and performance qualification remain open; the research port is not activated. Same-contract takeover churn and sale-before-new-fill sequencing remain open in the candidate machinery. The rejected candidate is not promoted to avoid these problems. Duplicate shadow-book consolidation and feature-admission quality restrictions also remain open.

Docs51/53's optional nightly hazard and seven-test-standard scripts are absent; the runner reports them skipped. Volatility calibration changes, matched exit models and new data-driven entry families require their own target definitions, parity checks and forward evidence. Current code and old replays cannot supply future sessions. Doc63 remains the detailed research/design handoff; its proposed models are not completed by this operational repair pass.

The prior pool is not newly proven profitable by rejecting its challenger. The six sealed sessions are all normal days, have limited independence from earlier research, and do not settle expiry-day performance. More trades from the failed candidate did not improve the acceptance score. Preserve this negative result when designing the next experiment.

Final affected-suite rerun: **33 passed, 1 expected failure**. The observer timing failure did not reproduce.
