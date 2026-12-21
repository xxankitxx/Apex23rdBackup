# 152 | Summit pre-market check and net profit dashboard

**Monday 21 December 2026 · 03:30 IST · live data, paper execution**

**NO-GO for the feed.** The local four-account configuration passed. The Breeze session saved on 18 December failed authentication. The check reached both TLS endpoints and completed the unauthenticated WebSocket handshake. The broker could not verify a live quote, contract tokens or an authenticated stream. No engine was left running, no broker order was sent and no historical full-engine replay was started.

## Final restart and fault checks · 03:51 IST

The standard launcher selected the four paper accounts and passed the local policy check again. Port 8780 was free and the live paper directory contained no ledger for today. Breeze authentication was deliberately left for the morning. The feed verdict above still applies.

- The [engine](../apex/engine_main.py) queues trade changes for all four accounts immediately. A comparison-only trigger previously could wait up to 20 seconds for a research save. Arming or clearing a short-lived opposing-pressure check also queues a save. Writes remain asynchronous. A sudden power loss can still interrupt a pending write.
- The [private engine tests](../tests/test_summit_live_21dec.py) read the comparison positions from the asynchronous save before an explicit test save. They then exercised an interrupted feed with four open positions, missing spot and futures, returning quotes, and a replacement engine using the saved books. All four retained their original positions and buy records. The expired pressure signal did not cause a delayed sale. The fixture used simulated inputs and the same code paths for account selection, orders and persistence. Broker connectivity is a separate check.
- Simultaneous peer-data and spot-clock exceptions were injected on a source exit. The engine logged both faults, used no peer votes and closed all four copies. During a loss of both underlying prices the dashboard cleared the old probability, prices and commentary. Recovery produced no duplicate entry in the test.
- A combined 31-file run returned **349 passed, 1 expected failure, 1 unexpected pass, 0 skipped**. The existing missing CI workflow is the expected failure. A Windows scheduling-sensitive snapshot retry test passed. The gateway tests used temporary test-only HTTP client packages, with one deprecation warning. No changes were made to the installed Python environment. Chrome checks passed again at all four test widths.
- No strategy rules, sizing, account selection or scheduled replay settings changed. The test dashboard now writes its panel files to a temporary directory.

## Before opening the app

From the project directory, run the following commands in order. The first opens the broker login and accepts the session value locally. Keep it out of chat.

~~~powershell
py -3.13 run_apex.py session
py -3.13 run_apex.py preflight
~~~

Look for **GO** and the passing line for four Summit accounts. If both appear, start the usual app or use `py -3.13 run_apex.py live`. The launch defaults below apply with no Summit environment overrides. The preflight reports an override if four-account mode is off. The normal launch does not automatically run every optional preflight test.

| Check | Result and scope |
|---|---|
| Host | India Standard Time, port 8780 available, about 34 GB free on D at inspection |
| Local checks | Configuration, Python dependencies, paper interlock settings, expiry and calendar checks passed |
| Four policies | The actual policy constructors loaded the saved champion, active pools and expected feature sets. The next-print fill setting and model file passed checks. |
| Network | TLS and raw streaming handshake passed. A working network alone cannot establish a usable feed. |
| Authentication | Failed. Quote, token and authenticated connection checks were skipped. Preflight now reports this once and still checks the raw handshake. After authentication it checks both ATM calls and puts. |
| Tests | 225 passed across 21 selected test files. One pre-existing expected failure covers a missing repository CI workflow. No unexpected failures in this selection. |
| UI | Two Chrome runs using the real dashboard assets and simulated engine states. No observed JavaScript exceptions or overflow in the position, probability, account or page containers at 1440, 1024, 768 and 390 px. |

## What should appear after launch

| Paper account | Entry | Exit |
|---|---|---|
| **Advanced Entry + Exits + Pressure** · conductor, lead | Summit with the additional entry check | Setup-specific plan and opposing pressure |
| Original Summit · trial_summit | Original | Original |
| Exits + Pressure · trial_plan_pressure | Original | Setup-specific plan and opposing pressure |
| Advanced Entry · trial_entry | Summit with the additional entry check | Original |

All four read the same market and keep separate all-in paper balances. The headline position and estimate belong to the lead. The four-account strip shows loaded status, holding or pending state, closed trades and **gross realized** P&L. An unavailable account is distinct from a flat one. Open P&L, realized gross P&L and the after-cost comparison answer different questions. The after-close comparison requires valid quotes at both fills. Paper quotes do not establish actual liquidity at the full size.

**4/4 loaded** confirms initialization. Check feed freshness, the peer indicator and the entry explanation as well. The peer count uses one-minute changes in Bank Nifty futures, Fin Nifty spot and a weighted stock basket. The basket needs at least 70% fresh weight at both endpoints. Two usable peers are required for the advanced check. A peer count alone cannot establish that a particular contract has sufficient depth or history.

Advanced Entry needs six disjoint three-minute paths ending at least one minute back. A fresh engine therefore needs **at least 19 minutes** of suitable history, sometimes longer due to time alignment, missing quotes or new strikes. A restart can restart this warm-up. This is an observation requirement. Summit can trade throughout it. Until the evidence is available, the ordinary Summit entry stands and the panel explains the fallback. The advanced books may therefore take identical trades to their controls. An opposing-pressure exit also needs a qualifying reversal, a losing bid, peer agreement and a fresh full-quantity bid within its existing execution window.

### What was exercised

- The [four-account test](../tests/test_summit_live_21dec.py) starts private synthetic engines under the actual live launcher defaults. It verifies the trigger remains pending, the fill occurs on a later print and quantities use the maximum whole lots. It checks independent positions, stored exit plans, saved and reloaded buy records, sell records, cost calculations and rejection of an incomplete ledger.
- With insufficient depth all four accepted an otherwise eligible trigger. With completed price paths, a weak call, rising put and adverse peer moves, only Original Summit and Exits + Pressure entered. With supporting peers all four entered. These are controlled examples. They establish routing and accounting, not performance.
- The broader tests cover adverse and protected entries on both sides, timing, pressure expiry, depth constraints, session management, learning exclusions, UI contracts and trade-card behavior. No test submitted a real order or certified live liquidity.
- The frozen Doc 151 batch passed its hash check. The study remains isolated for the 16:00 IST comparison. No account size, rule threshold, exit trigger or trading window changed in this check.

## What changed on screen

![Held estimate using a synthetic position](../research/audits/doc152/screens/sample-held.png)

[Before](../research/audits/doc152/screens/before-held.png) · [Four accounts and market context](../research/audits/doc152/screens/verified-flat.png) · [First minute and fallback](../research/audits/doc152/screens/verified-entry.png) · [Stale quote](../research/audits/doc152/screens/verified-stale.png) · [Phone width](../research/audits/doc152/screens/sample-mobile.png)

Screens use synthetic inputs. The fixture advances the displayed holding age to exercise the three-minute view. The illustrated 73% is an example, not a live forecast.

1. The old headline and trade card could disagree because one could fall back to a last print and the other used a last print directly. They now share the same estimate in the live four-account profile. The slower desk card points to the position instead of displaying a second value.
2. The main panel separates the net exit estimate, bid movement before charges and historical outcomes in the same forecast range. It shows the entry decision, active plan, quote age, change in percentage points and the source of the evidence. The expandable method separates entry scenarios from eventual profitability and fixed target reachability.
3. Missing history, wrong contracts, stale or crossed quotes, blackouts and out-of-range holding times no longer create a precise held forecast. A stale feed or engine hides it. A regression test checks the very first frame after reconnection. A missing bid never substitutes a last trade in the live estimate.
4. A false zero for spot could appear on a futures-based position when there was no separate spot tick. That looked like a 100% drop. The spot display now accepts only positive numeric prices. The entry explanation no longer invents heavyweight support, a breakout or clear headroom when evidence is missing.
5. Trial accounts and the auxiliary pressure and clock books no longer count as independent voices in agreement or leader displays. The current account action precedes the separate directional reading. The commentary describes the actual exit plan, missing inputs and unfilled pressure signals.
6. Contradictory stop and target probabilities are withheld if their sum exceeds 100% or the +20% event exceeds its +10% prerequisite. This is a presentation check. It does not validate or retrain the separate reachability model.

## How the new estimate is calculated

The [display model](../apex/engine/summit_odds.py) estimates a positive **final** result under the historical Exits + Pressure policy. The label uses entry ask, closing bid and the transaction charges in [Doc 150](150_SUMMIT_THREE_CHANGES_FULL_ENGINE_20DEC.md). The history predates the new entry filter. The probability is an estimate for a related policy and carries no entry or exit authority.

- **Entry to 59 seconds** shows a smoothed source reference. If the source has `w` net wins in `n` trades, the rate is `(w + 20 × 152/237) / (n + 20)`. The fixed weight of 20 is a modeling choice. The breakout example has 15 wins in 24 trades and shows 63.2% before rounding. A thin source with ten wins in ten trades shows about 76% instead of certainty.
- **60 seconds to 30 minutes** uses regularized logistic regression with source, expiry-day flag, log minutes, percentage change from ask to bid and their time–price interaction. The change is clipped at −12% and +20%. The fitted price slopes are nonnegative. Those bounds and regularization are modeling choices. Above 30 minutes the display stops extrapolating. The quote must match the contract, have a positive bid no higher than the ask and be at most five seconds old.
- **Historical comparison** groups held estimates into 20 percentage point bands. Each trade gets one total weight spread over its observed times. The displayed range is the 5th to 95th percentile of rates from 4,000 whole-session resamples. It describes sampling uncertainty about the historical frequency. It does not forecast this position's return range or a maximum loss.
- **Scope** covers five source books. The headline does not estimate a 20% runner, guarantee an all-in fill or measure expected rupee profit. The model file is a fixed snapshot through 18 December. It does not refit itself after each session.

## What the data supports

The [fit script](../research/audits/doc152/fit.py) verifies the Doc 150 ledger checksum. It uses 237 scored trades across 41 sessions from 21 October to 18 December. Nine trades from the defective 19 October tape were excluded because of frozen call quotes. The [independent check](../research/audits/doc152/check.py) reconciles all 237 outcomes against quantity, prices and costs and checks every evaluated timestamp against entry and exit.

The evaluation trains only on earlier days with at least eight days and 60 trades. It samples archived matching quotes at 60 seconds and then every 30 seconds strictly before exit. Each session's model sees no outcomes from that day. There were 174 evaluation entries, 167 with eligible marks and 158 shared with the four-source legacy estimator. For a common outcome, both models are graded against net profit. This is a reconstruction of the previous model using the same as-of bid, not a recording of every percentage a user saw.

Brier score is mean squared probability error. Smaller values are better. Repeated marks were averaged within each trade first.

| Measurement | Trades | Old or pooled reference | New | New minus old, paired 90% range |
|---|---:|---:|---:|---:|
| Entry reference vs pooled rate | 174 | 0.23639 | 0.23609 | — |
| All eligible held trades vs pooled rate | 167 | 0.23220 | 0.14006 | — |
| Matched held trades, 32 days | 158 | 0.14492 | 0.14260 | −0.01447 to +0.00866 |
| Exactly 60 seconds | 157 | 0.21034 | 0.22283 | −0.00031 to +0.02503 |
| December matched subset | 69 | 0.13828 | 0.13567 | −0.02392 to +0.01663 |

**The advantage over the old estimator is inconclusive.** The difference on shared trades is −0.00232. The paired range from 10,000 whole-session resamples includes both improvement and deterioration. The new estimate was worse at 60 seconds. The entry reference adds little to the pooled rate. In the 40–60% band the mean forecast was 50.4% and the observed weighted rate was 41.3%. The 60–80% band averaged 70.9% against 66.6% observed. The full table is in the [model snapshot](../apex/engine/summit_odds.json).

The 3,857 marks are correlated observations from 167 trades. A move already in profit is informative about the final outcome. This does not demonstrate that a new trigger earns more. The same historical sessions informed prior strategy work. A new evaluation on the actual lead's subsequent trades remains necessary. Reconcile measured net results against the four ledgers after close, identify how often the filter was able to assess a trade, and assess forecasts separately at entry, one minute and later. There is no claim of higher P&L from a display change.

### Reproduction and evidence

- [All forecast observations](../research/audits/doc152/walk_forward.csv) and [paired error ranges](../research/audits/doc152/paired.json)
- [Model boundary tests](../tests/test_summit_odds_21dec.py), [synthetic state generator](../research/audits/doc152/ui_probe.py) and [browser probe](../research/audits/doc152/view.cjs)
- The fit uses local archived snapshots and produces `estimate.json` unless `--publish` is explicitly supplied. The browser probe requires Playwright and Chrome. Use a disposable test data directory in a separate shell. Never point the test environment at the session ledger.

~~~powershell
py -3.13 research/audits/doc152/check.py
py -3.13 research/audits/doc152/fit.py
$dir = Join-Path $env:TEMP 'summit-ui152'
New-Item -ItemType Directory -Force -Path $dir | Out-Null
py -3.13 research/audits/doc152/ui_probe.py $dir
node research/audits/doc152/view.cjs $dir fallback
py -3.13 research/audits/doc152/ui_probe.py $dir --with-history
node research/audits/doc152/view.cjs $dir supported
~~~

The tested selection in a separate PowerShell process was

~~~powershell
$env:APEX_DATA=Join-Path $env:TEMP ('summit-check-'+[guid]::NewGuid())
py -3.13 -m pytest -q -rx tests/test_voice.py tests/test_leaders_13dec.py tests/test_completion_17nov.py tests/test_doc74_repairs.py tests/test_revprob_7dec.py tests/test_summit_odds_21dec.py tests/test_wp6.py tests/test_ui_layout.py tests/test_winchance_12dec.py tests/test_tradecard_13dec.py tests/test_live_path_15nov.py tests/test_live_pick_17dec.py tests/test_agree_10dec.py tests/test_summit_live_21dec.py tests/test_run_apex_create_retry.py tests/test_learning_scoreboard_14nov.py tests/test_summit_entry_21dec.py tests/test_summit_policy_20dec.py tests/test_summit_16dec.py tests/test_summit_engine_16dec.py tests/test_summit_fixes_17dec.py --disable-warnings --tb=short
~~~
