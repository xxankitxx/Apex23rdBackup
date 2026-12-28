# Review 2 of 5 · Live buyer evidence for ideas 3–6

**Release decision for this scope — live acceptance remains open.** The active source and the candidate differ. The candidate adds useful tools, but it can still lose the exact premium when the position moves away from ATM, pass off old OI as fresh, and replace a newly failed depth check with an earlier grade. These can affect what the buyer sees precisely when a trade needs attention.

This is a two-pass static review of the inherited requests, both 167 reports, Doc 168, the working files and the supplied `research/release168/live-evidence.patch`. I reconstructed the relevant candidate source in memory and traced its inputs back to the producer. No changes to trading code, test runs, replays, tape access, market calls, live probes or deployments. No new market observation is claimed. A replay remains prohibited through 24 December at 16:00 IST. Nothing here schedules or authorizes one later.

## What actually happened and what remains unproved

- Doc `167_LIVE_UI_PROMPT_AUDIT_22DEC.md` lines 152–159 and 208–266 record the requested scope. At 10:38:26 all ten hero quotes were present and both 25,350 depths were missing. A quote cannot substitute for depth. The observation alone does not identify the network or broker cause.
- Doc `167_LIVE_SESSION_TEARDOWN_22DEC.md` lines 284–299 records 33.1% coverage at 10:34 and sketches a plausible ceiling of 74.5 in one configuration. That ceiling uses an assumed reaction density. Treat it as an illustration. The maximum remains unmeasured. Its line 76 reports 77/180 independently priceable trades across books. Neither count measures how often this user saw a score.
- Doc 168 lines 25–37 and 125–132 correctly separate delivery, rendering, viewport and market evidence. A component may have a valid score while the whole score lacks the 75-point minimum or a full-size top bid. A full score can still be mixed pending chart confirmation. In `insight-model.js` 33–50 these are separate tests. A UI showing only one grey state destroys that distinction.
- The user's older requests include all-in long options only, fewer non-movers, retained runners, timely booking, evidence for 10/20/30% claims, clear contemporaneous trade commentary and actual costs. These panels are diagnostic. A new panel cannot prove better entries, exits, loss reduction, preserved winners or daily profit. Existing requests to preserve sizing, decision windows, champion and comparison routing remain binding.

## Review ledger

Paths below use `apex/static/`, `apex/engine/` or `apex/`. **C** means the candidate text after the supplied patch. Unchanged files use working-tree numbering. **S** means the narrowly stated calculation or display has a defensible source path, conditional on valid inputs. **P** means partial or a specific defect. **—** means no source path satisfying that item was identified in the reviewed dashboard. No partial credit.

| ID | Acceptance item | Working | C | Source, limitations and check below |
|---|---|:---:|:---:|---|
| 3a | Signed queue response on target, other premiums and futures with shared simultaneous moves reduced | S | S | `insight-flows.js` 103–177, 360–378. Check A |
| 3b | Exact eight and held premium have matched, receivable depth across ATM changes | P | P | `feed_breeze.py` C779–863, `engine_main.py` C1197, 2120–2130. A |
| 3c | Both sides' abrupt changes, order counts, refill and price reaction without false execution attribution | P | P | `insight-research.js` C133–170, `session-panel.js` C132–139. B |
| 3d | Bank Nifty and selected stock futures with persistent defended-level evidence | P | P | `feed_breeze.py` 448–486, `dashboard_anchors.py` C241–293. B |
| 3e | Held profit-at-risk and deterioration relative to the best observable exit | — | P | `insight-research.js` C373–392. G |
| 4a | Net active-expiry changes from separate receipts at fixed matched strikes | S | S | `insight-flows.js` 31–61, 183–252. C |
| 4b | Up to three OI concentrations each side with both rights and change, no extra points | S | S | `insight-flows.js` 213–225. C |
| 4c | Dated near, next, monthly changes including overlap and roll handling | — | P | `insight-research.js` C172–222, `feed_breeze.py` 494–505. C |
| 4d | Conditional writer stress by strike with credible premium and OI timestamps | — | P | `insight-research.js` C413–419. C, G |
| 4e | Sustained pressure, migration by moneyness and validated exhaustion | — | P | `insight-research.js` C211–221, 385–389. C, G |
| 5a | Independent time-varying tested support and resistance, signed difference | S | S | `insight-levels.js` C109–274. D |
| 5b | Separate additional retest histories for fresh spot, sister, futures and cash observations | — | S | `insight-levels.js` C537–553, `insight-research.js` C232–251. D. Actual 50-name availability remains unproved |
| 5c | Causal 30-minute plot with real markers, gap and identity handling | — | P | `insight-research.js` C420–428, `session-panel.js` C103–125. D |
| 5d | Research record through silence, including instrument, reasons and tested level changes | — | P | `session_evidence.cjs` C54–84. D |
| 5e | Contract-specific net room and 10/20/30% needs with timing, friction and uncertainty | P | P | `premium_plan.py` C17–81, `insight-research.js` C92–132. E, F |
| 6a | Relative wing IV pressure as one explicitly bounded directional input | S | S | `insight-flows.js` 262–344. F |
| 6b | Named, hypothetical same-expiry stress table with disclosed signs, shifts and missing legs | — | S | `insight-research.js` C59–90, `session-panel.js` C150–152. F |
| 6c | Protection, adjustments, matched calendars, hedges and plausible seller vulnerability | — | P | Same files, plus C195–222. F |
| 6d | Eight independent buyer comparisons reconciled to executable cost and support | P | P | `insight-model.js` C96–112, `insight-research.js` C354–372. E |
| 6e | Frozen pre-trigger, peak and current net assessment, deterioration reason and auditable close | — | P | `insight-model.js` C142–158, `insight-research.js` C280–315, 373–405. G, H |

**Coverage of this review** is 20/20 scoped items plus 6/6 supplied equations considered below. **Source delivery** is 5/20 working and 7/20 candidate under these strict criteria. The candidate has 13 partial items. This counts complete rows equally and measures source coverage only. **Live acceptance of this candidate** is 0/20 independently established here, 20 open. That states the proof boundary, without inferring twenty live failures.

## Second pass — attempts to disprove failures and concrete repairs

### A. Pin the right contract while preserving the eight

The original shortfall is plausible even with a perfectly functioning feed. The normal depth band extends three strikes either way. The candidate adds up to eight optional quote-to-depth promotions and checks recorder health. This improves coverage. It does **not** establish that the requested set equals the displayed set.

- In C `feed_breeze.py` 845–859 the centre is rounded spot. `engine_main.py` C1166, 1197–1204 chooses the nearest strike to a synthetic forward. Consider a normal band centred at 25,000, rounded spot of 25,050 and engine ATM of 25,100. The new requests reach the 25,150 PE while the second ITM displayed put is 25,200, beyond normal depth. A successful subscription response also does not prove the first usable book arrived. C784–795 can return early on unchanged centre or historical error totals. Increasing the feed load blindly risks the primary stream.
- While holding, `engine_main.py` C2923–2942 still publishes only the moving hero band. `insight-model.js` C98–105 needs the exact hero for essential evidence. `insight-research.js` C354–365 filters the same array when held. Even a fully populated depth context cannot restore that missing quote. A strike may also leave the eight before it leaves the ten heroes, dropping its chart confirmation at `insight-levels.js` C400. C `session-panel.js` 172–173 claims eight premiums but counts `d.rows`, which may be 1/1 or 0/0 when held. C182–186 similarly shrinks the common-time table.
- Repair the display with a separately keyed held quote and mark from existing copied rows, preserving engine hero selection. Validate expiry, right, strike, generation, quote, model and book independently. Keep a fixed requested-eight set plus a distinct held row if outside. Separate desired, registered, requested, first received, fresh, matched and full-size counts. Never manufacture a missing leg or relax the top-bid rule. Propagate the actual engine ATM to coverage accounting. Keep promotion outside packet callbacks, bounded and subordinate to normal feed work. Require measured performance before deploying additional subscriptions.
- **Check** both directions through offsets −4 to +4, different spot and forward rounding, reconnect and a held option moving out and back. Eight stays the denominator. The held row retains its identity or gives its exact reason for missing data. Confirm the reader observes fresh depth on each key and never awards the same contract twice.

### B. A quote change can have multiple explanations

The existing 30-point queue factor allocates 40% to the selected option, 35% to peers and 25% to futures. It uses a ten-second change in quantity and order imbalance, volume growth, and agreement of bid and midpoint movement. It removes a common same-direction premium response at each strike. A steady queue can correctly score zero.

C `bookEvents` picks the larger **fractional** side first, then checks whether that price stood and whether size was large. A changed-price bid can mask a qualifying unchanged-price ask. It compares top size to total order counts over up to five levels. A newly visible deeper level can change that count without affecting the top. A single retained pulse per instrument cannot establish repeated defence. C `dashboard_anchors.py` 251–253 also discards a recent valid quote and depth if no fresh print is available. A quiet defended book may vanish before a print.

**Repair and check** each side at its own price. Show top-level order change separately from five-level totals, retain the side and price through depletion, refill and subsequent response. Keep unconfirmed disappearance distinct from volume coincidence and repeated defence. Separate quote, ladder, trade and cumulative-volume clocks. Show fresh queue observations while withholding movement confirmation when trade input is stale. Include Bank Nifty and each subscribed heavyweight as named context with coverage. Keep one directional vote per underlying event. Test simultaneous sides, shifting best, unequal level counts, no volume, a reconnect and repeated refills. Never claim a specific fill, person, participant or intent.

### C. The OI score and the new term evidence use different clocks

The original REST score freezes the centre per receipt, matches both rights over up to 21 strikes and requires the centre plus two others. It nets each side first. Re-centering one receipt cannot create flow. These protections are useful. The new term evidence uses the streaming table.

**Critical failure path.** `feed_core.py` 206–223 updates last-trade and receipt times but overwrites OI only for a positive value. If the next packet reports zero, malformed or missing OI, the old positive value can survive. C `dashboard_anchors.py` 251–259 assigns the current **trade time** to that surviving value. C `termView`, `termChanges` and `distress` then treat the value as fresh. An old 100 with a newly reported zero can be displayed as fresh 100. A legitimate fall to zero is also lost. This finding does not invalidate the separate REST score.

**Repair** preserve the clock of the raw OI field or use an independently dated paired source. Distinguish absent, malformed, zero and positive values according to the feed contract. If no trustworthy clock is available, label contextual OI unverified and withhold change, migration and distress claims based on it. Keep same-strike dates explicit and show both available and matched counts. Current totals in C181 and changes in C183–187 can cover different strikes. Never compare totals alone as migration. Date deduplication exists, but `add_options` subscribes only the two weekly expiries. A distinct monthly label supplies no monthly data. Expose the unsupported date and overlap explicitly.

**Check** fresh trade with old OI, genuine zero, stale leg, repeated packet, one-sided change, coincident next and monthly, distinct monthly absent, moved centre, and a one-leg transfer across strikes. Show same-strike and same-moneyness views separately. A premium bid above the earlier ask plus declining OI is consistent with multiple causes. Show evidence, persistence and expiry without identifying a trapped writer.

### D. Preserve what was knowable at the time

C `insight-levels.js` 109–205 uses width, departure, retest, escape, travel, delay, age, distance, count and confirmed swing shoulders. Futures own 60% and each option 5% of the 15-point budget. One test on one side of one option can add at most 0.1875 points. Cross histories survive in a separate bounded map. They add no extra vote.

C `insight-research.js` 420–428 saves the first reading in a five-second bucket at the **start** of the bucket. A reading at 10:00:04 can appear before a trade at 10:00:02. A subsequent test at a different price may be connected to the previous zone as though it were the same. The 30-minute series covers futures alone. C `session_evidence.cjs` 65–76 records the last bucket and selected fields, omitting the per-instrument level identity, OI clocks, pulse details and scenario inputs needed to reconstruct why the display changed. Recent markers partly rely on the last 25 trades.

**Repair and check** store observation time, pivot confirmation time, immutable level identity, side, strength, covered weight and change reason. Break a trace on replacement, expiry, gap, reset or unknown values. Keep a visible overview with instrument drill-down. Log bounded change records including periods without entries and explicit truncation counters. Test an observation after a marker in the same bucket, distinct consecutive barriers, restart during a gap and missing data. A later observation must never appear earlier than its own time.

### E. Explain all-in costs and why an otherwise attractive row disappears

C `insight-model.js` 97–102 uses rounded paper capital from `paper.py` 167 and the best ask. C `priceCandidate` 100–115 then sweeps the asks and rejects a debit exceeding cash. `summit_entry.py` 110–157 already solves a different question, maximum fee-funded whole lots subject to evidence of depth. `summit_net.py` C47–60 uses its own carried balance. The paper and fee-funded quantities can legitimately disagree.

For example, at ₹100,000, a ₹102.55 offer, 65-unit lot and a single fee slice, 975 units cost ₹99,986.25 before fees. The displayed fee convention adds about ₹68.64. The comparison refuses the row. With adequate depth, the maximum fee-funded quantity is 910. This hypothetical calculation illustrates the affordability boundary. A thin book alone is never a reason to accept fewer units.

**Repair** label the paper quantity, maximum fee-funded quantity and carried-cash status separately. Preserve observed paper fills and all-in rules. Use full-precision cash and one parity-tested fee schedule with dated slice limit. If account carry is unknown, clearly isolate any paper-only scenario. Show the top-bid condition separately from the five-level liquidation estimate. If a grade requires the top bid, a five-level sweep alone cannot qualify it. Check cash just below and above a lot boundary, price steps, a split-fee boundary, insufficient depth, unknown carried cash and both sides of the spread. The coefficients in the repository are modelled charges. Actual invoice parity remains open.

### F. Targets and seller scenarios are sensitivities

The Greek clock correction in C `premium_plan.py` 50–56 is consistent with `greeks.py` 157–159 and `summit_entry.py` 321–323. Multiplying session theta by 375/1,440 converts it to elapsed-minute units. Vega is per IV point. Exact-instrument lookup is an improvement.

C `premium_plan.required_move` still uses an unbounded quadratic. For a favourable delta magnitude 0.8, gamma 0.01 and premium shortfall 40, its root is 40 underlying points. Delta would reach 1 after 20 points, yielding 18 points of premium. Capping the slope at 1 requires 42 points. The repository already implements this in `summit_entry.required_points` 38–52. C `insight-research.js` 39–58 bounds the five-minute calculation. The 15-minute gross, five-minute net and three-minute engine calculations answer different questions. Keep their horizon, clock, fees and limits visible. Do not silently equate any with the probability of a runner.

The proposed room calculation projects to a tested futures obstacle. When a premium ceiling is absent, C123 uses infinity. A missing obstacle is unknown. Mark that limitation, show which obstacle binds and flag targets beyond it. The local expansion cannot guarantee an obtainable future exit or a persistent spread. Neither scenario function checks whether its horizon survives the configured expiry close. `greeks.py` 43–47 floors model time on expiry day. Preserve the market schedule. Restrict the displayed scenario to a feasible horizon or mark it unavailable, without blocking trading.

C59–90 defines twelve plausible positions, including ratios and a one-time initial delta hedge. The calendar is separately measured. The scorer still awards only relative wing-IV points, after centre, local smile and spread adjustments. Stress counts use overlapping scenarios. Keep them outside the score. For a buyer, expose which leg is adverse, where protection starts, assumed premium basis, missing legs and changes in net exposure. Use bounded local repricing checks for verticals and butterflies. Suppress or flag scenarios inconsistent with the displayed width and assumptions. Test wrong-side delta, stale model, no premium barrier, both IV directions, zero gamma, very close expiry, missing wings and hedged versus unhedged signs. Keep empirical target odds unknown until validated separately.

### G. Giveback can start before a warning and persist below entry

C `insight-research.js` 373–392 compares the best full-size bid with paid entry before charges. Queue reversal and exhaustion require the current gross bid to remain above entry. A move from a profitable peak to below entry can suppress those warnings. An unchanged gross bid above entry can still be a net loss. A drop in weighted points can reflect lost coverage. The existing warning says before charges where applicable, which is appropriate but insufficient for this request.

Show independently the gross bid, modelled net liquidation, net peak, drawdown, time since peak, covering hypothesis and opposing evidence. Compare the same valid inputs at peak and now, report lost coverage separately and keep a reversal visible through a net loss if evidence remains valid. Freeze the exact trade, including trigger and account identity. Preserve unknown when no valid book exists. Check old winner back below break-even, a fee-only loss, missing book followed by recovery, a flat non-mover, and re-entry. A supplemental first sampled aligned exit in C280–315 must remain independent of carried P&L. Capture the first qualifying observation or a reason. Never search later for a better price.

### H. A fresh page can still select an older grade

C `insights.js` 352–364 computes a current tab frame then calls C `session-panel.js` 43–65. The latter checks identity, quantities and a 2.2-second snapshot age, but does not recheck the selected book or current essential evidence. A qualifying snapshot with book age 2.8 seconds can replace a fresh tab failure one second later, when that book is already 3.8 seconds old. The timestamp is displayed. It does not restore validity.

Keep earlier observer analysis as a stamped reference. Current invalid, missing or reduced depth must immediately withdraw the affected current qualification. Revalidate source-specific ages and identity at selection, or show the current tab and observer as separate observations. Never splice historical scores and new components together. Test unchanged trade identity and same quantity with a vanished bid, crossed book, quote expiry, reconnect and a newly valid book. Include a PE selection while flat. The aggregate observer counters follow ATM calls or held positions only.

## Six supplied microstructure equations

| Model | Defensible treatment and required check |
|---|---|
| Almgren–Chriss | No scheduling policy in this scope. A benchmark would need a defined execution trajectory, volatility and impact inputs. Preserve all-in orders unchanged. |
| Avellaneda–Stoikov | Reservation-price scenarios require an explicit inventory and risk assumption. The displayed queues do not identify dealer inventory. Omit any directional vote. |
| Kyle's lambda | C `insight-research.js` 253–278 estimates an empirical slope from sampled signed cumulative-volume increments. The last price can represent only part of that volume. Retain a proxy label, require fresh reference quotes and report unknown direction and rejected counts. |
| Square-root impact | An additional sensitivity needs matched volume and volatility horizons, units and a calibrated impact coefficient. Do not charge the same observed ladder cost twice. |
| Glosten–Milgrom | Avoid publishing an informed-trader percentage from the spread. Entry assumptions and value range are unavailable. Display the observed spread and subsequent mark change separately. |
| Roll | C268–272 correctly requires negative covariance. Changes on opposite sides of a skipped interval can still become adjacent after filtering. Form lag pairs only within uninterrupted valid segments, require sufficient valid pairs and show unavailable for nonnegative covariance. |

Two sampled diagnostics are present in the candidate. None of the six has independent live validation in this review. The four deferred models should remain outside the score without the necessary data and assumptions.

## Evidence required before changing this assessment

1. Source fixes above and isolated correctness checks after close. The candidate fixture in `research/design157/live_session.cjs` C23–55 and 155–172 includes useful sweep, fee, matched-date and DOM assertions. It cannot prove what appeared in a real held trade. I did not execute it.
2. On the normal app, record one bounded, time-aligned chain from source to visible result for each factor. Include the eight exact contracts, any additional held key, valid and missing reasons, weights, grade, age, rendering status and recovery. Preserve the previous dashboard mode and an independent conductor comparison even if one scoring module fails.
3. On a real held position, compare the immutable pre-trigger explanation to the same trade's peak, current and close, including costs and missing inputs. Capture the source book and each eligible peer's supporting, opposing, neutral or unavailable state independently. No real trade means the held path remains unverified.
4. Compare engine timing distributions and recorder state under comparable live conditions, including backlog, packet errors, drops, desired versus observed instruments and publication gaps. Missing telemetry is unknown. Observer sampling cannot prove the broker delivered every tick. No replay or additional live client is required for these observations.

No weekend performance result, forced-cover identification, guaranteed profit, loss reduction or tomorrow-morning readiness follows from this static review.

## Third pass · Can an individual second-ITM contract survive a 50-point ATM change?

**Yes for an observed sale estimate when the exact ladder still exists in the candidate observer. No blanket guarantee for the queue score.** The distinction matters in both directions. With ATM 25,000 a second-ITM 24,900 call leaves the ten heroes when ATM rises to 25,050. A 25,100 put leaves when ATM falls to 24,950. The opposite change makes the same contract first ITM. Separate a retained position from a newly desired second-ITM contract whose book was never subscribed.

### The overlooked source

C `dashboard_anchors.py` 241–293 processes stable front-expiry options from an already copied table. When accepted, it publishes the exact `terms[expiry][strike|right]` quote and `depth[strike|right]` ladder, even outside the ten heroes. Top size is already limited by quoted size. C313–336 rejects torn or mismatched snapshots. This source exists only when the observer supplied it. A quiet or stale print, absent book, unstable row or missing observer can still leave no estimate. Unpatched working source alone does not provide this new context path.

C `engine_main.py` 2972–2985 allows the position's last price to fall back to an older mark or entry. A mark, live P&L, historical best premium and current full-quantity exit price are distinct. Never substitute one for another. The held Greek dictionary is separate from the quoted row. Without a matching fresh model, withhold projected room even if the current bid can be priced.

### Minimal change to consider after close

1. In C `insight-research.js` 347–366 add a held-only lookup after normal selection. Keep `contextSources` checks. Use the exact validated `s.pos.key`, right, strike, front expiry, trigger, fill, quantity and source. For a position outside the hero band, allow a fallback **only** when no matching raw hero exists. A present but stale, conflicting or duplicated hero must remain a failure. Keep an explicit held row with a reason even when unpriced. Never append it to the eight, `byKey`, the scoring inputs or the seller stress list.
2. For the fallback require a fresh exact quote tuple, matching ladder receipt, finite uncrossed prices and matching two-sided tops. For **both** normal and fallback held rows, require quote receipt and depth receipt independently at or after fill, no later than the producing snapshot, and no more than three seconds old at display. A new publication can contain a ladder from before entry. C100 and C379–383 otherwise allow a fictitious post-entry peak. Preserve receipt times on the returned row and expire stale current estimates in C `session-panel.js`, even when its outer snapshot remains admissible.
3. Reuse the validated full-quantity bid sweep and fee path at C92–112. In the fallback supply only the independently verified quote fields. Mark projections unavailable without a fresh matching model. Pass the resulting held row to the existing peak and giveback logic. Disclose top size, swept average, exact quantity, observation time and a separate net liquidation estimate. A first level of 65 at ₹100 plus 65 at ₹99 covers a 130-unit exit at ₹99.50 before fees. The top bid alone still covers only half. `insight-flows.js` 121–132 requires a full top bid and matched ten-second response for essential evidence. A successful sweep cannot grant those points. The peer budget stays unchanged.
4. Keep the original pre-trigger capture in C `insight-model.js` 142–154. Retain its exact key and timestamp across ATM changes. Missing pre-trigger evidence must remain missing. The supplementary exit already looks up the exact contract from the depth history in C `insight-research.js` 280–315. Preserve the first eligible post-decision observation and the five-second ceiling. A thin first eligible book cannot be replaced by a later better book. No estimated value flows back into booked P&L or carried balance.

**Falsification cases for after close.** Move ATM one step in both directions for both rights. Require the original contract and original fill in each case, including on return. Mutate only the neighbouring strike and confirm the held estimate is unchanged. Remove the book, retain only a stale quote, supply the wrong expiry, repeat a hero, change generation, and provide a pre-fill ladder at the first post-fill publication. Each must withhold the affected estimate and never advance the peak. Confirm that a thin first level and sufficient deeper levels can yield a sale estimate while the essential score remains withheld. Check an insufficient entire ladder, a pre-decision exit observation, a same-key re-entry, and the first fresh frame after closing. Compare all six component points and the frozen entry before and after the isolated pricing change on identical inputs.

**Latency boundary.** This proposal adds a bounded lookup and at most one five-level sweep to the existing observer, with small display metadata. It requires no engine callback, extra feed or additional vote. It cannot guarantee zero system-level contention. The candidate's separate optional subscription feature can add network and packet work. Its performance must be measured independently. A missing exact ladder cannot be recovered by an observer-only change.

**Third-pass score** covers 7/7 checks in source review — exact identity, pre-trigger capture, held valuation, risk and peaks, post-decision exit, top versus sweep, and latency isolation. No market or runtime checks were run. The implementation and live scores above remain unchanged.
