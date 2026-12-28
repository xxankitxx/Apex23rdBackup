# 199 · Market evidence and daily support/resistance records

**26 December 2026 · Implementation and verification following [Doc 198](198_WELL_SUPPORTED_GRADE_AUDIT_26DEC.md)**

## Where to look

Choose **Scores** at the top of the page, or **Support and resistance · daily high and low** in the panel selector. The daily records sit at the top of Market evidence above the four current answers. Open **Details → Support & resistance** for the selected option's view, the tested levels and their point contributions.

[Desktop](../research/ui30/check199/layout-1440.png) · [Laptop](../research/ui30/check199/layout-1024.png) · [Tablet](../research/ui30/check199/layout-768.png) · [Phone](../research/ui30/check199/layout-390.png) · [Phone after close](../research/ui30/check199/layout-390-closed.png)

These pictures use **illustrative test prices** in an isolated browser component. No historical sessions or market replays were run. No running trading system was restarted or deployed. The account's buying, selling, timing, all-in sizing, routing, feed and engine code were left alone.

## 1. Daily high and low

The tracked number is the **raw S/R factor score** on its −100 to +100 scale. The 15-point weighted contribution is a different quantity and appears in the detail. The panel compares full-precision scores before rounding.

- Eligible publication times are **strictly after 09:15:00 and strictly before 15:00:00 IST**, using the publication epoch and a fixed UTC+05:30 offset. The ordinary scoring and trading clocks are unchanged. The records freeze at 15:00, remain visible through the close and reset for the new day or expiry.
- Both extremes keep the score, IST time to milliseconds, Nifty spot, Nifty futures last trade, quality and weighted points from that **same observation**. A tied score keeps its first occurrence. Stale or unverifiable prices are labelled unavailable. No subsequent quote can be substituted. The timestamp is the publication time, not an exchange transaction time for both instruments.
- The daily panel uses a fixed Nifty orientation. Positive is bullish, negative bearish. Put observations are converted back to the same orientation before comparison. The expanded put row shows the equivalent put highs and lows by reversing signs and exchanging the extrema, with all original timestamps and prices intact.
- A real zero is eligible if backed by a measured structure factor. Missing or invalid factors, duplicate times, a delayed earlier publication, blackouts, paused inputs and invalid session identity do not create records. A high can be negative if every observed reading was negative. A low can be positive.
- [The tracker](../apex/static/insight-extremes.js) retains two records and a session summary. The [observer](../apex/session_evidence.cjs) checks every accepted publication before its same-second logging shortcut. No extra per-publication file write, subscription, request or polling timer was added. Existing snapshots persist the records. The [page](../apex/static/insights.js) prefers a validated observer day over a short tab history and explicitly identifies tab-only history. It does not merge two incompatible chart histories.
- A late start, outage or observer outage can leave gaps. The displayed span is the first to last observed score, not a completeness guarantee. An abrupt crash before the next scheduled snapshot can lose an unsaved high or low. Reload and restart validation rejects wrong-day, future, conflicting and invalid records.

## 2. The redesigned score

The six evidence points remain one input to the existing nine-reading total. No factor, thesis or new grade is counted twice. The four adjacent answers on the Scores panel have different purposes.

| Answer | Meaning |
|---|---|
| Direction | Signed net, the interval after respecting the two sides of each chart, and whether the evidence favours the option, opposes it or could change sign. A thin sample remains labelled. |
| Evidence | Covered weight out of 100 and the separate strict grade. Details show why strict tests failed. |
| AVWAP setup | The selected pair's confirmation, unresolved step, early indication, reverse setup, invalidation or conflict. Basket agreement alone cannot confirm a strike. |
| Exit depth | Whether the whole quantity is visible on top, requires a sweep, falls short, or remains unknown. A valid bid can qualify a quote while full depth remains unknown. |

**Why the original label can still be rare.** Doc 198 recommended displaying the corrected directional range beside the original strict rule until verified on independent sessions. The old ±35 bound, ratio, AVWAP veto and availability requirements still determine the strict grade and the pre-existing comparison filter. A confirmed grade has separate meaning from a directional lean. Removing the AVWAP veto or lowering a threshold to force a badge would not establish that a trade will pay. The new direction is also available when a valid market balance exists but size or exact-strike confirmation withholds the strict grade. It never supplies another vote.

### Correcting uncertainty at the source

[Structure](../apex/static/insight-levels.js) gives futures 60% and eight premiums 5% apiece. Half of each chart's capacity is reserved for support and half for resistance. The orientation reverses for the opposing premium. A favourable half cannot contribute an adverse vote. Each tested side uses a fraction D = 1 − 0.5^(H + F + T/2) of its allocated half, where H, F and T are decayed counts of holds, failures and stalls. Strength scores the observed defence separately.

If S is the net, M the missing weight of the other five factors, U the unused favourable structure allocation and Dn the unused adverse allocation, the [directional range](../apex/static/insight-model.js) is

```text
lower = S − M − Dn
upper = S + M + U
0 ≤ U, Dn ≤ 7.5
U + Dn = 15 × (1 − structure quality)
```

For example, with all other factors measured and no tested level, +12 previously had a range of −3 to +27. Its directional range is now +4.5 to +19.5. The net is still +12. A missing barrier earns no support. An invalid side allocation falls back to the wider interval. The range describes unused capacity at this snapshot. It is not a forecast interval for a changing market.

The structure detail separates missing prices, quoted but untested levels and limited test depth. Valid premium marks can contribute without complete previous-session AVWAP inputs. Ordinary exchange prints up to two seconds late no longer erase completed tests. A real clock rewind still invalidates history. The level-history repair is enabled and recorded as a switch change. The separate queue, OI, sold-book and AVWAP switches were left alone.

### Evidence at purchase

Pre-trigger, fill, first numeric reading after an initially unavailable fill, decision and close are kept separate. The later number cannot replace the entry. Direction at entry is derived from the entry's own signed split and saved structure capacity. Legacy rows without that split retain their previous interpretation.

The journal adds `proof` and, when present, `otherProof`. These retain the new bounds, each factor's internal overlap, ratio margin, sequence sign, counter flag, remaining structure sides, coverage gaps, futures continuity and exit verdict. Failure bits are cumulative.

| Bit | Failed check |
|---:|---|
| 1 | Coverage below 75 |
| 2 | Essential identity, quantity, quote or flow input |
| 4 | Queue absent |
| 8 | AVWAP pending with the strict switch enabled |
| 16 | Contrary confirmation |
| 32 | Contested evidence |
| 64 | Strict three-to-one condition |
| 128 | Strict interval misses both directional cutoffs |

## 3. Verification record

Five agents covered the structure mathematics, tracker, integration review, adversarial tracker tests and observer persistence. Their work and the subsequent checks were integrated in the shared workspace.

| Check | Outcome |
|---|---|
| [Offline Node suite](../research/ui30/check199/suite.json) | 65 files passed, including existing UI contracts and new checks. The initial failures came from a missing module in a mock, the earlier bid label and a byte comparison of the old schema. The tests load the module, check the revised quote wording and verify the added fields separately while preserving the old byte comparison. |
| [Structure](../research/ui30/check199/levels.cjs) and [score](../research/ui30/check199/score.cjs) | Nine focused structure checks. 3,087 mirrored allocations checked for exact directional bounds, persistence and symmetry. Also checked strict gating, opposing prices, missing inputs, invalid allocations and entry-time separation. |
| [Tracker](../research/ui30/check199/extremes.cjs) and [independent edge cases](../research/ui30/check199/extremes_extra.cjs) | Boundary milliseconds, date rollover, exact ties, late observations, altered prices, bad records, stale prices and frozen close. Additional checks run with different host time zones. |
| [Observer](../research/ui30/check199/observer.cjs) | Six isolated checks including real temporary snapshot writes and restart. A generated high at 10:00:00.875 was retained at the 10:00:01.125 save with its original prices and no extra journal line. |
| Python | 65 passed across the dashboard, session evidence, feed contracts, live card, layout and live panel suites. The launcher's static asset checker found all 25 required assets. |
| [Browser](../research/ui30/check199/layout.py) | Five isolated checks at 1440, 1024, 768 and 390 CSS pixels, including the closed view and observer priority. Exact frame width and local overflow are asserted. The component was tested with generated data, not the running market app. |

### Observer cost

[Fixture driver](../research/ui30/check199/bench.cjs) · [Measured results](../research/ui30/check199/bench.json). Both versions processed 2,400 generated publications in four alternating batches with ten candidate contracts. Each wrote 1,200 journal rows to a memory filesystem. No sequence skips, rejected inputs, reordered publications or observer failures were reported. Eighty warm-up publications per batch were excluded from the timing distribution. This measures Node observer processing and fixture delivery on this machine. It does not measure the trading engine or exchange tick capture.

| Milliseconds | Before | After |
|---|---:|---:|
| Mean | 1.4760 | 1.5896 |
| Median | 1.5267 | 1.6849 |
| 95th percentile | 3.0022 | 3.5390 |
| 99th percentile | 4.6415 | 5.4127 |

The table above is the first run. It motivated a bounded snapshot key cache and elimination of a redundant object copy. In the second paired run, after that optimization, the results were as follows.

| Milliseconds | Before | After |
|---|---:|---:|
| Mean | 1.5158 | 1.5085 |
| Median | 1.4968 | 1.6018 |
| 95th percentile | 3.1822 | 2.9492 |
| 99th percentile | 5.2679 | 4.2583 |
| Maximum | 10.7112 | 10.0004 |

The measured median grew by 0.105 ms. The mean was approximately unchanged and the tails decreased in this run. The measurements are sensitive to machine load. The extra diagnostics raised the average fixture journal row from 3,337 to 4,073 bytes and the last snapshot from 81,991 to 85,851 bytes. Existing file limits still apply. No new work was added to the engine's tick path. The test cannot guarantee identical live latency, complete tick capture, a particular frequency of strict grades or any improvement in returns. Those outcomes require measurements beyond this isolated verification.

No production market data, credentials or tapes are included in these test artifacts.
