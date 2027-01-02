# 273 · Monday evidence repairs and verification

**2 January 2027 IST** · Follow-up to [Claude's audit](271_HANDOVER_TO_CHATGPT_02JAN.md) and [the handover](272_CHATGPT_CONTINUE_PROMPT_02JAN.md). Operating parent `359cefda`. Public snapshot parent `86776924`. The two branches have separate histories.

## 1. Losses come first

**13 losses in 26 closed paper trades.** I independently summed the booked `net_rs` of the six daily conductor exit journals using decimal arithmetic. Each day's losses, trade count and net agree with its sealed Evolution review. No tick tape or simulated substitution was involved.

| Day | Losses | Trades | Net after recorded costs | Full sweep on both legs |
| --- | ---: | ---: | ---: | ---: |
| 24 Dec | 2 | 4 | ₹18,631.08 | 1 |
| 28 Dec | 2 | 4 | ₹13,870.18 | 0 |
| 29 Dec | 0 | 2 | ₹35,958.18 | 1 |
| 30 Dec | 2 | 5 | ₹3,220.05 | 0 |
| 31 Dec | 6 | 8 | −₹40,058.46 | 3 |
| 1 Jan | 1 | 3 | ₹20,674.81 | 1 |
| **Total** | **13** | **26** | **₹52,295.84** | **6** |

The largest three net wins were ₹22,998.89, ₹21,046.55 and ₹20,810.44. Subtracting them leaves **−₹12,560.04**. This measures concentration. Actually removing any trade could change available cash and lot counts later. Twenty trades lack a sweep on both legs, so the recorded net remains a paper estimate. The much longer historical claim in Doc 271 was outside this check.

**Changes to live account decisions or orders — none.** Pullback first, Opening range second, all-in lots, starting capital, windows, entry rules, stops, other exits and routing are unchanged. The trading files match the operating parent. Against `19acc0ff` the older `apex/conductor/rounds.py` difference flagged by Claude remains. This pass did not touch it. No signal from these changes gets promoted automatically.

**What may change in research.** A delayed account can afford a smaller whole lot at a rounding boundary. The observer can suppress duplicates, resume a ledger, cancel interrupted proposals and quarantine unresolved money. Valid dates, leg evidence, cohort closure, statistical decisions and future experimental variants can change. The LIVE display can retain an unchanged visible amount for its original lifetime. None of these changes proves a higher return, lower live latency or receipt of every tick.

## 2. The owner's five decisions

| Decision | Implemented policy and check |
| --- | --- |
| A and A0 | Retain net **and** harm screens against both the official ledger A and equally delayed observer A0. A delayed miss of a large A winner can still fail every alternative. This was an intentional retention. See `challenge254.py:454,613,692–716` and the two-reference tests in `test_challenge254.py`. |
| Eight dates | Keep eight separate dates with differing verified full-depth value. B, C and D each show both reference counts and descriptive pace in the Evolution trial view. Pace equals observed differing dates × 20 ÷ completed scheduled dates. Missed dates remain in the denominator. Before usable observations the view says pending. No probability, P&L, sign or rank is implied. After release it reports actuals. See `challenge254.py:880–899,983–998`, `static/evolution.js:248`. |
| Interruptions | The 30-signal study skips the affected session. Earlier valid enrolments survive. The gap into the close still counts. Later gaps qualify for exemption only after a healthy auction transition and finalized work. Reopened work revokes the exemption. Unknown remains unknown. Conflicting identity, capital or rule evidence still blocks mixing studies. |
| Missing prices | First 30 means first 30 qualifying signals on admitted dates, regardless of price success. A full incomplete cohort is inconclusive. No replacement. The study separates missing pairs and priced overlaps. The two nightly leads separately distinguish missing prices and uncertain cohort membership. |
| Multiple books | Apply a one-sided paired sign-flip test to daily net differences and multiply its percentage by all ten registered experiments, capped at 100%. Require adjusted ≤5% in discovery and again on separate confirmation dates. No automatic deployment. |

### What the luck check means

In `apex/conductor/evolution_learning.py:365–445`, each observation is a matched day, never a fill. Eight changed days are still required. Reuse of discovery dates, duplicate dates, missing dates or future dates cannot earn confirmation. Release-only results include the adjusted figure. A sealed view exposes no interim p-value. Earlier requirements on verified sources, positive net even without the best day, losses, runners and drawdown continue to apply.

With seven differences of +₹10 and one of −₹1, the former screen advanced the candidate. Two of the 256 equally likely sign combinations are at least as favourable under the reference model. The raw 0.78125% becomes 7.8125%, so it fails. Eight +₹10 differences produce 3.90625% after adjustment. The tests cover both stages. The 5% limit and Bonferroni choice are implementation decisions. The test assumes independent, sign-symmetric daily differences under the null. It covers ten books in one block. Repeated future blocks, adaptive choices and serial dependence prevent any lifetime false-positive guarantee. The result is not a probability of making money.

## 3. Findings and evidence

Line references are to this revision. Python application files below are under `apex/conductor` unless specified. Browser and worker modules are under `apex/static`. Tests are under `tests`.

### 1 · Resume Evolution without inventing fills — reproduced

Before repair, the worker stopped updating an unfinished journal. `resume273.cjs` failed at the first expected resume. The previous handoff test was also enforcing an unchanged byte count after any restart. It now checks the entire previous byte prefix, an explicit resumption and zero duplicate starts, buys, signals or sales.

- `apex/session_evidence.cjs:529–611` attaches a bounded recovery record to the final row of an existing nonterminal event batch. It uses the existing append. It creates no extra periodic writes. The digest binds day, method, gateway build, settings, previous plan input and tail contents. This detects accidental inconsistency. A party able to rewrite code and evidence can recompute a digest.
- `learning254.js:154–212` carries identifiers, cooldowns, counters and branch state. On restart, unfinished short observations become explicitly unknown with no manufactured marks. Previously complete outcomes remain in the journal. Pending extended horizons stop. The worker restarts its price history instead of interpolating the lost path.
- `accounts254.js:517–549` restores cash and the high-water balance. An unfilled order becomes a miss. Any account holding a position is marked invalid for the day so its cash cannot be spent twice. Other usable accounts can continue. No artificial sale releases a holding.
- `evolution_learning.py:177–315,664–672` reconciles sequence, times, counts and outstanding identities. It rejects missing unknown rows, later fabricated horizons or returns, and bad intervals. The close displays the prior and next observation times in IST, length and affected counts. A newer matching observer snapshot can narrow the span. Otherwise it begins at the last durable event and can overstate downtime. Counters between that event and a crash may be lost. The interrupted Evolution day earns no clean credit.
- Seven worker cases cover gains, losses, unfilled orders, open holdings, torn tails, altered sequence and different build. The gain case restarts twice. The reader test checks the 10:00:04–10:00:09 gap and forged metadata. The worker will leave a finished file, an incompatible legacy tail or an unverifiable journal alone. A checkpoint beyond the 64 KiB tail bound is omitted with a warning to preserve earned receipts. Recovery then requires another valid batch. These are deliberate limits.

### 2 · Freeze rules only after coverage — reproduced

A rejected first date was setting the baseline and blocking later eligible dates. Six initial cases failed across the baseline and sealed-gap tests. `evolution_round.py:433–484` checks the lead first. `challenge254.py:789–881` does the analogous check on the funded trial, which requires both A and A0. A missing date consumes its slot. A valid later day begins comparison. Drift after freezing still blocks a result. An invalid lead cannot authorize a rebaseline. Confirmation stays bound to the registered version. See `test_round253.py:63,94,119` and `test_challenge254.py:551,574`. In the requested A-gap then B case, 19 B sessions remain eligible. No historical seal was edited.

### 3 · One move across strikes — reproduced

Four neighbouring calls five seconds apart counted as four. The Python reader also accepted the duplicate. `learning254.js:506,531` and `evolution_learning.py:246–250` use expiry plus CE/PE for the 180-second wait on eligible idle opportunities. Opposite sides and different expiries remain independent. Refusal diagnostics do not consume the wait. `learning254.cjs:147–162` tests the four calls, a put, 179.9 seconds and the exact 180-second boundary. `test_recovery273.py:46` changes only the expiry to prove the distinction.

### 4 · Fixed cohort with no price — reproduced

The expiry and high-VIX leads used a priced-only count to decide whether to finish. Two new examples failed. `research/box1jan/count_leads.py:150–195` now freezes membership first. If 29 of 30 qualifying trades price, the result is inconclusive with one missing. A low-VIX comparator does not consume a high-VIX slot. An unclassifiable earlier VIX prevents proving which 30 came first. A later winner cannot patch the sample. See `test_count_leads_1jan.py:107,122`. These leads are one-second top-of-book estimates with a fixed allowance. They cannot demonstrate all-in fills.

The independent entry study at `evolution_studies.py:298–317` additionally names missing versus overlapping pairs. The new 27-complete, two-missing, one-overlap case previously lacked the missing count. `test_recovery273.py:105` checks the distinction.

### 5 · Snapshot ownership on other file providers — reproduced in adapters

The unsupported-stat and type-mismatch fixtures failed in 8 of 15 cases before repair. `apex/session_evidence.cjs:13–66` retries known unsupported metadata options, compares exact integers and checks birth time, links and size. It refuses imprecise, missing or changed ownership. It does not overwrite an unverifiable file. All 15 `snapshot273.cjs` cases passed, alongside 14 atomic and 13 I/O checks. No native failure on a second PC was demonstrated.

### 6 · Direct 5 Hz and live delays — open

I ran no additional speed comparisons. The sequential versus simultaneous results in Doc 271 leave causality unresolved. In particular, a pooled sequential P99 increasing from 12.06 to 19.08 ms does not establish whether the host, competing work or the new code caused the change. The following numbers come from existing summary lines in `data/evidence/worker.log`, on the older 1 January build. I parsed counts and durations, without reconstructing any market state.

| 1 January window selection, IST | Publications | ≥20 ms | ≥40 ms | ≥200 ms | Peak |
| --- | ---: | ---: | ---: | ---: | ---: |
| All 31 windows, 08:19:08–15:50:06 | 48,995 | 77.23% | 58.91% | 6.71% | 4,869 ms |
| 26 windows ending during 09:15–15:45 | 42,069 | 87.32% | 66.48% | 7.49% | 4,869 ms |
| 25 windows wholly inside 09:15–15:45 | 40,292 | 90.74% | 69.27% | 7.82% | 4,869 ms |
| 24 windows wholly inside 09:15–15:30 | 38,713 | 90.50% | 68.68% | 7.40% | 4,869 ms |

The audit's rounded **66.5% and 7.5%** reproduce using the second row. That selection covers approximately 09:04:08–15:34:08. Its first window includes pre-open time. Summary buckets cannot support exact tick-by-tick session boundaries. For Monday report window counts, inclusive thresholds, numerators, total publications and clock limits. Keep restart counts and missing summaries separate. The recorder's publication delay cannot establish exchange packet loss.

### 7 · LAST BID flicker — reproduced

The new case in `sale_line_25dec.cjs:105` failed before the patch. `insight-research.js:1670–1695` keeps the 3-second fresh calculation limit. An unchanged repeat within the card lifetime can supply comparison fields only. `insight-model.js:861–875` requires an existing whole-quantity result, same bid, top size, average and depth timestamp and no intervening rejection. It does not update the original evidence time. The repeat alone cannot establish a sale, renew its age or revive a rejected estimate. All 11 cases passed. A changed or stale quote can still legitimately display a warning. This was a display fix.

### 8 · Whole-lot affordability — reproduced

₹13,061.97 is insufficient for 130 units costing ₹13,061.970281. Rounding before comparison led the observer to try the larger quantity and later refuse the order. `accounts254.js:94` uses the unrounded comparison. The generated case at `books269.cjs:84` now buys 65. The frozen control still expires unfunded. Both sides and three cadences exercise the boundary. The separate refusal matrix now uses an unambiguously unaffordable ₹5,000. It matched 2,808 steps and 1,110 ordered events including 270 buys, 54 legitimate misses and 48 delayed sales. No live sizing code changed.

### 9 · Comparisons without a control — reproduced, wider than reported

All seven tools failed the new missing-control requirement before correction. The original five plus `wire269.cjs` and `cache269.cjs` now require the frozen inputs. `tests/control273.py` reconstructs six files from a pinned Git parent and the existing reverse patch. `tests/control273.js` verifies source identities. Missing, current-tree and altered controls fail. `test_audit273.py:19–47` exercises both failure and verified comparison paths. `test_page_scripts.py:29–49` assigns these comparisons to that fixture and scans for Python-owned drivers once. The 182 directly launched scripts and one inventory test passed. The stand-alone observer lifecycle driver also ran separately because another test references its helper.

Both parents carry the same historical receipt tree. Reconstruction was also checked in an isolated local Git object store with the public mirror parent available and the operating parent absent. A shallow export lacking both parents cannot perform this historical verification. It must report missing controls.

### 10 · Raw timing integrity — reproduced by mutation

Before repair, a changed raw file reached later report processing without an inventory check. `research/audits/seal273.py:16–104` and [the separate inventory](evidence273/receipts269.json) bind 148 existing receipts to their earlier Git contents using SHA-256 with CRLF normalized to LF. The verifier checks inventory membership, paths and the manifest digest. `research/audits/verify269.py:420` checks it first. Tests reject mutation, extra or missing files and replacement manifests. This is retrospective integrity from the pinned parent forward. It cannot authenticate how a measurement was originally obtained.

No prior receipt or old expected source hash was rewritten. Full historical source verification still rejects the changed application sources. In particular `entry253.js` and `evidence_recorder.py` already differed at the handover parent. The separate receipt check should pass. These are distinct assertions.

### 11 · Incomplete method identity — reproduced

A worker-only edit previously failed to change the comparison fingerprint. `apex/session_evidence.cjs:778–788`, `evolution_learning.py:50–65` and `research/audits/supplement268.py:16` now include normalized worker source in the prospective method. The worker reads it once before consuming input. Tests at `test_audit273.py:104–145` compare actual worker output to Python, change line endings and then change only the worker. Frozen historical audits explicitly use the legacy formula. This change can invalidate a study block if deployed mid-block. Freeze the tested source for Monday.

### 12 · 10% fall estimate — open

The existing reliability test must remain meaningful. The affected band has 1,592 observations, roughly 31.7% forecast versus 27.5% observed, just beyond the 4 percentage-point gate. I did not change the probability model, the saved fit, the test or its tolerance. The next independent nightly fit must be identified by date before reporting any change. This is a displayed estimate, separate from the trading rules.

## 4. Close integrity and guardrails

The prior fixes remain present. `apex/evidence_recorder.py:345–349,420,541` keeps the 45-second startup allowance until accepted bytes exceed the 256 KiB pipe, then uses the 8-second limit. The short-limit and real delayed-child tests in `test_start_limit271.py` cover that transition. The changed observer launches were isolated tests. Neither a live gateway nor the trading engine was started or stopped.

The original healthy transition from CTS to the closing auction still finalizes the entry study. The new tests caught later outages being treated as two fresh breaks. `entry253.js:147–173`, `studies253.js:25–77` and `evolution_studies.py:283–293,322–397` check transition health, pending work, finalization and first subsequent gap times. `evolution.py:768–774` prevents an excluded day from becoming counted on a second close. Admission requires a clean, verified calibration session. The calibration day cannot retroactively enrol signals. A valid 20-session account window and the separate 30-signal study can progress at different rates.

The unmodified A and A0 tests still enforce both sets of harm and return gates. No threshold was lowered to make a candidate pass. Passing the ten-book check only advances a candidate to confirmation or owner review. It is possible that no book qualifies.

## 5. Verification record

**The final test inventory contains 3,072 unique cases across 249 modules.** Joining the full run and subsequent checks by exact test name leaves 3,067 ordinary passes, one expected failure that passed, three expected failures and **one ordinary failure**, the unchanged probability band in finding 12. No final case was unaccounted for or skipped. The 24 passing subtests are separate. See [the verification receipt](evidence273/verification.json) for the group counts, test inventory digest, source hashes and diagnostic totals.

This is a reconciliation across runs. The base pass ran in three disjoint groups while further checks were added. An independent `pytest --collect-only -q tests` on the final inventory found 3,072 names. The JUnit reports from the groups and reruns contained exactly those names. Repeated tests count once at their latest result. The application source was unchanged during the final focused runs.

| Group | Ports | Result |
| --- | --- | --- |
| Page scripts and inventory | 51810 | 183 passed, including browser drivers |
| Python A–L | 51811 | 1,381 passed, 2 expected failures, 24 passing subtests |
| Python M–Z excluding the page driver | 51812 | 1,492 passed, 2 failed, 8 skipped, 1 expected failure and 1 unexpected pass in the first run |
| Final recovery, audit, learning, study, startup and page inventory checks | 51818 | 118 passed |
| November-before-October order and related tests | 51823 | 44 passed |
| In-process gateway suite with its optional client | 51830 and 51831 | 9 of 9 passed on each run |
| Final inventory | 51824 | Zero missing or additional names in the combined reports |

Two extra issues emerged while verifying the folder.

1. `test_plan19.py:177–181` was selecting the last date in a chronological store while testing an earlier date. Its module passed alone. Running `test_owner.py::test_o8_no_verdict_before_30_trades_and_sigma_30` followed by the D-115 check reproduced the false failure with a November row. The test now requires exactly one matching October date and book, and the same saved signal. The store is unchanged.
2. The installed Starlette 1.3.1 test transport was missing. A temporary, isolated installation of `httpx2==2.18.4` exposed cancellation during two client shutdowns. `test_wp5.py:64–134,155–171` sends an explicit disconnect and checks all slots drain while the in-process client is alive. Unexpected exceptions are still failures. The connection cap, Origin checks, heartbeat, private shared memory and original gateway code remain intact. No test dependency was installed into the app. A machine without that optional transport will still skip those eight tests.

Two pre-marked timing-sensitive tests in the basket and hold modules failed their budgets. The Windows odd-row timing case passed under its existing expected-failure marker. The third expected failure checks an absent CI workflow. Warnings included two legacy tests returning values, division by zero in a Fastlab gap fixture and a deprecated AnyIO alias in the temporary client stack. None establishes live performance. I ran no separate laptop benchmarks.

Independent checks included 12 browser widths from 320 to 1920 pixels, six dashboard views, three full-depth progress rows, keyboard navigation, 14 standalone observer lifecycle cases and a separate 218-case review of round, policy, entry, evidence and account behaviour. These checks overlap the suite. An optional comparison with an external pre-change observer file is not needed for the seven pinned comparisons.

**Prepared image.** `py -3.13 -B -m apex.observer_prepare` verified the runtime and built 19 cache files with a 14,358,174-byte built-in image for build `69b5fab1`. The learning method begins `99bb30c47f82`. This is local startup preparation using EOF in an empty test directory. No live startup time is claimed.

For reproduction, use Python 3.13, separate unused `APEX_PORT` values per run, and leave `tests/conftest.py` enabled. Supply the installed Playwright directory as `NODE_PATH` and Chrome executable as `UI_CHROME`. The tests use generated inputs. Run `py -3.13 -B -m pytest tests -q -p no:cacheprovider --tb=short` for the whole folder, `node tests/resume273.cjs` for the restart cases and `py -3.13 -B research/audits/seal273.py` for historical receipts. No production parameter, credential or paper journal needs to be changed. The graph refresh uses `graphify update .` with the project's exclusions.

## 6. Monday, 4 January

Use this revision as the fixed observer method. Keep the working code and launch mark stable during the 20 scheduled sessions. An excluded date still uses a scheduled slot. The separate first-30 study can still be calibrating while the funded trial starts.

At 18:30 IST a one-time, on-device read-only follow-up is scheduled. If the device is unavailable or a step has not finished, a result may remain pending. It does not start any trading or nightly job.

1. Count starts in `data/evidence/worker.log`, identify the startup spans and check for stopped-input messages. State which spans cannot be measured.
2. Inspect the 4 January decisions journal for a spurious auction break, unresolved outcomes, after-close exemptions and exactly one final finish. Confirm the entry study reports calibration or enrolment honestly.
3. Inspect the 4 January Evolution journal for ordered receipts, restarts, unknown counts and a final finish. Compare official and delayed coverage before reading any recommendation.
4. Recompute the 20/40/200 ms counts with the same window definitions as section 3. Divide summed exceedance counts by summed publications. Keep first-state, observer and engine statistics distinct.
5. Check `data/nightly_status.json` for that date and the `leads_1jan` step, the dated opportunity results, the fit date and the existing probability calibration test. Never record pending work as a zero or a pass.

### Independent review brief

Start at the two parent commits above. Review only this release's changes and reproduce the isolated checks with new ports. Verify account cash after two restarts, unresolved-position quarantine, identity checks and no second ledger. Try to enrol an interrupted date twice, a 31st priced signal in place of an unknown one, an overlapping confirmation and a contaminated control. Inspect the dashboard before and after release for early disclosure. Compare the trading files and original evidence against the parent. Separate failures of a current source match from failures of a historical receipt. Do not edit evidence, run replays or benchmarks, use credentials, or start live services.
