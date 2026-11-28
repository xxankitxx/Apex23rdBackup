> Superseded for outstanding implementation status by [doc68](68_BACKLOG_IMPLEMENTATION_17NOV.md), 17 November evening. The backlog below records the earlier state.

# Evening implementation work — 17 November

The 17 November nightly completed at 16:34:42 IST with no pending failed steps or missed days. The pre-open snapshot exists. Thus yesterday's runner and snapshot changes have now executed during a real session, beyond their unit tests. Optional absent scripts remain skips, not successful implementations.

## Breakout port repair

Added `apex/engine/council/ch_break.py` from the preserved research port. Removed the unused expiry-date calculation that could raise before returning a held trade's exit. Added an independent `LiveDay.fwd_fresh` mask without altering the existing forward-filled price array used by established strategies. Skipped seconds, stale forward observations and blackouts are not fresh observations. The breakout's variance gate is unavailable for 960 seconds after a detected gap. A harness without an explicit freshness mask cannot authorize this entry.

Tests demonstrate the original failure condition: a finite smoothed price through a feed gap cannot bypass the gate, and the full recovery interval is required. Missing expiry does not break initialization; missing freshness information fails closed. The targeted completion, doc65 and breakout suites passed: **55 tests in 17.27 seconds**.

The port is deliberately not registered in config or admitted to a pool. Its old discovery returns do not apply automatically to the repaired freshness policy. Engine replay, performance qualification and forward observation remain necessary. The live pool is unchanged by this evening's edits.

## Remaining implementation backlog

This pass does not complete all of doc66. Takeover fill sequencing and same-contract churn, duplicate-book consolidation, feature-quality admission, and the missing nightly hazard/standard modules remain unfinished. Do not describe them as complete or interpret the successful nightly outcome as proof those absent modules ran.
