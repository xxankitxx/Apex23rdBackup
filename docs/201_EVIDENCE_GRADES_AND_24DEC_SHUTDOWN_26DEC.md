# 201 · Evidence grades, the 24 December shutdown and new laptop verification

**26 December 2026 · ApexOptions · No market replays**

[Verification totals](201_evidence/grades.json) · [Clock measurements](201_evidence/clock.json) · [Windows event identifiers](201_evidence/power.json) · [Test results](201_evidence/checks.json) · [Previous baseline](200_SAVED_GRADES_AND_DAILY_EXTREMES_26DEC.md)

## What changed for the trader

The **Evidence** tile now grades the six measured factors for the selected call or put. The chart setup and full-size exit each have their own answer. In the detail, the original strict check remains separately labelled. Pending confirmation stays visible even when the evidence is strong. Entry, fill, decision and close records carry their own grade version. A later outcome cannot rewrite them.

[Desktop illustration](201_evidence/layout-1440.png) · [Phone illustration](201_evidence/layout-390.png). These two pictures use controlled component fixtures. Only the tables below use real saved journal readings.

| Date | Readings | Well supported | Poorly supported | Mixed | Insufficient evidence |
|---|---:|---:|---:|---:|---:|
| 23 December | 43,359 | 221 | 64 | 12,915 | 30,159 |
| 24 December | 32,899 | 345 | 203 | 17,158 | 15,193 |
| **Total** | **76,258** | **566** | **267** | **30,073** | **45,352** |
| Flat subset | 68,076 | 380 | 247 | 24,909 | 42,540 |
| Held subset | 8,182 | 186 | 20 | 5,164 | 2,812 |

The original rule still yields zero in each strong category. All 833 new directional grades came from previously Mixed readings. The 45,352 insufficient readings stayed insufficient. The opportunity count cannot be inferred from the badge count. A journal entry may contain two options and many adjacent observations can describe the same trade.

**831 of 833 still had AVWAP pending.** The other two had the pending flag cleared. The old data do not prove that the exact setup agreed with the option or that either was a valid purchase. All 206 strong held readings were pending. These were observations on eight trades. A single held trade accounted for 130 of 186 favourable held readings. Neither a hit rate nor improved returns can be inferred.

## A different decision rule with an unchanged strict benchmark

[Scorer and grade explanation](../apex/static/insight-model.js) · [Panel](../apex/static/insights.js) · [Stored proofs](../apex/session_evidence.cjs) · [Snapshot validation](../apex/static/session-panel.js) · [Unchanged research eligibility](../apex/static/insight-research.js)

The former rule asks whether a fixed absolute score survives deductions and all setup gates. It could not discriminate these readings. Version 2 asks whether the six factor totals agree and remain directional if their main source disappears or missing evidence opposes them. It is an evidence label, never an order. **35% of a stress-test denominator is a different quantity from 35 absolute points.** The latter still applies to the original check and research selector. Raw points, total score, thresholds for TAKE/HOLD and order logic have not changed.

1. Keep the existing eligibility test. At least 75 of 100 covered points, verified essential inputs and a recorded queue factor are mandatory. A verified top quote does not guarantee a full-size exit.
2. Let x be the six signed contributions after quality and budget weighting. S is their sum, G the sum of their absolute values. The winning side of those six net votes must exceed the opposing side by **more than three to one**. A tie fails. Disagreement inside a factor has already reduced its signed vote. The original check still considers internal overlap separately. The new label describes agreement between factor totals.
3. Correlated-source test. Combine AVWAP and S/R as chart evidence, OI and seller pressure as positioning evidence, with stocks and queue separate. In the direction of S, find the largest aligned group total H. Removing that entire group must leave at least 35% of the original directional weight. The margin is (|S| − H) / max(30, G).
4. Missing-evidence test. Give every unmeasured non-structure point to the other side. S/R reserves half its 15 points for each side. If g is the unmeasured structure allocation and p its observed signed contribution, its maximum additional opposition is min(g, 7.5 − max(0, −sign(S) × p)). Add that to the other unknown points to obtain U. The margin (|S| − U) / max(30, G + U) must also reach 35%. No fine-grained side allocation from the future is required. The live direction interval can be tighter than this conservative grading envelope.
5. Both tests use a denominator floor of 30, the largest single source budget. This prevents several tiny unanimous votes from receiving a strong grade. The stresses are separate, so passing both gives no guarantee against simultaneous failures. Correlations can also cross groups.
6. Grade positive survivors Well supported, negative survivors Poorly supported and other eligible rows Mixed. The existing strict benchmark remains in strictGrade. The setup, counter signal and exit depth are shown separately. The grouping and stress scales are design choices, not empirically calibrated probabilities. They were specified before computing these counts and were not adjusted to produce a desired frequency.

### Two observed examples

| 23 Dec IST | Observer line | Held option | Net | Without largest group | Worst missing evidence | Grade |
|---|---:|---|---:|---:|---:|---|
| 09:34:42.412 | 1,202 | Call | −23.17 | 39.62% | 36.45% | Poorly supported |
| 09:43:12.431 | 1,718 | Call | +25.52 | 53.44% | 46.46% | Well supported |

The leading group was queue in both examples. The readings were taken after purchase. They cannot be used to claim the system could have anticipated those changes at entry.

## Why S/R disappeared on 24 December

**The battery caused the shutdown.** The laptop's System log records the following local times. AC was offline at the critical event. The critical battery policy field was 2. This is a policy setting, not a measured battery percentage.

| IST | Evidence |
|---|---|
| 11:16:34.376 | Kernel-Power 105 reported AC offline |
| 12:33:26.469 | Last measurable S/R publication |
| 12:33:26.803 | Kernel-Power 524 reported Critical Battery Trigger Met |
| 12:33:28.479 | Last recorded Nifty spot packet in the first file |
| 12:33:35.125 | User32 1074 recorded a power-off request |
| 12:33:42.112 | Kernel-General 13 recorded shutdown |
| 12:49:01.000 | Kernel-General 12 recorded Windows starting |
| 12:50:28 | Supervisor logged the application restart |
| 12:50:33.468 | First recorded spot packet after restart |
| 14:48:05.994 to 14:50:31.678 | Additional 145.684-second gap in recorded spot packets |

**Why reporting did not resume.** I looked up stored timestamps without feeding prices into the engine. Before shutdown, the median spot receipt time minus exchange stamp was +0.6408 seconds. After restart it was −1.3429 seconds, a shift of 1.9837 seconds. Of 76,144 afternoon spot packets 76,130 had exchange stamps ahead of local receipt. For futures it was 6,785 of 9,645. The timing shift strongly supports a slow local clock after boot. These stamps alone cannot separate exact clock offset from transport delay and exchange timestamp resolution.

After restart and before 15:00, 5,529 saved publications were paused, 1,086 lacked fresh prices and 1,201 were waiting for a confirmed retest. **Zero** produced a measurable level score. The older records cannot assign a unique cause to each pause. Fresh prices alone cannot recreate a barrier that has not survived a retest. The power gap interrupted observation history, and timestamp rejection and later feed loss interfered with rebuilding it. No retrospective high or low was invented.

The installed code already includes a wider local clock check, limited receipt-based handling of slightly ahead futures stamps and the level-history repair. See [futures freshness](../apex/static/insight-levels.js), [anchor times](../apex/dashboard_anchors.py) and [trade age](../apex/engine/dashboard_evidence.py). The raw trade-age check still withholds prices it cannot time safely. This pass adds a clock warning, a paused or stalled record notice by the daily extrema and quote timing fields in the journal. No Windows clock or power policy was changed. A power loss still stops collection. It remains unproven what the corrected tracker would have measured in that missing period.

## Verification and transfer

- The [static calculator](201_evidence/verify.cjs.txt) checks both original input hashes and invokes the installed pure scorer once per saved reading. A second implementation uses the journal's stored point columns and explicitly removes each of the four groups. It agreed on every row. The legacy calculator was updated to read strictGrade where present. Its statistics still match Doc 200. The old readings lack certain chart-history fields. This verifies grading of the recorded inputs, not newly generated indicators.
- [Clock check](201_evidence/clock.py.txt) reads timestamps only. On the interrupted first file it reports the incomplete gzip tail. The raw archives remain local. Both checks require the original local files. The new laptop does not need them for normal startup.
- The isolated regression run passed 26 JavaScript groups and a Python group of 60 tests. The browser check passed 1440, 1024, 768 and 390 pixel layouts and a closed-session mobile view. It checks a pending chart beside a strong reading, the original comparison, the skew notice and its clearance.
- A new clone installed in a fresh Windows Python 3.13 virtual environment. The selected setup uses Node.js 20+ for the session observer. I verified nine configured paper accounts, 50 stock symbols, saved Forecast Lab state, both probability tables, five prior Summit ranges and the last two AVWAP sessions. The optional trained Forecast Lab layer is disabled in the supplied settings. Explicitly opening that inactive artifact warns that it was saved under scikit-learn 1.9.1 while setup installs 1.10.0. The active path uses the saved state without that artifact.
- Local credentials, broker connectivity and future-session data cannot be certified offline. A new laptop needs Windows, Python 3.13 x64 with the py launcher, Node.js 20+ on PATH, Internet and its own Breeze login. Follow the repository README. Keep mains power connected and Windows time synchronized. No historical replay, order, deployment or trading-policy change was made.
