# Agent 178 Evidence Dossier — Shadow-24 Variant `conductor_four`

- **Cluster**: `09_shadow24_variants`
- **Isolated rule**: `trend_conflict` (see `research/audits/doc210/rules.py` and `research/audits/doc210/isolated.py`)
- **Doc 210 historical line (45d fixed-order, NOT live)**: `| `conductor_four` | D | 44/22 | 291,425.50 | 400,668.30 | +109,242.80 | -137,566.83 | 338→285 | 160→129 | 26→24 | 22 | 23 |`

## 1. Live 2026-12-28 Paired Comparison (`comparison.json`, after modeled fees)
- Native: net `+1,448.02`, fees `+797.73`, trades `3` (`2W/1L`), touch `3`, unaffordable `0`, issue `none`
- Variant: net `+1,448.02`, fees `+797.73`, trades `3` (`2W/1L`), touch `3`, unaffordable `0`, issue `none`
- **Δ (variant − native)**: **`+0.00`** | Forecast exit gaps: `0` | Veto count: `0` | Unknown count: `0`
- Caveat: `forecast_exit_gaps > 0` invalidates Δ comparison (as on `p05_adaptive`).

## 2. Exact Window Attribution (28 Dec `trades.jsonl`)
- Matched common windows: `3`, net Δ on common: `+0.00`
- Original-only windows (absent in variant): `0`, total net `+0.00`
- Variant-only replacement windows: `0`, total net `+0.00`

### Original-Only Trades (skipped/replaced)
- None
### Variant-Only Trades (replacements)
- None

## 3. Proposal Decisions on 28 Dec (`decisions.jsonl`, total `6`)
- Decision counts: `{'allow': 6}`

## 4. Original `conductor_four` 45d Baseline (context only)
- All 45d net `+306,272.40`, closes `344` (`47.1%` loss), G/R/Idle `18/26/1`, ex-best-2 `-39,304.55`
