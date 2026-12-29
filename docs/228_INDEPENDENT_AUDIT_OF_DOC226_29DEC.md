# Document 228: Independent audit of Document 226 (under Document 227)

29 December 2026. Written by Claude for the owner, to be handed back to ChatGPT.

**After the audit.** The owner chose to start Round 1 on last night's commit (`eb6a4030`). ChatGPT's uncommitted Document 226 changes (33 files) were set aside at 04:46 on 29 December in a git stash named "ChatGPT Doc 226 changes, set aside 29 Dec before the open". They are not deleted. Line numbers below refer to that set-aside version.

**How this was done.** Strictly read-only. Thirteen specialists each took one part of Document 227 and checked it against the code, both saved days' records and the saved check outputs; I spot-checked three headline findings myself. No test, replay, engine, page or project script was run, and no project file was written. One long in-memory calculation was parked by the tool in its own temp folder outside the project. Line numbers are for the working tree as it stood at 02:00 on 29 December.

Abbreviations: `ER` = `apex/conductor/evolution_round.py`, `EV` = `evolution.py`, `EA` = `evolution_accounts.py`, `EE` = `evolution_evidence.py`, `EO` = `evolution_observations.py`, `ES` = `evolution_shadow.py`.

---

## 1. Executive verdict

- **ChatGPT's arithmetic is honest.** Every money figure and every count in Document 226 reproduces exactly from the journals and the evidence files.
- **The review layer is genuinely better.** Blackout timing, hidden interim results, refusal matching, the launcher's stop-date logic, and a real end-to-end test on the saved days are sound work.
- **I was wrong on four points** (section 3, "Original criticism incorrect"). The biggest: ask size was recorded all along.
- **Three new problems matter most:**
  1. The challenger test has swung from too easy to nearly impossible. A truly better challenger with a steady ₹4,000-a-day edge is confirmed in about 5 % of round pairs; a runner-type edge about as rarely as pure noise.
  2. The new "every reading" score check throws away the readings where the option actually moved. Matched moves lie between −4.65 % and +5.96 %; dropped ones reach +96 %.
  3. Shadow 24 reports a delayed re-entry as an "avoided loss". Both of `n06_ctl_breadth`'s "refused losers" were re-bought 11 and 20 seconds later.
- **Neither audit saw this before:** on both "expensive" buys of 28 December the rule print was below the standing bid. The ₹5,356 is mostly a clock disagreement, not a cost anyone could have avoided.
- **Nothing ChatGPT changed has run in a live session.** It was all uncommitted at the time of the audit.
- **Score: 47 of 100** (39 before). The system measures well and still improves nothing by itself.

---

## 2. Claim-by-claim ledger of Document 226

| ID | Claim | Independent evidence | Verdict | Confidence |
|---|---|---|---|---|
| K1 | 24 Dec net ₹18,631.08; 28 Dec ₹13,870.18; total ₹32,501.26 | Recomputed trade by trade from the day books; fees from `summit_entry.fees` | True (one-paisa fee rounding on three trades) | High |
| K2 | Rule result ₹21,196.50; entry ₹5,772.00; exit ₹396.50; charges ₹1,157.82 | 21,196.50 − 5,772.00 − 396.50 − 1,157.82 = 13,870.18 | True | High |
| K3 | Two wide buys ₹5,356 (2,808 + 2,548) | (124.45 − 120.85) × 780; (113.05 − 110.25) × 910 | Arithmetic true; "expensive" not supported | High |
| K4 | Booked fall ₹25,160.99; sampled ₹30,629.34; shortfall ₹2,162.10; runner surrendered ₹12,034.34 | 116,032.28 → 90,871.29; + 583.89 + 4,884.46; 35,033.23 − 22,998.89 | True | High |
| K5 | 24 Dec: fall ₹15,517.66, sampled ₹38,551.59, charges ₹1,320.67, differences −1,199.25 / −123.50 | Recomputed | True | High |
| K6 | Bid samples 2,702 / 4,661 and 2,698 / 3,824; longest gaps 22.423 s and 34.015 s | Recounted from the evidence files | True | High |
| K7 | Ask sizes 260/780, 585/780, 780/910, 130/650 | `trades[].live_buy.top_qty` in the day book | True; the field is in the day book, not the journal | High |
| K8 | "Ask sizes absent" was wrong | `_live_depth`, `engine/conductor.py:2137-2163`, present at `eb6a4030` | ChatGPT right, I was wrong | High |
| K9 | 1,427 outside-band held rows, not 1,422 | Two independent counts give 1,427 | ChatGPT right, I was wrong | High |
| K10 | 134 rows → 47 groups, 26 up, 21 down, +0.66 % | Recomputed; my 46 came from bucketing on fill time | True, but the method is unsound (N-12) | High |
| K11 | Flat minutes 9.7 / 253 / 45 | Sum 307.7, which is my 308 | True; same quantity, split | High |
| K12 | "12:25 sibling trade does not identify a silent gate" | `spot_dual` took it, `spot_dual_rg` did not; they differ only in `range_gate` | **False** | High on mechanism |
| K13 | H-07: "fresh depth can arrive before the first publication" | First held row has `at − t_in = 0` on all 8 trades | **False in substance**; "impossible" was still too absolute | High |
| K14 | Single B2 runner fails two tests, not one | 1 differing day fails `days` and `without_best` | ChatGPT right, I was wrong | High |
| K15 | 39.25 before rounding | Recomputed from Doc 225's weights | True | High |
| K16 | A1, A2, A3 pass the raw six and are now objected to | Evaluated by hand against `ER:414-427` | True | High |
| K17 | "A flagged result cannot become a clean confirmation" | `EV:377-387` | True, with a gap (N-2) | High |
| K18 | Bonferroni is a "reference" | `ER:416` adds an objection that blocks confirmation | Understated: it gates | High |
| K19 | Every-reading analysis: 21,928 / 39,508 / 3,042 / 771 / 15 / 2 | Re-implemented and streamed | All exact | High |
| K20 | Shadow 24: 1 better, 5 worse, 17 no effect, 1 excluded; 11 paths; 420 decisions, 27 unknown | Recounted from `data/shadow24/2026-12-28` | True; 420 is 340 distinct checks | High |
| K21 | `n06_ctl_breadth` attribution sums to −₹3,019.23 | Reproduced to the paisa | Arithmetic true; not unique, not causal | High |
| K22 | n06 "refused losers" ₹6,187.96 and ₹3,950.75 | Both re-bought 11.4 s and 20.0 s later | Numbers true, wording **false** | High |
| K23 | No engine, feed or order file changed | `git diff eb6a4030` empty for those paths; `config.py` comment-only | True literally | High |
| K24 | Round 1 = 29 Dec to 25 Jan; next 27 Jan | Hand count of 20 trading days | True | High |
| K25 | Rule-mark coverage "expanded to prediction, Greeks…" | Both were already hashed in my commit | Overclaim; real additions are smaller | High |
| K26 | 177 passed + 24 subtests; 98 page tests | 146 tests + 31 parametrised cases = 177; 32 + 66 = 98 | Supported | High |
| K27 | "Browser layouts" on the real 28 Dec snapshot | One PASS line; silent fallback to a synthetic sample | Insufficient evidence | High |
| K28 | Shutdown 15.1 s | No script in the repository prints it | Unreproducible | High |
| K29 | "Genuinely terminated publication subprocess" | Real child, but `publish` replaced by `sleep(10)`; killed by the test | Half true | High |
| K30 | Data-directory incident repaired | Tracked files clean; only the five intended files differ | Verifiable for tracked files only | Medium |
| K31 | Health counts (194,165; 3,400; 1,068.26 ms; 4,250; 137; 10 restarts; 231.57 s) | Recounted from `perf_2026-12-28.jsonl`, evidence and journal | All exact | High |
| K32 | Forecast 6,844 / 5,786 / 0.240 vs 0.246 | Recomputed | True; a weak one-day lean | High |
| K33 | Holidays "checked against NSE/FAOP/78112" | Could not open the circular | Unverified | — |

---

## 3. All 35 findings: resolution matrix

"Mine" marks a fix I made on the night of 28 December; "CG" marks ChatGPT's change.

| # | Was I right? | What changed | State now | Verdict |
|---|---|---|---|---|
| **C-01** round could never pass | Yes | Mine: 15 of 20, narrower mark, late fill. CG: explicit late flag (fixes a real bug of mine), defective day no longer sets the baseline | Mark is still a byte hash of 148 files (`ER:193-201`); a comment edit drops later days | Partially resolved |
| **C-02** scorecard could be lost | Yes | Mine: save first. CG: rerun protection, failure tests | A 15:44 stop blanks the strip until the next close; backfill never rewrites that day's card | Partially resolved |
| **H-01** no error control | Yes | Mine: luck figure, candidate. CG: exact paise sign-flip, ×5 adjustment, five objections | False passes controlled; real edges almost never confirm | Partially resolved |
| **H-02** estimates count as money | Yes | Mine: two-sided stress. CG: depth-only split | Estimates still count in all six tests; "unverified" does not block confirmation | Partially resolved |
| **H-03** far-above-print buys | Partly. Wrong on ask size; wrong to call ₹5,356 a cost | CG: `_entry_quote`, "Ask at purchase" | Print is treated as the fair price though it sat below the bid | Partially resolved (reporting); engine part is the owner's decision |
| **H-04** blackout lines as coverage | Yes, but my fix had the wrong units | CG: line-to-next-witness timing, 180 s limit | Correct | Fully resolved |
| **H-05** inputs outside the mark | Yes | Mine: stamp every start. CG: sticky flag, daily inputs kept out of the cross-day mark | A flagged day can return clean if its day file is lost (N-20) | Partially resolved |
| **H-06** successor round crash | Yes | Mine: crash fix. CG: plain notices | Sound | Fully resolved |
| **H-07** entry grade | In substance yes; "impossible" too absolute | CG: reworded, partial-evidence notice | Report line accurate; 24 Dec prints "0 of 4" when nothing was recorded | Partially resolved |
| **H-08** readings unused | Yes | CG: `EO`, every-reading later-bid check | Measures 7.7 % of readings, selected for the quiet ones | Partially resolved |
| **H-09** "win chance" | Yes | Mine: renamed. CG: per-book constancy | Daily line right | Fully resolved (daily) |
| **H-10** Shadow "equal" | Yes | Mine: "No effect", grouping. CG: full-ledger identity, five-part split | Delays read as refusals; split is bookkeeping | Partially resolved |
| **H-11** copied signals as evidence | Yes | Mine: 5-minute groups. CG: collapse exact copies | Bucketing flips the 24 Dec sign (−1.46 % per signal → +0.06 %) | Partially resolved |
| **H-12** no day-over-day health | Yes | Mine: nightly series. CG: early warning, median rule | 28 Dec becomes its own baseline; no speed measure | Partially resolved |
| **H-13** panel: stale, one colour, wordy | Yes | Mine: glance row, fold. CG: age chip, calendar boxes | Age chip freezes on an open page; two tabs exceed 1,700 words | Partially resolved |
| **H-14** fixed "next tests" | Yes | Mine: ideas ledger. CG: title de-duplication, signed ranking | Still a hand-typed list; rewording an idea passes the filter | Partially resolved |
| **M-01** PUT shown as CALL | Yes | Mine | Correct and tested | Fully resolved |
| **M-02** any uptick = Reversal | Yes | CG: three marks ≥ +5 %, ≤ 3 s apart | The run measures sampling continuity, not persistence | Partially resolved |
| **M-03** `conductor_pl` rarely differs | Direction right; my "1 %" had no basis | None | Reads "Did not pass" like a worse account | Owner's decision |
| **M-04** floor on rule price; `fd` description | Yes | Mine: descriptions | Text corrected; a fill-based floor would be a new challenger | Fully resolved (text) |
| **M-05** refusal matching | Yes | CG: occupied attempts | Recount matches | Fully resolved |
| **M-06** lost-runner cost | Yes | Mine | ₹5,164.07 verified | Fully resolved |
| **M-07** S/R top five is one move | Yes; 8 seconds confirmed again | CG: spaced set at night | Live table and the paper book's trigger unchanged; follow-up field empty for all 20 | Partially resolved |
| **M-08** interim results shown | Yes | Mine: hidden in script only. CG: removed from the file and the strip | Two challengers' daily nets still show on the Shadow tab | Partially resolved |
| **M-09** sampled fall without coverage | Yes | Both | Verified | Fully resolved |
| **M-10** 14:45 limit; "no signal" | Yes | CG: flat-time split | 12:25 dismissal is wrong; range gate still invisible | Incorrectly resolved (12:25); 14:45 is the owner's decision |
| **M-11** holiday launch | Yes | CG: `_stopped_session` | Sound, tested | Fully resolved |
| **M-12** synthetic tests | Yes | CG: real-archive end-to-end test | Launcher wiring and timeout branch untested; archive test skips in a fresh clone | Partially resolved |
| **L-01** 30-second window offset | Yes | CG: note added | Disclosed vaguely; the offset is a constant 90 s and could be printed | Partially resolved |
| **L-02** "feed outages" | Yes | CG: reworded | Honest wording; the seconds figure omits time during holds | Partially resolved |
| **L-03** developer wording | Yes | CG: some translated | File paths, "95th percentile", raw veto text still on screen or in the file | Partially resolved |
| **L-04** production imports research | Yes | CG: `ES` | Review layer clean; engine and launcher still import it when Shadow 24 is on | Partially resolved |
| **L-05** 2027 holidays | Unknown | CG: comment only | Could not open the circular | Insufficient evidence |
| **L-06** Doc 222 line on `pp` | Yes | Mine | Corrected | Fully resolved |
| **L-07** pass flag before day 20 | Yes | Both | No output shows an early pass | Fully resolved |

**Totals:** 10 fully resolved, 20 partially, 1 incorrectly, 2 owner's decision, 1 insufficient evidence, 1 text-only. Four of my original statements were wrong: ask size, 1,422, B2 "only", and the 1 % forecast.

---

## 4. Newly discovered defects

### High

| ID | Where | Code | What goes wrong | Correction and test |
|---|---|---|---|---|
| **N-1** | `ER` `assess:420` | `if row["worst_day_rs"] < min(0, worst)` | One paisa worse than live's worst day flags the challenger and blocks confirmation for good. 24–38 % of passing no-edge rows and 23 % of strongly better rows are flagged | Add a tolerance tied to live's own day-to-day spread. Test: −9,000.01 against −9,000 with an ₹80,000 lead is not flagged |
| **N-2** | `ER:424`; `EV:379, 386` | `if priced and row["execution_unverified"] and …` | If every matched day has an estimated leg, `priced` is empty and no objection fires. That is the live account's normal state, so a lead resting wholly on estimates can read "Two matching rounds" | No depth-only days becomes an objection. Test: A3 with all 20 days estimated is never confirmed |
| **N-3** | `EO` `resolve:185-187` | `if qty != units: … continue` | The all-in lot count changes with price, so 76 % of flat pairs with a later bid are dropped at 5 minutes, and they are the movers | Compare the per-unit bid. Test: bid +20 % with one lot fewer is matched at +20 % |
| **N-4** | `EO:241-257` | pending pairs cleared on any worker change or 5 s gap | One restart voids up to 15 minutes of starts; 68 % of 15-minute starts lost on 28 Dec | Check the two endpoint rows only |
| **N-5** | `EO:231, 298-303, 400` | version includes `gatewayBuild` | Any edit to any file under `apex/` resets cross-day history, so the 100-session history never accumulates | Version on score files only |
| **N-6** | `ES:87-105`; `EA:670` | "never linked by proximity" | A veto kills one signal; the book re-fires seconds later; the review calls it refused | Add a "delayed" class. Test: a same-contract fill 11 s after a veto is not `blocked_lost` |
| **N-7** | `ER:193-201` | `content = path.read_bytes().replace(b"\r\n", b"\n")` | A comment edit changes the mark. ChatGPT's own `config.py` edit is one. Hashed files changed on 8 of the last 30 days, so 40 unchanged sessions are out of reach | Hash the syntax tree for every `.py`. Test: a comment keeps the mark; `A = 2` changes it |
| **N-8** | `engine/truefill.py:87-93`; `summit_entry.py:28-30` (existed before) | touch accepts a quote up to 5 s old | Booked asks can sit 2–3 % of capital from the market in either direction; the rule print was below the bid in 148 of 216 true-fill trades on 28 Dec | Measurement first: record print time and bid at fill. Any engine change is the owner's |
| **N-9** | `static/sr-history.js:57, 149-152`; `insight-levels.js:641` | `(pos-neg)/quality` | Dividing by coverage makes the score largest when evidence is thinnest. Nine of ten ranks on 28 Dec sit at 23–26 % coverage, and the paper book trades on them | Rank on points, keep the raw view beside it |
| **N-10** | `EV` `_dashboard:558-569`; `EA:665` | only `round` is redacted | `conductor_fd` and `conductor_p4` daily nets print on the Shadow tab every night, one subtraction from the hidden lead | Redact while the round is open. Test: no challenger net in any text field |

### Medium

| ID | Where | What goes wrong |
|---|---|---|
| N-11 | `EV:371-374` | Confirmation compares whole rows; any new row field between rounds silently voids it |
| N-12 | `EA` `_opportunities:477-481` | Five-minute wall-clock buckets split one move and flip the 24 Dec headline sign |
| N-13 | `EA` `_idle_measure:435-450` | Three of five challengers can never trade inside a live-flat period, so the median is always 0 and the sign test can never reach 15 days |
| N-14 | `EE` `_observe:320-327` | 6–17 % of bid gaps exceed 3 s, so the reversal "run" breaks on sampling |
| N-15 | `EE:90-113` | The range gate and opening-range exhaustion count as "no signal in buying hours" |
| N-16 | `EA:99-105` | Guard time is read from the live account's flat lines: 231.57 s reported, 296.3 s engine-wide, two interruptions inside the runner |
| N-17 | `EV` `_health:139-147` | "Median + 1" is one unit of anything; 0.22 % → 1.2 % slow cycles escapes, and a bad day enters its own baseline |
| N-18 | `EV` `_health_day:111-118` | No speed measure. The engine made 8.30 looks a second on 28 Dec against a target of 10 |
| N-19 | `EV:44, 449, 586` | Day records carry no review version. Both sealed days were rewritten at 01:32; idle minutes went 308 → 253 |
| N-20 | `EV:641-645` | A day flagged at close returns clean if its day file is lost between two writes |
| N-21 | `ER:236-242` | A pre-open fix and relaunch loses the day though no market minute ran on the first stamp |
| N-22 | `static/insight-flows.js:473, 1160` | A held strike outside the band adds 0.40 to flow quality while it can never vote, so a partial reading looks like a full grade |
| N-23 | `insight-flows.js:423` | The size test reads "met" when the full exit is unknown (31 % of held in-band samples) |
| N-24 | `insight-flows.js:590, 603` | Unseen option legs vote at half weight in an assumed direction; the 12-point reading is about 90 % convention |
| N-25 | `insight-levels.js:902-915` | 11 of 15 AVWAP points are "price above its own line" for nine mirrored instruments; the owner's 15/5/1 sequence earns 4 |
| N-26 | `insight-model.js:698` | The TAKE / STAY AWAY total shrinks its denominator; three answers can print ±100 |
| N-27 | `EA:507` | `live_sell.top_qty` is never read. The day's best sale had 130 at the bid for 650 |
| N-28 | `conductor.py:575-588`; `ER:392` | `conductor_fd` records no size evidence; the 0.25 % stress is far below recorded gaps of 2.98 % |
| N-29 | `EA:352-359`; `ideas.py:37-40` | The gap to the print ranks the "entry" idea with no check that the print lay inside bid–ask |
| N-30 | `ideas.py:134` | "Lead · being counted" is hard-coded; nothing counts |
| N-31 | `static/evolution.js:224-227` | The age chip is drawn only on new data, so an open page stays "1 day old" |
| N-32 | `static/evolution.css:5, 107` | "W/ors/e", "No/eff/ect" split mid-word at 1,366 px |
| N-33 | `tests/evolution_223.cjs:137` | Falls back silently to a synthetic sample; the PASS line is the same either way |
| N-34 | `tests/test_integration226.py:20-21` | The archive test skips in every fresh clone and the suite stays green |
| N-35 | `run_apex.py:725-738` | The launcher's own timeout branch has never run in a test |
| N-36 | `option_swings.py:547-550` | Day history is memory-only; an observer restart loses the opening swing |

### Low

- `EV` `_leaks`: "Losing trades ₹25,160.99" double-counts ₹3,145.49 of the other listed leaks.
- `ER:122-127`: the stamp records the launcher's environment, not what the engine receives.
- `run_apex.py:467`: a run left up across days gets no stamp on the second day.
- `scorecard.py:1002-1009`: backfills run before today's review inside one 420 s budget.
- `EA:66-70`: an unreadable journal gives 0.0 interruption minutes, a clean-looking value.
- `breadth_live.py:19-21`: "verified 2026-12-21" on the stock weights is a constant.
- `dashboard_anchors.py:417-420`: the identifier is attached to every option row; the comment says the held row.
- `EO:167, 176`: start and end of a pair use different clocks.
- `shutdown.txt` and `verifiedreports.txt` have no generating script in the repository.
- Five S/R ranks have no per-day archive; spot and futures are missing from the nightly rows.

---

## 5. Financial reconciliation

**All 19 figures verified to the paisa.** The eight trades:

| Day, in–out | Contract | Qty | Rule in → out | Fill in → out (basis) | Charges | Net |
|---|---|---:|---|---|---:|---:|
| 24 Dec 09:28–09:45 | 25500 PUT | 715 | 136.15 → 164.70 | 135.70 touch → 165.25 touch | 317.81 | +20,810.44 |
| 24 Dec 10:00–10:26 | 25450 PUT | 780 | 150.55 → 167.60 | 149.90 touch → 167.45 touch | 350.70 | +13,338.30 |
| 24 Dec 11:06–11:10 | 25400 PUT | 845 | 154.05 → 138.50 | 154.06 sweep → 138.52 sweep | 330.62 | −13,463.87 |
| 24 Dec 11:45–12:15 | 25350 CALL | 845 | 139.05 → 136.75 | 138.60 touch → 136.55 sweep | 321.54 | −2,053.79 |
| 28 Dec 09:45–09:54 | 25350 PUT | 780 | 120.85 → 145.75 | 124.45 touch → 145.40 sweep | 308.72 | +16,032.28 |
| 28 Dec 10:05–10:09 | 25300 PUT | 780 | 137.65 → 123.25 | 137.60 touch → 123.25 sweep | 280.16 | −11,473.16 |
| 28 Dec 10:14–10:15 | 25300 PUT | 910 | 110.25 → 98.40 | 113.05 touch → 98.30 sweep | 265.33 | −13,687.83 |
| 28 Dec 10:19–11:09 | 25250 CALL | 650 | 136.65 → 173.25 | 137.35 touch → 173.20 touch | 303.61 | +22,998.89 |

**What may be added and what may not**
- **Additive:** rule result less entry, exit and charges equals the net.
- **Subset:** ₹5,356 is inside ₹5,772.
- **Inside the booked fall:** ₹2,162.10 and all of ₹25,160.99 inside ₹30,629.34.
- **Not ledger money:** ₹12,034.34 is an unsold mark from a single best sample.
- **Double count:** "losing trades" beside the other leaks, summed across days to ₹40,678.65.

**The execution-price controversy**

| Buy | Rule print | Bid / ask at fill | Top size / needed | Quote age | Depth age |
|---|---:|---|---|---:|---:|
| 09:45:32 | 120.85 | 124.10 / 124.45 | 260 / 780 | 0.076 s | 1.36 s |
| 10:05:26 | 137.65 | 137.25 / 137.60 | 585 / 780 | 0.018 s | 1.58 s |
| 10:14:54 | 110.25 | 112.75 / 113.05 | 780 / 910 | 0.717 s | 1.56 s |
| 10:19:47 | 136.65 | 136.95 / 137.35 | 130 / 650 | 0.072 s | 1.25 s |

- **Ask size was recorded.** ChatGPT is right; my statement was wrong.
- **The size is read after the fill is priced**, in the same engine step, from the same quote row. It is the whole visible top size, not clipped.
- **Deeper levels are recorded but stale** (1.25–1.58 s old), which is why the depth walk was refused on all four.
- **None of the four was executable at the booked price for the full quantity.** The top covered 33 %, 75 %, 86 % and 20 %.
- **The print is not a fair benchmark.** On the 09:45 and 10:14 buys it was below the bid. Nobody could buy there.
- **Whether quote or print was the stale side cannot be proved** without the raw feed. The pattern fits a quote that lagged a falling market.
- **Fills are computed the same way for every account.** The evidence is not: `conductor_fd` and 33 other accounts record no size, and only the live account's quotes are inspected.
- **No direction of bias can be shown from eight buys.** Accounts whose trades differ from live carry 1–3 % of capital of touch noise per leg, which swamps a ₹10-a-day scale test.

---

## 6. Statistical validity

**Sign-flip figure.** Exact, one-sided, in integer paise, zeros dropped. It is a valid luck figure only if daily differences are independent and symmetric. Under no real difference:

| Shape of the differences | Share reading ≤ 5 % | ≤ 1 % |
|---|---:|---:|
| Runner-type (rare large gain) | 1.3 % | 0.02 % |
| Profit-clipping (rare large loss) | 16.0 % | 12.4 % |
| Day-to-day carry-over 0.3 | 10.6 % | 3.9 % |
| Day-to-day carry-over 0.5 | 17.3 % | 8.6 % |

So it is biased against runner strategies and toward profit-clipping ones.

**Multiple testing.** The ×5 adjustment covers five challengers in one round. It does not cover unlimited rounds, challengers chosen from December results, the owner's choice after seeing five rows, or the objection thresholds, which are plain numbers outside the rule mark and were added on Round 1's first day.

**Counterexamples**

| Case | Raw six | Now | Who was right |
|---|---|---|---|
| A1 | Pass | Weak evidence + worst day | Both |
| A2 | Pass (₹0.22 lead) | Weak evidence + scale | Both |
| A3 | Pass | Weak evidence; depth objection only when two days are tagged estimated | Both; see N-2 |
| B1 | Fails "8 differing days" | Unchanged | I was right: a better challenger wrongly failed |
| B2 | Fails two tests | Unchanged | ChatGPT right on the wording; the underlying point stands with a runner plus small mixed days |

**Is it too conservative? Yes.** Stylised runs of 20,000 rounds each, 20 differing days:

| Challenger | Passes six | Clean candidate | Confirmed in 2 rounds | In 4 rounds |
|---|---:|---:|---:|---:|
| No edge | 13.7 % | 0.60 % | 0.004 % | 0.011 % |
| Steady +₹1,600 a day | 38.4 % | 3.6 % | 0.13 % | 0.38 % |
| Steady +₹4,000 a day | 73.7 % | 23.5 % | 5.5 % | 14.0 % |
| Steady +₹8,000 a day | 97.0 % | 71.1 % | 50.6 % | 79.8 % |
| Runner 1 day in 10, +₹40,000 (mean +₹3,100) | 14.4 % | 0.40 % | 0.002 % | 0.005 % |
| Runner 1 in 5, +₹25,000 (mean +₹3,800) | 20.8 % | 3.1 % | 0.10 % | 0.28 % |

These depend on my assumed distributions; they show direction and scale, not forecasts. A truly better runner-type challenger passes the six less often than a no-edge one. That works against the owner's stated aim of fewer losers and big wins.

**Improvements that keep the six tests, all-in sizing and no automatic switch**
1. Give the worst-day objection a tolerance.
2. Confirm by pooling both rounds' differences for the one named candidate, with no ×5 in round two.
3. Show the lead with its largest day trimmed, so runner dependence is a number.
4. Print beside every verdict how often a real edge of a stated size would be confirmed.

---

## 7. Seven-idea scorecard

None of the seven feeds a trade decision; nothing under `apex/engine/` reads them. None has a validated hit rate.

| Idea | Score | Main deductions |
|---|---:|---|
| 1 · Anchored VWAP | 62 | 11 of 15 points are one correlated location vote; the 15/5/1 sequence was live 35 seconds on 28 Dec; history is memory-only |
| 2 · All 50 constituents | 70 | All 50 scored on 2.7 % of samples; acceleration missing; weights 34 days old; prices pass at 10 s old |
| 3 · Bids, asks, microstructure | 55 | Cancelled versus executed never acted in the score (0 rows); futures leg unverified; no spoof check; exit unknown yet size "met" |
| 4 · OI and trapped writers | 50 | Direction is an assumed sign, about 90 % uncorroborated; lean reversed between polls 38 % of the time; trapped writers cannot be identified |
| 5 · Mathematical S/R | 38 | No tested predictive content; ranks pick thin coverage; one move fills the top five; no microstructure model enters the score |
| 6 · Option-selling | 55 | Twelve templates are sums of the same ten quote changes; the scored part is one IV tilt, neutral 92 % of the time |
| 7 · Consolidated score | 45 | Weights 15/20/30/12/15/8 are chosen, not fitted; two competing totals; no "good decision that lost" table |

**Idea 5 in detail**
- **It is one signed number**, support strength minus resistance strength, on futures (0.6) plus eight option charts.
- **Strength formula:** touches, escape distance and delay, a 900-second decay, divided by distance. Every constant is chosen; none is justified in code.
- **Time decay is real** (half-life 624 s, cut-off 45 minutes) but one value serves every market.
- **Models the owner named:** Kyle's lambda, Roll spread and square-root impact are shown as diagnostics only. Almgren–Chriss, Avellaneda–Stoikov and Glosten–Milgrom are honestly marked not applicable or not identifiable. No name is attached to a heuristic, and none enters the S/R score.
- **Top five highs and lows:** kept live, distinct, with millisecond times, spot and futures, inside 09:15–15:00. The observer's saved copy has never been seen working; its first run is 29 December. There is no per-day archive.
- **28 Dec lows:** −43.86, −43.71, −43.61, −43.24, −43.22, all between 13:39:21 and 13:39:29. My 8-second finding stands.
- **Five-minute spacing** is an acceptable convention, exists only at night, and picks the strongest reading in hindsight. The raw five are kept, so it does not breach the owner's requirement.
- **S/R paper book:** careful mechanics, all-in, depth fills. As evidence it is weak: it chases new records, has no control book, and no multi-day ledger reaches the review. Its first day is an expiry day.

---

## 8. Shadow 24

**Verified:** 1 better, 5 worse, 17 no effect, 1 excluded; 11 distinct ledger pairs; 420 decisions (340 distinct), 27 unknown, all from a missing futures sample. Books with identical results are identical trade for trade.

**The three rules** (all are refusals): **T** = favourable 60-second futures move fully given back; **R** = after joint weakness, require a futures turn and bid above the prior ask; **D** = regime is directional against the trade.

**`n06_ctl_breadth`.** The split sums to −₹3,019.23 exactly. It is not unique and not causal:
- "Omitted +₹9,999.30" is all four absent originals, not the two vetoed ones.
- Both vetoed losers were re-bought: −₹6,187.96 became −₹11,718.40, and −₹3,950.75 became −₹3,261.65.
- "Size +₹3,515.99" exists because the book was poorer afterwards and bought fewer lots in a losing book.
- "Execution/timing +₹33.01" is defined as the remainder, so the test that the parts sum can never fail.

**The 24 books on 28 December** (the only recorded day; no conclusion is justified for any row):

| Book | Rule | Checks allow/veto/unknown | Trades | Net before → after | Same / absent / added | Note |
|---|---|---|---|---|---|---|
| conductor_alt | T | 4/1/1 | 4→4 | 17,191.11 = | 4/0/0 | Veto hit an untaken proposal |
| conductor_f2 | T | 4/2/1 | 4→4 | same | 4/0/0 | Duplicate of alt |
| conductor_f6 | T | 20/2/2 | 4→4 | same | 4/0/0 | Duplicate |
| conductor_f8 | T | 6/1/1 | 4→4 | same | 4/0/0 | Duplicate |
| conductor_fd | T | 6/2/1 | 5→4 | 50,621.22 → 17,191.11 | 1/1/0 | Refused the day's best trade (+28,997.18) |
| conductor_fo | R | 0/2/0 | 2→0 | 2,643.06 → 0 | 0/2/0 | Same refused trade as fade60 |
| conductor_four | D | 6/0/0 | 3→3 | 1,448.02 = | 3/0/0 | Rule never fired |
| conductor_g3 | T | 4/1/1 | 3→3 | same | 3/0/0 | Duplicate of four |
| conductor_m | T | 4/1/1 | 4→4 | as alt | 4/0/0 | Duplicate |
| conductor_p4 | T | 4/1/1 | 4→4 | as alt | 4/0/0 | Duplicate |
| conductor_rg | D | 6/0/0 | 3→3 | as four | 3/0/0 | Never fired |
| conductor_rt | T | 4/1/1 | 4→4 | as alt | 4/0/0 | Duplicate |
| conductor_sl | D | 6/0/0 | 4→4 | as alt | 4/0/0 | Never fired |
| conductor_ts | T | 4/1/1 | 4→4 | as alt | 4/0/0 | Duplicate |
| conductor_wp60 | T | 4/1/1 | 4→4 | as alt | 4/0/0 | Duplicate |
| conductor_xs | T | 4/1/1 | 4→4 | as alt | 4/0/0 | Duplicate |
| fade60 | R | 0/1/0 | 1→0 | 3,207.52 → 0 | 0/1/0 | Refused its only trade, a winner |
| n01_absorb | T | 2/0/0 | 2→2 | −12,720.75 = | 2/0/0 | Never fired |
| n01_ctl_flow | D | 22/0/0 | 22→22 | −18,622.04 = | 22/0/0 | Never fired |
| n06_ctl_breadth | R | 61/2/5 | 66→66 | −56,999.48 → −60,018.71 | 1/4/4 | Two delays, not refusals |
| p02_clock | R | 40/18/2 | 51→42 | 123.88 → −17,828.64 | 3/17/8 | 10 of 17 absent were winners |
| p05_adaptive | R | 67/23/2 | 83→69 | −61,333.74 → −55,951.37 | 3/28/14 | Excluded: 94 forecast gaps |
| spot_dc12_t12_1130 | R | 20/0/1 | 21→21 | 24,833.07 = | 21/0/0 | Never fired |
| spot_dc12_t12_first | T | 33/1/4 | 38→37 | 19,984.74 → 24,005.71 | 36/1/0 | The one clean case: refused a loser, no re-entry |

Not recorded for any book: the regime where it helped or hurt, and any separation of compounding from the rule beyond the split above.

**Does the system now learn how to improve each book? No.** It has an honest one-day ledger comparison. Missing: a linked outcome for every veto, a fixed-size comparison that separates the rule from the capital path, a rule-version id, per-rule activation history, and any registered test for adopting or retiring a revision. The deterioration note fires on six changed days with no spread and no test.

---

## 9. Continuous-improvement maturity

| # | Stage | Status |
|---|---|---|
| 1 | Observe | Partially operational |
| 2 | Measure | Partially operational |
| 3 | Identify recurring deficiencies | Reporting only |
| 4 | Root causes | Reporting only |
| 5 | Discover hypotheses | **Missing** |
| 6 | Prioritise by money | Partially operational (two ideas, overlapping) |
| 7 | Construct challengers | Manual |
| 8 | Evaluate fairly | Partially operational |
| 9 | Reject harmful changes | Reporting only |
| 10 | Preserve verified improvements | Manual |
| 11 | Institutional memory | Partially operational |
| 12 | Detect deterioration | Machine: partial. Profit: **missing** |
| 13 | Improve individual books | Reporting only |
| 14 | Improve across regimes | Reporting only (no day-level tag) |
| 15 | Check adopted changes keep working | Conceptual |
| 16 | Prevent repeating failed research | Partially operational (exact titles, display only) |

**The next 100 sessions, left untouched**

- **Genuinely learned:** about 100 paired daily differences per challenger, never pooled; about 400 live trades with costs by book; rolling leak and machine-health figures; Shadow 24 changed-day tallies; the S/R paper book's journal. All descriptive.
- **Automatically improved:** nothing. No rule, book, pool, exit or live account changes without the owner's decision and a developer's edit.
- **Unchanged:** the live pair, every book's logic, the 24 Shadow rules, the ledger text, the six tests, and the absence of new hypotheses. The same five challengers would run in Rounds 2 to 5, including ones that failed.

---

## 10. Dashboard

| # | Can the owner tell within seconds… | Answer |
|---|---|---|
| 1 | Is today's result trustworthy | Yes at a glance |
| 2 | Profit booked | Yes at a glance |
| 3 | How much rests on estimates | Count at a glance; rupees buried |
| 4 | Profit surrendered | Buried; three different figures on three tabs |
| 5 | Trades to investigate | After opening the fold |
| 6 | Expensive entries | Buried in text |
| 7 | Books deteriorating | No |
| 8 | Modifications helping | After the fold |
| 9 | Modifications doing nothing | After the fold |
| 10 | Problem regimes | Buried |
| 11 | Scores with proven value | No |
| 12 | Misleading scores | No |
| 13 | Missing information | Count at a glance |
| 14 | Stale data | Yes, until the page is left open |
| 15 | Abnormal latency | Buried in text |
| 16 | Rising gaps | Buried |
| 17 | Progress since last session | No |
| 18 | Research priorities | After the fold |
| 19 | Tried and rejected | Buried |
| 20 | What needs the owner's attention | No single list |

**Five at a glance, five after a click, five buried, five not at all.**

- **Words per tab:** Findings 190, Challengers 60, Trades 110 (740 open), Evidence 400 (2,250 open), Shadow 24 about 1,700, Ideas 570.
- **No text under 12 px.**
- **Interim results:** hidden on the Challengers tab and the strip. Not hidden on the Shadow tab, in one trade's text ("Below 20 % in Pair, 20 % plan, Pair + floor"), or in the nightly scorecard file. "Presentation discipline, not access control" is honest about files and overstated about the screen.
- **Serious and trivial warnings share one amber "N to check"** inside a closed fold. Amber is the everyday state, so it will stop being read.
- **Screenshots:** all six exist; the `days` and `reviews` folders are empty.

---

## 11. Performance and operational safety

**"No engine file changed" is true. It proves nothing about speed**, because nothing has been measured on the new code.

| Figure (28 Dec) | What it really measures |
|---|---|
| 194,165 cycles; 3,400 over 300 ms (1.75 %) | Engine step time. My "3.3 % for three hours" is the same data for hours 12–14; both are right |
| Peak 1,068.26 ms | One sample. 24 Dec peaked at 1,531 ms on a good day |
| 4,250 gaps | Publications the evidence recorder missed, 876 of them while it was down. Not exchange ticks |
| 137 age rejections | Late publications mixed with laptop clock skew |
| 10 recorder restarts | Cause unknown |
| 231.57 s under guard | An upper bound set by the journal's 20-second cadence, and only while the live account was flat |
| 8.30 looks a second | The closest thing to missed looks. Not tracked by the health check |

**Extra work in market hours from ChatGPT's changes**

| File | Process | Extra work | Risk |
|---|---|---|---|
| `dashboard_anchors.py` | Observer, about once a second | One identifier per option row, 1–2 KB more per packet | Very low |
| `insight-flows.js`, `insight-model.js` | Browser and recorder | Off-band held seconds are now scored | Low for CPU; the recorder has a 96 MB limit and restarted ten times |
| `gateway.py` | Gateway | One file stat | Negligible |
| `run_apex.py`, `ER` | Launcher, before the engine exists | First start hashes 149 files, 2.57 MB | Tens of milliseconds, unmeasured |

**Two things worth asking about:** four of nine blackouts began at exactly 45 minutes and 5 seconds past the hour, which looks scheduled, not random. And a launcher stopped between 08:00 and 09:14 would start the full review at normal priority into the open.

**Cannot be excluded without a live day:** slow share and speed on the new code, recorder memory when a held strike leaves the band, a fast-moving market with about 150 contracts, all books plus 24 revised and six round accounts together, a mid-session restart, and the shutdown time on a throttled machine.

---

## 12. Test credibility

**Trustworthy**
- The counts: 177 and 98 match the test files.
- The end-to-end test that pushes both saved days through real reconciliation, with only the output folder redirected.
- The stop-date cases and the "ledger survives a failed review" test.
- An older test caught ChatGPT's null-row crash; it was fixed 17 seconds later and the clean rerun post-dates every source file.

**Superficial**
- Archive assertions are values copied from the code's own output (0.22198, 34.958, 5,356, 1,427, 47). They detect change, not error.
- "66 browser layouts" is one script looping 11 widths over 6 tabs, checking overflow only.
- The "killed child" test replaces `publish` with `sleep(10)` and does the killing itself.
- The Python run finished before the last page-code fix; it was called "final".

**Missing**
- The launcher's own start-stamp wiring and timeout branch.
- A real in-round day: both archives predate Round 1.
- The held-strike path from Python through the page to the recorder and back.
- A stale or frozen page in a real browser.

**The data-directory incident.** Tracked files are clean, and the only differences under `data/` are the five intended ones. By inference the cache was `scorecards/read_days.json` and the three files were a 29 December scorecard pair and a round stamp. Journals were not touched. Had the stamp survived, it would have fixed Round 1's first-day mark before the first live session. It can recur: the safety fence checks only at the end of a test session and does not cover ad hoc scripts, which is how the five-file refresh and the shutdown timing were run.

---

## 13. Independent weighted score

| Area | Weight | Score | Points |
|---|---:|---:|---:|
| Financial integrity | 15 | 72 | 10.80 |
| Statistical validity | 15 | 45 | 6.75 |
| Continuous improvement | 15 | 35 | 5.25 |
| Book improvement | 10 | 30 | 3.00 |
| Trade diagnosis | 10 | 40 | 4.00 |
| Scores and probabilities | 10 | 35 | 3.50 |
| Data integrity | 10 | 55 | 5.50 |
| Engine safety | 5 | 60 | 3.00 |
| Dashboard | 5 | 50 | 2.50 |
| Verification | 5 | 55 | 2.75 |
| **Total** | 100 | | **47.05** |

**47 of 100, against 39.** The gain is in accounting honesty, data handling and tests. Statistics moved sideways: one fault replaced by its opposite.

| Separate score | /100 | Basis |
|---|---:|---|
| Engineering completeness | 55 | Much built; little joined end to end |
| Mathematical correctness | 50 | Arithmetic exact; three methods biased by construction |
| Operational readiness | 45 | Untested live, uncommitted |
| User-interface usefulness | 50 | Five of twenty questions at a glance |
| Ability to identify avoidable losses | 30 | Four to six losing trades exist; nothing testable |
| Ability to improve individual books | 20 | One clean case in 24 |
| Ability to discover new opportunities | 10 | No generator exists |
| Demonstrated improvement in profitability | **Cannot yet be established** | Two reviewed sessions; the earlier two-year test found no edge |

---

## 14. Prioritised correction roadmap

**Before the 29 December open (owner's decision, since taken)**
1. Choose which code the 09:15 start runs on. Decided: last night's commit.

**First, small and safe (review layer only, no trading change)**
2. Hash the syntax tree for every hashed `.py` (N-7).
3. Tolerance on the worst-day objection; make "all days estimated" an objection (N-1, N-2).
4. Compare per-unit bids and endpoint rows only in the every-reading check (N-3, N-4, N-5).
5. Add a "delayed" class to Shadow 24 and rename "refused" (N-6).
6. Redact challenger nets from the Shadow tab while a round is open (N-10).

**Next**
7. Flag "print outside bid–ask" and keep it out of the cost total; read the sale-side top size (N-27, N-29).
8. Report the range gate and opening-range exhaustion separately from "no signal" (N-15).
9. Health: add looks per second, absolute floors, and keep alerted days out of the baseline (N-17, N-18).
10. Stamp a review version on each day record (N-19).
11. Rank S/R on points, archive the five with spot and futures (N-9).
12. Panel: redraw the age chip daily, a "given back" tile, one named red badge for severe notices.

**Needs the owner's decision**
13. Whether a touch fill may use a quote that lags the print (N-8). Measurement first.
14. Whether the live S/R table and paper trigger should use the spaced set.
15. `conductor_pl`: replace or re-judge.
16. The 14:45 entry limit.

**Later**
17. A registered test and sample size for adopting or retiring a Shadow revision.
18. A day-level regime tag (expiry, volatility, trend).
19. Write each closed round's verdict into a file the ideas ledger reads.

---

## 15. Questions for ChatGPT

**Round and statistics**
1. `ER:194`: why byte-hash 148 files when lines 196–200 show the syntax-tree route? Your `config.py` comment edit changed its digest.
2. `ER:420`: what justifies zero tolerance, and what flag rate under no difference did you measure?
3. `ER:424`: when `priced` is empty why is there no objection, and why is `execution_unverified` not a guard note?
4. `ER:416`: Bonferroni is called a "reference" but blocks confirmation. Where is the resulting power disclosed?
5. `EV:373`: how does a Round 1 candidate survive any added row field before Round 2 closes?
6. Which test builds two closed rounds and asserts a flagged pass is absent from `confirmed`?
7. `record-strip.js:31`: why does a flagged candidate read "must lead again next round" when it can never be confirmed?
8. Why are the objection thresholds outside the rule mark?

**Money and fills**
9. At 09:45:32 and 10:14:54 the print is below the recorded bid. Why "unusually expensive purchase" and not a clock disagreement?
10. Does the quote receipt stamp advance on a last-price-only packet?
11. Why does `_entry_quote` ignore `live_sell.top_qty`?
12. How was 25 basis points chosen when recorded gaps reach 2.98 %?
13. `conductor_fd` records no `live_buy`. How is its execution inspected in Round 1?

**Every-reading analysis**
14. Matched moves are bounded at −4.65 % to +5.96 % while dropped pairs reach +96 %. Why require an equal all-in quantity?
15. Why must the path between two valid rows be unbroken?
16. `gatewayBuild` hashes every file under `apex/`. How many sessions will share one hash?
17. Where is the spaced group's tally shown or used?
18. Why pool calls and puts when 93.5 % of rows are exact mirrors?

**Shadow 24**
19. n06's two vetoed contracts were re-bought 11.4 s and 20.0 s later. Why "refused" and "avoided"?
20. What independent check exists on `execution_timing_rs`, given it is the remainder?
21. Why are `conductor_fo` and `fade60` two "worse" results on one refused trade?
22. What number of changed days, and what test, would adopt or retire a revision?

**Diagnosis**
23. `spot_dual` took the 12:25 pullback and `spot_dual_rg` did not. On what evidence is there "no silent gate"?
24. Three of five challengers can never trade inside a live-flat period. How can the idle median ever be non-zero?
25. Where do "three marks" and "three seconds" come from when 6–17 % of bid gaps exceed 3 s?
26. Why is a five-minute clock bucket a "market moment" when it flips the 24 December sign?
27. What runs at 45 minutes and 5 seconds past each hour?

**Scores and ideas**
28. Why does the held leg add 0.40 to flow quality when it can never vote?
29. Why rank S/R on `(pos−neg)/quality` when the ranks sit at 23–26 % coverage?
30. All 20 ranked S/R readings have an empty follow-up. Was that seen before claiming later bids are retained?
31. What supports "put additions favour calls" intraday?
32. Why does the 15/5/1 sequence earn 4 points and location 11?
33. State the grade rule in one sentence fit for the screen.

**Tests and operation**
34. Which three files did the early launcher test create, and was a round stamp among them?
35. Was `EV_SNAPSHOT` set for `browserfinal.txt`? Where are the scripts behind `shutdown.txt` and `verifiedreports.txt`?
36. How were the sealed 24 and 28 December day records replaced when `publish` refuses that?
37. What caused the ten recorder restarts?

---

## 16. Final owner assessment

1. **Has ChatGPT addressed every material criticism?** No. 10 of 35 are fully resolved, 20 partly, 1 wrongly.
2. **Which of my criticisms were wrong?** Ask size "not recorded"; the 1,422 count; B2 failing "only" one test; the 1 % forecast for `conductor_pl`; and calling ₹5,356 a cost. "Impossible on every trade" was too absolute, though right in substance.
3. **Defects that could cause significant losses?** None directly: the review layer places no trades. Indirectly, a challenger adopted on a lead built from estimated fills (N-2, N-8).
4. **Defects that could make paper results misleading?** Touch fills priced off a lagging quote (N-8); all-in quantity booked at a top size covering 20–86 %; Shadow 24 "avoided losses" that were not avoided (N-6); S/R ranks from thin evidence (N-9).
5. **Defects that could cause operational failure?** The byte-hash mark dropping days after any comment edit (N-7); confirmation silently voided (N-11); a lost day file laundering a flag (N-20).
6. **Defects that could raise engine latency?** None proven. Unmeasured: recorder memory with off-band grading, and a pre-open review overlapping the open.
7. **Can the owner trust the dashboard?** For booked profit, the estimate count and report age, yes. For scores, Shadow 24 results and "missed opportunities", no.
8. **Can the owner trust the scoring system?** No. Nothing shows any of the seven readings predicts anything, and the new check cannot show it either way.
9. **Can the owner trust the challenger evaluation?** To stop a lucky challenger, yes. To recognise a better one, no.
10. **Can the architecture produce genuine progress?** Not by itself. It measures and remembers; it does not generate ideas or change anything.
11. **Does ChatGPT's work justify confidence?** In its arithmetic and candour, yes. In its methods, partly: three were built carefully on a biased design. Its claims about tests ran ahead of the evidence in four places.
12. **The single most important missing piece?** A fair, adequately powered test that can say a change is better, including for runner-type edges.
13. **What to correct first?** N-7, N-1 and N-2 together, before Round 1 has many days in it.
14. **Evidence needed before claiming more profit?** A registered round in which a named change is ahead on fills verified by depth, then ahead again; plus the two-year result, which found no edge, shown beside it.
15. **If this were my own capital?** That almost every reported rupee rests on best-quote estimates for a quantity the top of the book did not hold, and that the system has no means yet of finding out whether that flatters or hurts it.

---

## Not verified

- No test was run, so every "passed" is ChatGPT's saved output, tied to the files only by timestamps.
- Whether quote or print was the stale side on the two wide buys: needs the raw feed.
- The NSE holiday circular.
- The new held-strike path, the launcher's stamp and timeout branches, and all timings on a live day.
- Shadow 24's own counter of 12 interruptions, and whether the range gate was the logged reason at 12:25 (inferred from a one-parameter difference).
- The statistical runs use assumed distributions.
