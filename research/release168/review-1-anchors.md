# Review 1 · Will the AVWAPs and the 50-stock reading be usable in a trade?

**Decision for the lead reviewer**  Both are partial. The formulas have identifiable inputs, caps and explanations. The proposed patch can still lose views precisely when a trade opens, and a healthy producer file can contain unusable anchors. No observed candidate session establishes correct flat → held → exit behaviour, 50 continuous names, zero extra latency, zero missed ticks or an improvement in realised profit.

This review used the inherited user requests, both 167 reports, Doc 168, the saved passive measurement summary, source and the text of the proposed patch. No market files, broker sessions, historical replay, tests or UI processes were used. References below refer to the candidate line numbers unless indicated. The patch was read as a proposed overlay. It is not evidence of what a running process loaded.

## What the incident establishes

- Claude’s 167 teardown lines 48–69 recorded an AVWAP on 17 of 147 observations and zero independent names in 18 reads during one morning period. Doc 167’s prompt audit lines 179–186 records a 25,600 PE legacy reference while the eight-chart grid’s second ITM put was 25,550 PE. A different centre and a fallback to a strike with history can produce that disagreement.
- The existing passive summary `research/release168/passive-live-check-22dec.json:4–35` shows 50 resolved and 50 stamped at both checks. At 11:57:08.817 only 12 were within the five-second window. At 11:57:46.821 there were 27, representing 72.16% of dated weight. The file was recent and all 50 stamps were at most 15 seconds old at the second check. These are two independent-feed readings. They measure neither primary fallback coverage nor valid 60-second pairs nor the owner’s browser.
- Doc 167 lines 192–206 records 23 primary equities at 10:38. The earlier 14-stock concern, 23 primary entries, a list of 50, and the smaller population actually scoring describe different stages. A five-second filter does not tell us whether upstream delivery, local scheduling, symbol mapping, packet rejection or sparse trade activity caused a gap.
- Score sensitivity matters. If precisely those 72.16 weight points had valid one-minute pairs, with no older matches or fallback, stocks could supply at most 20 × 0.60 × 0.7216 = 8.6592 points of coverage. This is an illustrative upper bound under those conditions. The real coverage at that instant is unknown.

## Pass 1 · trace the two decisions

**Chart question.** For a proposed call, show futures direction, the completed opposing put sample under its own previous trading day’s 09:15 line, then the chosen call’s five-minute touch/reclaim and next one-minute extension. Invert the sequence for a put. Keep disagreement and absent evidence visible. A bullish future does not certify a premium bounce. Wait-state commentary belongs on the display. It cannot become a trading restriction without a separate decision.

- `apex/dashboard_anchors.py:17–61,164–239` blends cumulative turnover and quantity for the exact expiry and key. D−2 needs all three sessions. The prior futures fallback uses one-minute typical price and volume. The actual close archive is a near-close snapshot updated in a short pre-close window. It cannot be called an official final print. Preserve which source and which observation time each prior leg used, especially around expiry and missing next-week records.
- `apex/option_swings.py:17–56,72–104,148–228` selects a local high and low using two completed shoulders, prominence, departure, volume, recency and, in the proposal, a structural-break bonus. A pivot is known three minutes after its start. Resetting through a missing sample is deliberate. Even with an uninterrupted start at 09:15, the earliest complete ordered 15/5/1 sequence is 09:36. Later starts need the next aligned complete block. A one-second observation cannot rule out a wick between observations. Show “sampled” and the through-time in the compact readout.
- `apex/static/insight-levels.js:277–431` budgets at most 8 points to the eight premiums, 4 to ordered pairs and 3 to futures. The premium grid uses ATM, first and second ITM and first OTM per side. One chart deduplicates near-identical line prices by tick. Common-time anchors are context. The legacy pair can choose a substitute. A held option outside the grid needs its own named row and an explicit “outside scored set” label. It must never silently inherit the ATM test.
- `apex/static/insight-stocks.js:102–127,185–236` assigns stock returns to nonoverlapping 1, preceding 4 and preceding 10 minutes, with 60/25/15 shares. The sign reverses for puts. Weighted return in index basis points equals weight in percentage points × percentage return. Sector aggregates and previous-close returns receive no extra votes. `insight-model.js:14–51` multiplies the normalized reading by quality and budget. A normalized +100 from few inputs is not 100 points of support or a success probability.
- `apex/breadth_live.py:17–31,66–136` uses a 25 November roster and 21 December verification metadata. The proposal’s cash reference is a volume-weighted average of **accepted one-second closes since the displayed start**. It is neither a complete 09:15 series after a late start nor an exact trade-level average. No current-session weight retrieval or proof of the provider’s volume convention was examined.

## Pass 2 · break the apparent success paths

### 1. The common-event charts shrink during the holding

`apex/static/insight-research.js:358–370` limits the execution scenario rows to the held strike when occupied. `session-panel.js:181–186` uses these same row keys for the common-time table. A valid eight-chart common result can become one visible chart, or zero when the held quote fails validation. `session-panel.js:172–173` also reports the depth ratio against this shortened denominator. The main AVWAP point calculation still traverses all eight. This is a distinct display failure.

**Repair.** Derive a fixed list of eight exact strike/side keys from ATM and the four roles. Store it once on the observation. Use that list for depth, common pivots and unavailable reasons. Append an outside-grid held contract separately. Keep the execution list scoped to the holding. Render absent anchors with a reason, rather than filtering them away. For compact selection, pin the held leg and its opposing peer above the proximity ranking. Keep other rows in an expandable table.

**Accept when** both CE and PE holdings retain eight labelled rows through an ATM change, one missing quote, close and re-entry. The denominator stays eight even when the execution list is empty. The held row never becomes a ninth vote.

### 2. A current file can conceal a failed anchor sampler

`apex/breadth_live.py:289–306` publishes cash even after a helper exception sets `current=None` for ten seconds. `apex/evidence_recorder.py:28–50` stops its backup on a recent modification time alone. `apex/session_evidence.cjs:24–26,37–41,57` inserts a backup with an empty stock array into the same list. `insight-stocks.js:31–38,64–68` considers the first applicable envelope. An anchor-only backup can displace the dated roster and force a switch to the primary-only weight basis. The candidate’s extra path protects against one form of outage.

**Repair.** Select cash and anchors independently. Reuse the observer’s existing parsed snapshot, validate the nested day, publication, generation, expiry and marks, and signal a bounded backup attempt on persistent invalid anchors during a healthy feed. Never feed the backup envelope to the stock matcher. Cache only validated, dated roster metadata for fallback. Report the actual anchor path. `insight-research.js:456` currently calls any usable context “independent”, including a backup. Do not open a new broker connection.

**Accept when** a freshly updated file with missing anchors continues to supply genuine cash pairs. A stale file with a usable backup supplies only validated anchors. Reader recovery and a new market generation cannot splice candles. Rebuilt sequences show warm-up progress.

### 3. The score and the displayed chart can use different freshness rules

`apex/dashboard_anchors.py:138–160` in source and proposal permits last-trade timestamps up to two seconds ahead into cumulative observations and swing samples. Marks already reject that case. A future-dated sample may therefore alter the next minute’s high, low or timing after the bad mark disappears. `insight-levels.js:303–318,443–466,471–511,524–535` rejects old generations and anchor ages above 3.5 seconds for the score, but the table builder accepts anchors up to six seconds old and does not check generation. Its matrix can be attached to the withheld result. The legacy pivot override checks matching minute, side, expiry and strike but lacks a generation check there.

**Repair.** Use one non-future event-age predicate for marks and timing. Qualify the nested source before producing either a score or a current matrix. Label any intentionally retained last-known level with its own time and exclude it from fresh counts. Require an explicit matching generation for the legacy override or keep the legacy pivot in its own labelled reference display.

**Accept when** a last-trade time one second ahead, an observer frame from the previous connection, a same-minute legacy event after reconnect and a stale price with fresh depth all fail closed individually. Valid sibling contracts remain visible. No old pivot can be promoted to a fresh one by reconnect alone.

### 4. A valid futures event can be too old for its option baselines

`dashboard_anchors.py:101–126` can select a futures event from 90 minutes. `option_swings.py:64–69,202–224` retains only 45 completed bars and needs the pre-event bar. Once the event is 45 minutes old, its pre-event offset is negative. Even uninterrupted data can leave the common table empty. The compact option ranking at `insight-research.js:429–445` also iterates published heroes instead of the fixed role list.

**Repair.** Preserve a bounded ring of 91 completed turnover/quantity endpoints with the exact minute, token, expiry and generation, separate from the 45-bar premium pivot search. Omit baselines across a reset. No additional tick subscription is needed. Expose why a prior endpoint is missing. Show futures’ event time and confirmation time. The premium’s own pivot remains separate.

**Accept when** the same valid common event at ages 44, 45 and 89 minutes uses the correct pre-event baseline. A token change, decreasing cumulative quantity or missing endpoint rejects that instrument only. Check memory and sampling cadence before integration.

### 5. “Streaming” does not describe constituent participation

In the source `apex/breadth_live.py:256–257`, reader death raises. The candidate at lines 281–284 instead preserves option work but sets local `rooms={}` and never starts another candle reader in that process. At lines 117–124 and 172–182 one active name can keep the stream alive. The watchdog measures the latest across all names. A large inter-bar gap increments a global count while the original per-symbol volume sum continues. Lines 95–96 and 111–112 silently skip several rejection classes. A healthy status and clean-looking average can thus survive partial failure.

**Repair.** Expose per-symbol last accepted time, largest gap, distinct observed seconds, gap flag, source and rejection categories without payloads. Separate “connected”, “receiving”, “fresh”, “matched” and covered weight. Mark a gapped line as partial, with a new contiguous segment where appropriate. Distinguish a gap from proven lost turnover. Validate whether volumes are per-bar before computing any stronger VWAP claim. Restart a genuinely dead isolated reader only after confirming its old connection is gone, with bounded backoff and one active reader. Avoid reconnecting healthy names because one stock trades sporadically.

**Accept when** a single advancing name cannot imply a healthy 50. Feed interruption clears live marks, and diagnostic last-seen times do not count as quotes. A reader exit recovers once without duplicate sockets or engine traffic. If recovery is impossible, expose the specific failed stage.

### 6. “Support over 1m” can disagree with the weighted vote

`apex/static/insight-stocks.js:135–162,189–236` correctly labels the brief description as one minute. Supporters, opponents, leader, drag and sector detail come from that window, or previous close before a pair exists. They do not explain all the weighted points beside them. For example, a small positive last-minute normalized return of +0.10 and preceding normalized returns −1 and −1 give 0.60 × 0.10 − 0.25 − 0.15 = −0.34. A one-minute supporter can be a net opponent.

**Repair.** Retain raw 1m basis points. Inside the existing loop accumulate signed stock points as `0.20 × weightPct × Σ(segmentShare × clippedSignedMove)` over only accepted segments. Also retain positive and negative amounts to reconcile internal disagreement. Show top supporters, opponents, neutral and unavailable, source, matched weight, concentration and the strongest reversal in the compact held view. Keep the full 50-name detail inspectable. No new votes. Distinguish a broad move from a few concentrated contributors without introducing a timing or entry rule.

**Accept when** unrounded signed stock points reconcile to the 20-point contribution, a put mirrors the call, missing history never gets redistributed, and an unchanged stock is distinct from a missing one.

### 7. Quote provenance can be lost through fallback

`insight-stocks.js:19–25,64–90,102–109,206–221` chooses one frame per horizon. For dated charts it already handles a stable primary pair across a candle-only reconnect. In the unversioned primary fallback, the snapshot drops `e.id` and the generic same-source branch can compare two undefined source/stream values while the instrument ID has changed. A missing name in the chosen base frame is also never sought in another valid nearby frame. Age is checked relative to frame publication, so the two-second base-frame tolerance can add to the nominal five-second price age.

**Repair.** Carry instrument ID, source, event time, roster vintage and generation even in degraded mode. Require verified primary identity at both endpoints. Within the existing narrow tolerance search backwards per symbol only, require non-future timestamps and price age within limit at the intended endpoint, and choose a coherent series by predetermined completeness and source preference. Never pick by the side or return. Reject unsupported identities and retain a reason.

**Accept when** a primary ID change, duplicate identifier, different roster vintage, candle reconnect and primary reconnect are distinct. A valid primary pair survives a candle-only restart. Neither mixed sources nor a price outside the five-second age limit can create a new vote.

## Self-check and live acceptance

The first pass found the formulas and delivery paths. The second separated the execution list from chart membership, the file clock from the data clock, one-minute names from scored contributions, and a working primary-pair fallback from the remaining identity risk. The table scores **review coverage** separately from **end-to-end acceptance**. “Traced” means source and a falsifiable check are specified. No candidate live check is marked passed.

| Owner requirement | Review | End-to-end evidence still needed |
|---|---|---|
| Three opening anchors per exact instrument, no false roll | Traced | Normal day and rollover provenance at each row |
| Significant high/low pivots and compact ranking | Traced | Known-at time, nearest level, no stale replacement |
| Eight roles plus futures, own and common events | Traced | Eight rows while flat and held, including gap reasons |
| 15m opposing clearance then 5m and 1m own confirmation | Traced | Full sampled sequence, negative case, mirror, invalidation and countdown |
| Conflict and contribution explanation, legacy pair distinct | Traced | Actual visible strip and Side Watch agree on strike and age |
| All 50 names and defensible weights | Traced | Roster provenance, fresh and paired count and weight over the session |
| Stock anchors and reconnect resilience | Traced | Volume semantics, start time, per-symbol gaps and recovery |
| Signed attribution, concentration and no double counting | Traced | Per-name reconciliation while holding a call and a put |
| Four-system scope, all-in decisions and no time walls | Traced | Each account’s contract and source clearly identified, no score-based routing change |
| No extra latency, missed ticks or unjustified profit claims | Traced | Comparable telemetry, upstream delivery limits and separately authorized outcome evidence |

**Review score** 10 of 10 listed groups traced. **Live acceptance score** 0 of 10 independently established for this candidate in this review. The latter is an evidence count, not a finding that every feature failed. No trading, sizing, champion, account, time-window, replay or deployment changes were made.

At the next authorized normal live observation, compare the producer, observer and visible browser at the same timestamp. Record per second whether each input was eligible, covered weight, marks, pivots, timing, held identity and the reason for missing evidence. Preserve the denominator including quiet and failed periods. Capture first qualifying and first failed examples for each display stage, and inspect a real entry, hold and close when they occur. A new screenshot of a constructed position cannot settle that requirement. A profitable trade cannot validate a broken input chain.

