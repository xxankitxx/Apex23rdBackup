# 202 | Why AVWAP was pending 831 times

**26 December 2026 • Dashboard, evidence recorder and release verification**

## Verdict

The concentration is real. The grade measures the balance of six sources. Confirmation requires one particular pattern on the selected contract and its mirrored partner in the right chronological order. They often diverge. There are also specific defects in line selection, numerical precision and how the observer explains failure. The data cannot establish how many historical flags these defects changed.

This investigation used only two existing evidence journals, code inspection, controlled unit cases and browser fixtures. It ran before any newly authorised engine studies. No reconstruction from market ticks, trade simulation, entry policy change, quantity change or adjustment of grade thresholds was used to get these counts.

## What the denominator means

[Complete counts and input hashes](202_evidence/counts.json) • [Independent checks and classification](202_evidence/verify.cjs.txt)

45,919 published records contain 76,258 side readings. Applying the Doc 201 rubric to the recorded six weighted inputs yields 30,906 numerical readings, including 566 Well supported and 267 Poorly supported. Together these 833 observations cover 726 publications. Several publications can reflect one closed candle. A Poorly supported grade can correctly warn of danger without producing a buy setup.

| IST day | Directional grades | Pending | Well pending | Poor pending | Flag cleared |
|---|---:|---:|---:|---:|---:|
| 23 Dec | 285 | 283 | 219 | 64 | 2 |
| 24 Dec | 548 | 548 | 345 | 203 | 0 |
| Total | 833 | 831 | 564 | 267 | 2 |

Across **all** 68,076 flat readings, both sides always had the same pending flag. It cleared on 419 publications, producing 419 readings on the aligned side and 419 on the opposite side. Direction here is inferred from the recorded AVWAP points. The existing alignment test requires both the option sum and futures to have the sequence sign, so their sum must have it too. All 78 resolved sampled primary votes agreed with that identity. No held flag cleared in 8,182 readings, including 5,370 with a numerical score.

The two clearances in the 833 were the **same 25,400 put** on 23 Dec at **12:06:51 and 12:06:52 IST**, lines 10382–10383. The put contributions were +11.75 and +12.00. The call and put flags both cleared. The surrounding 12:06:50 and 12:06:55 records show the call's sequence at −1 and both wider inputs negative for the call. This supports one put setup observed twice. Neither second has its own stage record.

## Why it waited

The old worker wrote detailed votes on held seconds and every fifth second while flat, only for the primary contract. The 6,080 sampled flat votes with a selected contract all describe calls. All 139 signed sequences in the sampled primary records were reverse readings on 25,400 CE. Counting only forward chart badges would miss every one of these put patterns. Of the 831, **275 have exact same-side detail**, including all 206 held readings. Another 55 have only the other side's vote and 501 have no vote detail.

| First unmet chart condition in exact same-side evidence | Held | Flat primary | Total |
|---|---:|---:|---:|
| Opposing 15m complete, still waiting for later 5m bounce | 145 | 25 | 170 |
| Need a whole 15m candle below prior AVWAP | 25 | 36 | 61 |
| A below-line run was building toward a clock close | 35 | 7 | 42 |
| Both premiums under prior lines, directional test withheld | 1 | 1 | 2 |
| Total | 206 | 69 | 275 |

- The 275 exact readings occupy 92 distinct day, contract and closed-minute combinations. The 170 waiting for a bounce represent just 13 day, contract and opposing-candle-close combinations. **130 of 145** held waits for a bounce came from the 25,450 put on 24 Dec, around the 10:00 and 10:15 closes.
- 42 of 170 were too early even for the first eligible 5m close. We calculated the earliest full 15m interval inside the recorded continuous run, allowing for an earlier qualifying candle. Nine of the 831 were before the earliest possible 09:36 completion. These are separate timing checks and should not be added.
- 33 of 170 also reported an invalid rolling attempt. Example at 10:00:23 on 24 Dec, line 2739, the 09:45–10:00 opposing candle was complete, yet the detail mentioned failed follow-through after 09:59. That attempt preceded the required close. Its failure tells us nothing about a later eligible 5m candle.
- 269 of 275 had all eight contracts, futures and a tested zero sequence. Three others had eight and futures with an unresolved test, two lacked futures and one saw seven contracts. No exact case reported a basket conflict or a hole. This does not certify every market tick or every individual anchor. On 26 readings another pair registered a pattern. Borrowing that pattern for the selected option would be wrong.
- All 831 had some AVWAP coverage, 690 with the full 15-point capacity. Capacity includes tested neutral evidence. It cannot establish a bounce. In the 556 without same-side reasons, 203 unsampled primary rows are bracketed by matching same-minute evidence five rows apart (122 need 15m, 32 forming, 46 need 5m, three both below). Those hints stay outside the direct counts. There is no honest exact 831-way attribution.

## What changed

1. [Minute producer](../apex/option_swings.py) retains a second reference if the same grid candle independently bounced on both permitted lines, followed through on both and held both. The consumer can now use the second line if the premium has left the preferred one. It cannot mix the two tests or substitute a rolling candle. A one-minute price change without traded volume fails. Strict comparisons treat floating point equality as equality.
2. [Anchor source](../apex/dashboard_anchors.py) supplies the unrounded calculated AVWAP at a displayed price tie. [Selection](../apex/static/insight-levels.js) accepts it only within the display rounding bound. This preserves actual strict inequalities at the input precision. Exchange averages themselves have limited precision.
3. The previous-session 09:15 line, complete opposing 15m on the session grid, subsequent 5m starting above, touching and reclaiming an allowed line with a higher close and volume, the very next 1m staying above and closing higher, continued holds, current prices and futures/basket alignment remain required. Five-minute validity, session times, one vote per pair and the eight-option universe are unchanged. Candles are sampled once a second, with at least 45 looks per minute and the existing interruption rules. Intrasecond wicks can escape observation.
4. [Model](../apex/static/insight-model.js) and [LIVE panel](../apex/static/insights.js) identify the exact pair and stage. They distinguish availability, pending chart, invalid follow, alignment, selected confirmation and reverse confirmation. A rolling failure no longer hides a valid 15m while waiting for the next grid bounce. The [comparison calculator](../apex/static/insight-research.js) requires the selected side's approval when signed evidence exists. The engine does not consume these dashboard labels.
5. [Journal](../apex/session_evidence.cjs) records proof.avwap on each saved reading and otherProof.avwap on the flat other side independently of detailed vote cadence. Inspect state, qualified, seq, through, closed15, prior15, bounce, ref, follow, held, reverse fields, miss5/miss1, looks, fut and basket. A missing input remains explicitly unavailable. The original pending flag remains compatible with previous journals. Use qualified for this side, not the inverse of pending.

## Verification and limits

All 32 isolated test groups passed, including 107 Python tests. [Producer cases](../tests/test_avwap202.py), [chart and copy cases](../tests/ideas184_levels.cjs) and [observer test](../tests/observer187.cjs) cover dual references, equality, absent volume, stale or unavailable data, opposite signs, ordered clocks and both flat legs between detailed samples. Legacy observer fields still compare byte for byte after accounting for the declared new fields. Browser checks passed at 1440, 1024, 768 and 390 pixels including a closed-session mobile check. [Illustrative desktop](202_evidence/layout-1440.png) • [Illustrative mobile](202_evidence/layout-390.png). Browser fixtures are artificial, never marketed as observations.

With the original evidence files present, run `node docs/202_evidence/verify.cjs.txt` at the project root. It checks file hashes, independent grade math, six contributions, flags and equality to the Doc 201 aggregate results except the edited script hash. Saved factors cannot measure how many new chart confirmations the corrected producer would have found. That requires forward observations or a separately validated source of the original anchor samples. There is no claim of profit improvement, live latency parity or tick completeness.

The Windows package passed offline setup and check in an isolated clone. Loading the shipped assets found 50 stocks, nine paper accounts, both Summit model inputs, forecast state, five prior ranges and 85 / 93 option anchor records for 24 / 23 Dec. The optional trained Forecast Lab layer stays off as previously configured. Local Breeze credentials and a new daily session are needed on the destination. A real broker login and live data remain untested on a second computer.
