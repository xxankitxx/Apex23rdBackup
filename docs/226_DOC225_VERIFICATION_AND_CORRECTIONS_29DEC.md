# 226 · Verification of Doc 225 and corrections
**29 December 2026 IST · ApexOptions · after-close review and dashboard**

Review base `eb6a4030`. This covers [Claude's audit](225_INDEPENDENT_AUDIT_OF_DOC223_28DEC.md), including the amendments at its end. The IDs below use section D. The amendment table uses different IDs for several issues.

## Decision

The accounting totals stand. The two previews are insufficient to establish an edge, prove an execution price, or justify replacing a book. The most consequential errors were treating estimates as obtainable prices, using the wrong instant for entry grades, counting repeated signals as opportunities, and showing a pass without adequate context. The old analysis also depended too much on a flawless report-writing path.

I kept the registered challengers, all-in quantities, trading hours, entry and exit logic, order simulation and book routing unchanged. No policy was promoted, disabled or re-baselined. No market data connection, tape playback, strategy replay or order was used. I read completed journals, computed descriptive statistics, and exercised the publication and display code in isolation. The only deliberate data updates were five generated, pre-round JSON files for 24 and 28 December. Neither day earns round credit.

## What the saved data actually says

| Measurement | 24 Dec | 28 Dec |
|---|---:|---:|
| Net after charges, four paper closes each | +₹18,631.08 | +₹13,870.18 |
| Largest booked fall | ₹15,517.66 | ₹25,160.99 |
| Fall including sampled full-size bid marks, at least | ₹38,551.59 | ₹30,629.34 |
| Full-size bid samples / held observations | 2,702 / 4,661 | 2,698 / 3,824 |
| Longest interval without a fresh observed bid sample, including boundaries | 22.423 s | 34.015 s |
| Both legs priced from depth | 1 of 4 | 0 of 4 |
| Entry / exit difference, positive means cost | −₹1,199.25 / −₹123.50 | +₹5,772.00 / +₹396.50 |
| Charges | ₹1,320.67 | ₹1,157.82 |
| Time flat with no signal inside the common entry window | 225.6 min | 253.0 min |
| Slow cycles above 300 ms | 0.18% | 1.75% |
| Saved observation gaps / readings refused for age | 138 / 13 | 4,250 / 137 |
| Observer restarts inferred from worker IDs | 1 | 10 |

The net sum is **₹32,501.26** on two separate daily capital resets. Reconciliation checks the program's own records. A broker fill confirmation would be different evidence. The 28th bridges from ₹21,196.50 at rule prices through ₹6,168.50 of fill differences and ₹1,157.82 in fees. Its ₹2,162.10 closing shortfall from the booked high, the ₹25,160.99 peak-to-trough booked decline and the ₹12,034.34 runner gap measure different things. Adding them together would count some losses twice.

### Four trades on 28 December

| Time IST | Paper outcome | What is established |
|---|---:|---|
| 09:45:32 · 25350 PUT | +₹16,032.28 | Ask ₹124.45 vs print ₹120.85, a ₹2,808 difference. 260 visible for 780 units. A winner under the 20% net runner threshold. Partial pre-trigger signals do not make a complete grade. |
| 10:05:26 · 25300 PUT | −₹11,473.16 | Only ₹583.89 at the best sampled bid after charges, about 0.54% of paid premium. Fails the material and sustained reversal check. Ask size 585/780. |
| 10:14:54 · 25300 PUT | −₹13,687.83 | ₹113.05 vs ₹110.25 accounts for ₹2,548 of the entry difference. Top size 780/910. Best observed bid result −₹2,681.76. Entry friction is material, but a cheaper full-size fill and the cause of subsequent market movement cannot be inferred. |
| 10:19:47 · 25250 CALL | +₹22,998.89 | Opening ask size 130/650. Highest observed full-size net ₹35,033.23 at 10:51:48. The recorded lock sold at 11:09:41. A trailing exit gives back some movement by design. No claim that the peak could be captured. |

The audit's original statement that ask sizes were absent is contradicted by the journal's `live_buy.top_qty`. On 28 December, the two wide gaps account for **₹5,356**, not all ₹5,772. These are gross price comparisons at recorded quantity. A top quote can be real and still be too small to fill an all-in order. The four entries above all have this problem. Changing the booking rule would change the experiment. The review now discloses size, clocks, basis and differences. No extra order logic runs during trading.

## Findings and corrections

### Round integrity and operation

| Doc 225 | Verdict and implementation |
|---|---|
| C-01 | Valid against the original. Claude already narrowed the hash, normalised newlines and introduced a 15/20 minimum and an explicit owner re-baseline. Retained these. Missing sessions remain on the dated calendar. Only eligible intersections count. An absent publication can be recovered from its launch and ledger evidence. An existing sealed day cannot be backdated over. Prior closed candidates are recomputed from checked day digests before confirmation. |
| C-02 | Valid. A normal first close saves the plain ledger first. A failed rerun preserves a previously verified report. Partial sessions get an interim ledger and no final totals on the strip. Exceptions, child failures, timeout and preceding backfills have distinct messages. The full after-close child allows 420 s and the plain child 120 s. No claim of survival if power fails before the first durable write. |
| H-01 | Valid weakness in the six screens. Preserved the registered test definitions. Added exact one-sided paired sign flips in integer paise, a within-round Bonferroni reference, a scale objection below ₹10 per differing day on ₹100,000, adverse worst-day, stress, depth and mixed-policy objections. These are research safeguards. A raw six-screen pass remains visible, with objections. A flagged result cannot become a clean two-round confirmation. No automatic switch exists. |
| H-02 | Both accounts get the same 25 bp adverse sensitivity on estimated legs, so a clone has zero stressed difference. Estimated share, matched depth-only days and difference are separate. A day involving estimates remains execution-unverified. The stress is a sensitivity choice, not a measured slippage distribution. |
| H-04 | Confirmed. Blackout rows cannot keep an account eligible. Count time from guard notice to next witness, retain continuous gaps and exclude stale path marks. A 1,074 s gap on the 24th illustrates why zero activity is unsafe to infer. |
| H-05 | Expanded coverage to prediction, Greeks, selected pool content and overrides, daily model and ranges. Daily inputs are compared within their own session. Repeated starts check settings and file metadata before reusing the first stamp. Full content is checked at close. A discrepancy cannot be cleared by another start. A change reverted between observations without a restart cannot be ruled out. A recovered day only has its opening witness. Local hashes detect accidental changes, not malicious rewriting of both record and digest. |
| H-06 | Confirmed boundary issue, partly fixed upstream. Registration warnings disclose proposed versus effective boundaries and superseded proposals. A holiday or mid-round proposal cannot truncate a round. The current dates remain 29 Dec to 25 Jan, next start 27 Jan. No new Round 2 account was authorised or invented. |
| M-03 | Sparse differences are a power issue. Keep `conductor_pl` in the planned comparison. Its equality with live on one preview is evidence of no change that day. The 1% forecast in the audit is model-dependent. |
| M-04 / L-06 | Verified prior corrections in the book descriptions and Doc 222. The floor uses rule price. The fade variant includes the pool plus fades. `conductor_pp` trailed on the 28th despite its two-day lead. |
| M-11 / L-07 | Stop date, overnight sessions, holidays, early exits and incomplete reconciliations now have explicit tests. No row can pass before the scheduled end. |
| L-05 | Checked the ten weekday closures against [NSE/FAOP/78112, page 1](https://nsearchives.nseindia.com/content/circulars/FAOP78112.pdf). Only the source comment changed. Special evening hours remain outside the ordinary session calendar. |

### Trade, score and market evidence

| Doc 225 | Verdict and implementation |
|---|---|
| H-03 | Confirmed pricing risk with the size correction given above. See `evolution_accounts._entry_quote` and `_lead_cases`. Preserve the booked ledger. Show separately when best-price quantity was insufficient, where it was missing and how far the ask was from the rule print. |
| H-07 | The first held frame on all four buys lacked qualifying post-fill depth. Recorded ages of roughly 1.25–1.58 seconds explain those four failures. It is possible to receive fresh depth before the first publication, so “impossible on every trade” goes too far. Use only the timely earlier pre-trigger vector as entry evidence. 4/4 have some earlier evidence, 3/4 have a combined grade, 0/4 qualify at first hold and 3/4 have an exit reading. None are substituted for one another. |
| H-08 | Added `evolution_observations.py`. Scan both recorded directions. Verify contract, expiry, side, units, session, chronology, grade budget and available clocks. Pair starting bids with the first publication at or after 5 and 15 minutes within 3 seconds. No bridging restarts, pauses or large gaps, no future substitute if the required endpoint fails. Compare by sign, flat/held, within direction, jointly observed signs, and a separate time-spaced sample. Keep up to 100 comparable reviews with equal day weighting and compatible identifiers. |
| H-09 | Confirmed. 52.2% and 58.6% correspond to 36/69 and 17/29. Compare only varying records against a strictly earlier reference. Constant per-book records have no individual calibration score on the dashboard. Retain raw error for audit, with the 0.250 coin reference. Differentiate the five-minute option forecast and its own ex-post base rate. The pair's held estimate is a different statistic from the first-minute book record. |
| H-10 | Confirmed. Shadow 24 separates identical ledgers, omissions, additions, common size, execution/timing and fees. Reports decisions by market state with unknowns. Only changed trades enter comparative trends. A deterioration note requires six changed days under the same rule and marked policy. This is descriptive. |
| H-11 | Confirmed duplication. Collapse copies of exact source/contract/trigger, then summarise direction and five-minute groups. 134 rows become 47 groups, 26 positive, 21 negative, median +0.66% of premium. `_idle_measure` additionally checks the entire hold and uses each account's pre-entry balance. Median summed percentage over five accounts is 0 on the 28th and unavailable on the 24th. A one-sided sign test is exploratory at round close, excluding ties and requiring enough non-tied matched days. |
| M-02 | Reversal now requires three distinct, recent depth observations in succession at least +5% net relative to paid premium, followed by a net loss. A gap over three seconds breaks the run. Missing or ambiguous matches cannot elevate a loss. Single gross marks remain a separate count. The 24th retains one qualifying reversal. |
| M-05 / M-06 | Count occupied attempts separately from rule blocks. Show source gross outcomes and exact-trigger peer results separately. A threshold miss now uses the matched profit difference. A trade just under 20% has not lost the entire cost of the runner. |
| M-07 | Preserve the owner's five distinct raw highs and lows. Separately rank strongest same-sign readings spaced by five minutes inside 09:15–15:00 IST. Retain subsequent bid changes where witnessed. Five-minute spacing is a declustering convention, not proof of independent moves. A warned but arithmetically consistent journal can show observed sold totals separately. A warning with no trade-level attribution cannot certify the whole session. No S/R paper result existed for the 28th. |
| M-09 | Both sampled falls show their bid count and maximum uncovered interval including entry and exit. There is no continuous path between observations. A quoted sweep remains an estimate. |
| M-10 | Confirmed both books' effective 14:45 limit. The review splits observed flat minutes before 09:25, within the common window, after 14:45 and unwitnessed gaps. On the 28th the first three were about 9.7, 253 and 45 minutes. Individual book exhaustion or an internal filter can make fewer minutes genuinely actionable. The 12:25 sibling trade does not identify a silent gate. |
| L-02 | Twelve completed Shadow 24 guard interruptions, nine live-account blackout lines and observer sequence gaps measure different events. The journal suggests about 231.57 s under the guard, longest about 34.96 s to the next witness. This cannot count missing exchange ticks or independently establish feed outages. |

#### The held strike outside the normal band

I counted **1,427** qualifying held rows whose recorded flow reason contained `outside ATM`, out of 3,824 held rows, with 2,193 graded. Doc 225 says 1,422. The five-row difference is unresolved. The recorded reason alone does not prove every such row could otherwise be graded. The new path uses an existing depth envelope with an exact registry row ID. It checks the same expiry, contract, current connection, post-fill timestamps, freshness, coherent ordered prices, sizes and history. A lone depth estimate cannot supply queue history. No synthetic signed-print vote is inferred for this added leg. It does not expand the list of candidate trades. A mismatch, stale mark, ambiguity or reconnect still withholds evidence.

The saved 28th remains an account of what was seen. I did not retrofit missing grades or recalculate historical trading decisions. The new route was checked with both option sides through the actual independent envelope selector, flows and shared evidence model. It still needs live exposure to an out-of-band holding.

#### Later bids and Shadow 24

- The 28th has 21,928 observer publications and 39,508 primary/opposite references. Same-size matches numbered 3,042 at 5 minutes and 771 at 15 minutes. Only 15 and 2 respectively survived the separately sampled spacing rule. These are highly selected descriptive changes. The 24th produced 2,901 and 1,212 matches but lacks comparable version or timing information, and is excluded from the cross-day score trend.
- Match counts and sign overlap cannot show unique causal value or guarantee a profitable trade. Flat rows do not preserve all independent quote and depth clocks. Changing required quantity can remove the biggest moves from the matched sample. Neither fitted thresholds nor a trading recommendation is warranted.
- Shadow 24 on the 28th had 1 better, 5 worse, 17 unchanged and 1 excluded, across 11 distinct eligible ledger paths. The state analysis reads 420 recorded decisions including 27 unknown. For `n06_ctl_breadth`, two directly refused originals lost ₹6,187.96 and ₹3,950.75. The full book comparison includes all omitted trades +₹9,999.30, added trades −₹17,621.94, size +₹3,515.99, execution/timing +₹33.01 and shared fee differences +₹1,054.41. Together these are −₹3,019.23. Avoiding losses did not make the whole modified path better.

### Dashboard, measurement and engineering

| Doc 225 | Verdict and implementation |
|---|---|
| H-12 | Health history now contains slow share, worst window peak, gaps, age refusals, worker restarts and approximate interrupted minutes. With fewer than three prior measurements, two or more simultaneous deteriorations produce an early warning. A mature warning requires exceeding both 1.5 times the prior median and that median plus one in the displayed unit. These are triage choices. A single short-history outlier is displayed. |
| H-13 / M-01 / L-03 | Claude already corrected the PE/CE inversion, added folds and badges. Fixed the remaining misleading “counted” label on pre-round and excluded dates. Bind boxes to the actual calendar, leave holes in place, show report age and indicate estimated pricing. Evidence opens into grouped checks. Convert the quoted internal veto reason into a plain directional pressure comparison. Preserve raw reasons for audit. |
| H-14 | Retained Claude's source-controlled idea list. Suppress exact IDs and case/punctuation-normalised duplicate titles already under test, adopted or rejected. Give measured items their current status. Rank adverse rupee amounts, keep beneficial differences signed and cap adoption windows at the last 20 valid observations before and first 20 since. Older baselines no longer roll off the chart. Matching descriptions by meaning and authorising new experiments still require human judgement. |
| M-08 | The dashboard's latest JSON omits interim challenger leads, test booleans, daily comparisons and outcomes. The gateway strip suppresses interim totals and flags pending reconciliation. Completion shows execution uncertainty, assumptions, objections and corrected tests. Detailed per-account journals, ordinary daily scorecards and local research files remain available for audit. This is presentation discipline, not access control. |
| M-12 | Full publication on both local archives now exercises actual reconciliation and scoring. Only the output location is substituted. Separate failure injection and a genuinely terminated, sleeping publication subprocess use temporary data copies. Offline browser layouts use the resulting dashboard and actual styles. |
| L-01 | Same label-based market window selection for comparability. Logs store a minute label and a separate wall-clock write time. Show both for the peak and disclose the boundary issue. There is insufficient precision to reassign exact cycle counts at the boundaries. |
| L-04 | Extracted production-only shadow evidence helpers and used the specified reference account in relevant comparison paths. Removed the research dependency from this analysis. No broad trading-engine refactor. The live account constant remains the registered owner-selected reference. |

## Checks on Claude's other claims

- **Section B, 1–10.** Tables above reconcile the money, observations and pricing. The second put's entry difference is approximately 95% of the magnitude of its best observed negative bid result. It is only about 19% of the final loss. Neither ratio identifies a causal alternative trade. The call's trail explains the sale. A later sample does not establish an immediately executable peak.
- **11–16.** The 0.254 raw record error in the audit is worse than a 0.250 coin reference on four observations. The separate five-minute forecast has 6,844 records, of which 5,786 were scored. Error 0.240 compares with an ex-post 0.246 reference, 726 lapsed, 46 unlinked and 286 excluded. Overlap prevents treating these as independent bets. Earlier grade, held coverage, grouping, and flat-time corrections are above. The ₹829 claim from a different grouping is not an obtainable one-account result.
- **17–24.** Verified shadow totals and paths subject to exclusions. The saved performance windows contain 3,400 of 194,165 cycles over 300 ms with a maximum of 1,068.26 ms. These were measured on the previous version. They establish neither improvement nor regression in this revision. The earlier 120 s cap, stop path and timeout concern were real. The dashboard reads a bounded file (192 KiB) away from the trading engine. New work does not create a second subscription.
- **25–35.** Five named alternatives need not be independent. The floor, change handling, idea list and evidence claims are covered above. The older reported 97/98 passes, 5.60 s timing and 27,374-byte file cannot be authenticated from new results or from the later amended dashboard. No backdating. The previous report already differed at the review base. The dates are correct, and no S/R paper result can be inferred from a missing journal. Doc 222's work and Claude's later amendments remain credited.
- **Sections C, F, H, I, J and appendices.** The weighted score is 39.25/100 before rounding. That rating expresses judgement. The historical simulation percentages and power estimates depend on assumed distributions. I did not recreate the simulations or run historical replays. The supplied A1, A2 and A3 vectors can pass the raw six tests. Regression tests now object respectively to tail loss, a paise-scale lead and dependence on estimated prices. B1 fails the eight-day rule. A single B2 runner fails both eight differing days and removing the best day. The registered tests remain screens. Adjustment covers the five comparisons in one window, not repeated optional looks over years. Confirmation is a comparison on fresh dates under a matching policy, not proof of independence or profitability.

### How to inspect the changes

| Concern | Review locations |
|---|---|
| Starts, shutdown, audit and recovery | `run_apex.py` · `apex/conductor/scorecard.py` · `evolution_round.py` · `rounds.py` · `evolution.py` |
| Trades, opportunities, charges, shadow rules | `apex/conductor/evolution_accounts.py` · `evolution_shadow.py` · `evolution_evidence.py` |
| Later bids, S/R episodes, follow-up | `apex/conductor/evolution_observations.py` · `ideas.py` · `evolution.py` |
| Held quote and score | `apex/dashboard_anchors.py` · `apex/static/insight-flows.js` · `insight-model.js` · `apex/session_evidence.cjs` |
| Dashboard and strip | `apex/gateway.py` · `apex/static/evolution.js` · `record-strip.js` |
| Detailed archive | [24 December](../data/conductor/evolution/reviews/2026-12-24.json) · [28 December](../data/conductor/evolution/reviews/2026-12-28.json) · [dashboard](../data/conductor/evolution/latest.json) |

### Verification record

- [Python regression output](226_checks/pythonfinal.txt) covers 177 tests plus 24 subtests. Includes the two archived dates, ledger failure, killed child, coverage, policy inputs, counterexamples, backfill and gateway. [Page checks](226_checks/pagesclean.txt) cover 98 tests. The Node checks are part of the page suite, not additional independent test counts.
- [Offline Chrome](226_checks/browserfinal.txt) used the generated 28 December snapshot, six tabs and eleven viewport widths, 320–1920 px. Playwright and Chrome were installed on this machine. It tests page layout and navigation with local responses. The hardware, socket and the next live session are outside that check.
- [Temporary-copy shutdown](226_checks/shutdown.txt) completed in 15.1 seconds on this host. [Final reports, counts, timings and hashes](226_checks/verifiedreports.txt) record a separate build from the original closed records. The installation check via the project's virtual environment exited 0 in offline mode. No broker authentication or live feed test was attempted.
- An early launcher test passed the wrong argument slice. It wrote three new derived files and changed a tracked cache under the project data directory. I removed only those new files, restored the cache, verified the data tree against Git and added an explicit temporary-path assertion. No journal was altered. A later page run correctly flagged the intentional five-file report refresh happening concurrently. Its clean rerun was isolated from all report writes. The flow regression suite also caught a duplicate quote represented by a null row in a newly added branch. That branch now handles the null safely. Earlier failures are not counted as passes.

```powershell
py -3.13 -B -m pytest -q -p no:cacheprovider tests/test_evolution_223.py tests/test_evolution_accounts_223.py tests/test_evolution_evidence_223.py tests/test_scorecard_24dec.py tests/test_rounds_28dec.py tests/test_record_strip_28dec.py tests/test_install.py tests/test_ops169.py tests/test_policy226.py tests/test_accounting226.py tests/test_observations226.py tests/test_session_evidence_168.py tests/test_integration226.py
py -3.13 -B -m pytest -q -p no:cacheprovider tests/test_page_scripts.py tests/test_page_25dec.py tests/test_page188.py tests/test_ui_layout.py
.\.venv\Scripts\python.exe -B run_apex.py check
```

For the optional width check, configure Node to resolve Playwright, set `UI_CHROME` to the installed Chrome executable, `UI_BROWSER_EVO=1` and `EV_SNAPSHOT` to the absolute path of the generated latest JSON. Run `node tests/evolution_223.cjs`. Archive-dependent tests skip when private source journals are absent. Run checks with no other writers to the data tree.

## Remaining evidence limits

The review now detects more deficiencies and retains follow-up measurements. It cannot invent a missing internal refusal, guarantee an all-in quote, recover unsaved ticks or decide that a pricing rule should be changed. The ledger does not autonomously design and deploy new strategies. A new registered challenger, a change to buying hours, an alternative floor or a different fill policy would change what is being measured.

No trading-engine, feed, subscription or order-processing file changed. The additional registry identifier is attached while the independent dashboard observer builds its existing depth snapshot. The held check runs in the browser or evidence worker. Hash checks occur at startup and close, and the substantial analysis runs after close. These choices minimise interference, but the observer still consumes resources. No live latency comparison or end-to-end exchange sequence audit has occurred. Zero extra latency, zero lost ticks and higher future profit remain unproven.
