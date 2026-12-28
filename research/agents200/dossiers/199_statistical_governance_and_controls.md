# Agent 199 Evidence Dossier — Statistical Governance, Overfitting & Controls

- **Cluster**: `10_standalone_retired_and_crosscut`
- **Key facts from `data/learning/report.md` (2026-12-28)**:
```
# ApexOptions — learning report (2026-12-28)

Unit: return on premium per trade, % (all-in sizing). Day = log growth of the compounded trades, 100·Σln(1+r).

## Scoreboard — champion `conductor`
197 trades since 2026-11-09, Σ +149.8 %. GO line 1244.4, KILL line -314.7 → **COLLECTING**. Observed sd 17.1 % vs assumed 30 %.

### Observers (report only — they change no decision; owner items O-8 / O-9)

- Champion #6 since registration (2026-10-17); evening looks: 33 for this champion, 47 since registration. Every new champion and every look is another chance at a false GO.
- Wald lines with the observed sd 17.1 % (assumed 30 %): GO 569.7, KILL 64.5 → would be **COLLECTING**.
- SPRT on per-trade 100·ln(1+r): Σ -88.4 (mean -0.45/trade) vs GO 1244.4 / KILL -314.7 → would be **COLLECTING**.
- Betting e-value against "mean ≤ 0" (returns clipped to [−100, +300] %, λ mixture 0.05, 0.1, 0.2, 0.4, 0.8): **1.06** — ≥ 20 would reject at 5 % under any number of looks.

Day-level conditions for GO (§9.2; not wired into GO — owner item O-8e). Day = Σ ret% of the champion's trades since it took over; ≥ 1 trend day is not measured here:

- [x] ≥ 15 sessions (33)
- [x] ≥ 2 expiry days (7)
- [ ] every leave-one-day-out mean > 0
- [ ] total > 0 with the best day dropped
- [ ] no single day > 40 % of the total
- [x] ≥ 50 % of days net-green
- [ ] beats every control (0/3)

## Challengers (daily return vs champion since it took over; one-sided α 0.0003 each, 162 challengers; 2 passing evenings in a row to promote)


## Controls (current champion minus control, daily return % since registration; the champion must beat these)

| control | days | champion ahead by %/day | t | t needed | verdict |
|---|---|---|---|---|---|
| futures_only | 33 | -2.42 | -0.35 | 2.22 | control is ahead |
| random_entry | 33 | +1.30 | 0.15 | 2.22 | not distinguishable yet |
| premium_momentum | 33 | +16.01 | 1.73 | 2.22 | not distinguishable yet |

## Advisors (screen: would-have vetoes on the ungated champion; decision: the gated book)

```
- **Multiple-testing history**:
  - Doc 192: ~1,300 settings tested across 171 books; best indistinguishable from luck (39–53%). 171 books = ~51 entry sets = **~6 independent behaviors**.
  - Doc 209/210: 171×6 = 1,026 book×rule combos scanned on first 22d; 24 survivors had **0/24** positive in both halves, **22/24** losing later 23d, 18 distinct sequences.
  - `research/shadow30/track.py` pre-registered 2 leads: next 150 futures-push trades (30m trend) & next 100 channel-break trades (gamma rent ≥1.5).
  - Champion #6 since 2026-10-17; 47 evening looks since registration (33 on current champion).
  - Doc 192 §6: `random_entry` holds 4 min vs Pullback 13 min (unfair yardstick!). Recommended: 20 matched random purchases same day, side, and exits.
- **Task**: Audit the promotion/demotion/GO/KILL pipeline, SPRT vs betting e-value vs LODO, multiple-testing budgets, clone deduplication, fair matched controls, and design a leak-free sequential testing framework that actually helps the system improve day by day WITHOUT fitting noise.
