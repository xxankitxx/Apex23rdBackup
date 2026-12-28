# 200 · What the redesigned scores say about 76,258 saved readings

**26 December 2026 · Nifty · 23–24 December 2026**  
[Original audit](198_WELL_SUPPORTED_GRADE_AUDIT_26DEC.md) · [Installed redesign](199_SCORING_REDESIGN_AND_DAILY_LEVELS_26DEC.md) · [Grade counts](200_evidence/grades.json) · [Price evidence](200_evidence/quotes.json) · [Eight price records as CSV](200_evidence/extremes.csv)

**Zero Well supported. Zero Poorly supported.** Recalculating with the installed scorer on the saved factors reproduced every strict grade. The redesign separates market direction, evidence, setup and exit depth. It leaves the strict badge rule in place. The test provides no evidence of a higher win rate.

## 1 · What counted

| Day | Primary observations | Additional option readings | All readings | Well supported | Poorly supported | Mixed | Insufficient evidence |
|---|---:|---:|---:|---:|---:|---:|---:|
| 23 Dec | 23,462 | 19,897 | 43,359 | 0 | 0 | 13,200 | 30,159 |
| 24 Dec | 22,457 | 10,442 | 32,899 | 0 | 0 | 17,706 | 15,193 |
| **Total** | **45,919** | **30,339** | **76,258** | **0** | **0** | **30,906** | **45,352** |

I checked the hashes of both original journals against Doc 198 and called the installed [pure assessment function](../apex/static/insight-model.js#L71) directly with each set of six saved values and qualities, essential flag and pending flag. The test checked each factor's budget and points, net, coverage, numeric availability, score and grade. All matched within 0.00000001 for numeric values and exactly for grades. A flat observation can contain a call and a put. These counts are repeated observations, not independent trades. The time restriction applies to daily S/R records only.

## 2 · Why the grades stay empty

The [strict test](../apex/static/insight-model.js#L104) deducts all uncovered weight from a positive score, or adds it to a negative score. With net S and covered weight C the two limits are S − (100 − C) and S + (100 − C).

| Necessary condition | 23 Dec | 24 Dec | Required |
|---|---:|---:|---:|
| Highest lower limit | +23.7391 | +27.6156 | ≥ +35 |
| Lowest upper limit | −25.6234 | −21.3300 | ≤ −35 |
| Raw readings at least +35 | 2 | 4 | Also need confirmation and sufficient coverage |
| Raw readings at most −35 | 5 | 2 | Same requirements |
| Pending flag cleared | 432 | 406 | Essential data and conflict checks still apply |
| Numeric and pending cleared | 157 | 403 | Neither direction reached ±35 even before deductions |

All 13 extreme raw totals still had AVWAP pending. Among the 560 numeric readings with pending cleared, the maximum net was +25.0325 and the minimum was −21.7923. All 8,182 saved readings while a trade was held were pending. Internal overlap cancels out of net. Missing details of disagreement or confirmation cannot rescue a failed numerical bound.

**Could a repair to S/R alone solve it?** I also tested a deliberately generous mathematical limit. Hold the other five rows, essential flag and AVWAP status fixed. Allow all 15 structure points to be covered and give the full 7.5 directional maximum to whichever side helps. For readings with pending cleared, essential data, queue data and enough potential coverage, even the best positive lower limit was **+32.4686** and the best negative upper limit was **−29.1106**. Neither qualifies. The calculation uses the five other rows' net ± 7.5, with only their uncovered weight deducted or added. This is an upper bound on improvement, not an observed score or a simulated market path. A change to the other inputs, confirmation state or strict rule could produce different results.

## 3 · What the direction panel can show

The [new interval](../apex/static/insight-model.js#L91) restricts each missing S/R side to its own unused budget. The December journals predate the per-side fields. On those older inputs the installed fallback gives the following exact counts.

| Group | Favours this option | Opposes this option | Balanced or uncertain | Too little evidence |
|---|---:|---:|---:|---:|
| 23 Dec | 4,227 | 3,648 | 35,371 | 113 |
| 24 Dec | 2,736 | 2,144 | 14,273 | 13,746 |
| All | **6,963** | **5,792** | **49,644** | **13,859** |
| Numeric subset | 4,414 | 3,081 | 23,411 | 0 |
| Held subset | 1,669 | 477 | 5,993 | 43 |

**How much could the new side limits change this?** With stored factors fixed, the favourable count is bounded by **12,431 to 18,485** and the opposing count by **11,035 to 16,944** if valid allocations were supplied on every row. These are separate mathematical limits. The two upper counts need not occur together. They are not estimates of how often to buy.

To check this without guessing the hidden split, let g be 15 × (1 − S/R quality) and p the signed S/R points. The unused adverse side is at least max(0, g − 7.5 + max(p,0)) and at most min(g, 7.5 − max(−p,0)). The other side is the remainder. Hidden overlap can only narrow this envelope. I tested both extremes with the installed function on every reading, keeping its 25-point coverage floor. Even the most generous direction-specific limits produced zero readings that cleared either ±35 bound. The old journals cannot establish the exact count for the new split, or recreate the repaired history of tested levels. No engine, simulator, market replay or sequential indicator reconstruction was run.

## 4 · Actual recorded S/R score extremes

| Date | Record | IST | Raw S/R | S/R weight covered | Points | Nifty spot | Dec futures LTP | Journal line |
|---|---|---|---:|---:|---:|---:|---:|---:|
| 23 Dec | High | 14:16:20.586 | +54.00 | 1.25% | +0.101 | 25463.05 | 25509.60 | 18,138 |
| 23 Dec | Low | 09:15:27.641 | -58.00 | 1.25% | -0.109 | 25367.45 | 25429.00 | 30 |
| 24 Dec | High | 09:46:36.403 | +61.79 | 31.83% | +2.950 | 25393.10 | 25417.00 | 1,912 |
| 24 Dec | Low | 09:15:35.416 | -41.41 | 18.69% | -1.161 | 25474.05 | 25501.50 | 38 |

The [daily tracker](../apex/static/insight-extremes.js) compares the **raw S/R score** at full precision, strictly after 09:15:00 and before 15:00:00 IST. Positive points towards higher Nifty. I reversed the sign of put readings and counted each timestamp once. All 24,409 eligible paired values agreed after inversion. The 23 December high repeated at 14:16:21.089. The first occurrence wins. No eligible times conflicted.

The four values are observed journal extremes. The old observer sampled less often than the new tracker, and omitted some health fields. These records do not establish extremes between publications or in a hypothetical run with the repaired level history.

| Date | In-window primary | Paused | No measured S/R while unpaused | Usable times | First to last usable, IST |
|---|---:|---:|---:|---:|---|
| 23 Dec | 20,763 | 65 | 31 | 20,667 | 09:15:25.332 to 14:59:59.054 |
| 24 Dec | 19,750 | 5,573 | 2,298 | 11,879 | 09:15:27.289 to **12:33:26.469** |

**24 December is partial.** The first quote file ends abruptly at 12:33:28.583. The next file starts at 12:50:28.332. Of 7,816 later in-window journal entries, 5,529 were paused and 2,287 lacked a measured S/R value. No value was filled forward. All reported 24 December records preceded the interrupted archive. On 23 December the longest interval between eligible times was 54.42 seconds, ending at 14:16:10.448, shortly before the raw high.

### Where the most evidence was actually added or subtracted

| Date | Record | IST | Raw S/R | S/R weight covered | Points | Nifty spot | Dec futures LTP | Journal line |
|---|---|---|---:|---:|---:|---:|---:|---:|
| 23 Dec | High | 09:38:10.874 | +39.26 | 37.13% | +2.186 | 25392.10 | 25434.70 | 1,413 |
| 23 Dec | Low | 11:20:49.164 | -24.47 | 44.05% | -1.617 | 25362.10 | 25398.60 | 7,602 |
| 24 Dec | High | 11:00:17.571 | +57.40 | 40.27% | +3.467 | 25288.30 | 25330.00 | 6,328 |
| 24 Dec | Low | 09:23:40.011 | -38.46 | 53.59% | -3.092 | 25436.60 | 25468.00 | 529 |

The raw score measures the balance among tested levels. Its contribution is 15 × coverage fraction × raw score / 100. On 23 December +54 covered only 1.25% of the S/R budget and contributed +0.101. The lower +39.26 reading at 09:38:10.874 contributed +2.186, over 21 times as much. On 24 December the +61.79 S/R high coincided with a **−20.09 call net** across all six factors. A strong isolated S/R reading can oppose the combined evidence.

## 5 · Quote audit and reproducibility

The older observer did not save both prices on each row. I selected the latest positive received LTP for each instrument at or before the publication time, using only complete records in the preceding 15 seconds. The registry identifies NIFTY spot and the **29 December 2026** future. The [feed decoder](../apex/feed_core.py#L171) reads LTP from packet field 2. No later transaction, midpoint or interpolated price was used. Ages below are receipt ages. Original exchange stamps and line numbers are in the evidence files. The selected prices are recorded quotes, not proof of exactly which packet had already reached the engine snapshot.

| Date | Raw record | Spot receipt age | Futures receipt age | Saved S/R futures cross-check |
|---|---|---:|---:|---|
| 23 Dec | High | 90.3 ms | 648.9 ms | 25,509.60 matches |
| 23 Dec | Low | 16.4 ms | 269.3 ms | No same-row quote |
| 24 Dec | High | 91.4 ms | 324.3 ms | No same-row quote |
| 24 Dec | Low | 103.3 ms | 81.6 ms | 25,501.50 matches |

The Python check independently selected the same raw extrema and first ties directly from the stored points and values. All eight rows, including weighted extrema, have receipt and exchange stamp ages within five seconds. None of the selected packets had an exchange stamp older than another in the preceding 15 seconds.

The [grade calculator](200_evidence/grades.cjs.txt) and [price lookup](200_evidence/quotes.py.txt) are standalone audit scripts. From the project root with the original local private archives present, run the following to print their results. The second script uses the supplied grades.json. The remote package omits the raw journals and tapes.

```powershell
node docs/200_evidence/grades.cjs.txt
py -3.13 -B docs/200_evidence/quotes.py.txt
```

The JSON outputs retain SHA-256 hashes of the scorer, observer journals and three quote files. There were no changes to the scoring rules, trading code, data capture or deployment in this check.
