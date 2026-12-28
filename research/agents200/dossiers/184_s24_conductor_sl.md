# Agent 184 Evidence Dossier — Shadow-24 Variant `conductor_sl`

- **Cluster**: `09_shadow24_variants`
- **Isolated rule**: `trend_conflict` (see `research/audits/doc210/rules.py` and `research/audits/doc210/isolated.py`)
- **Doc 210 historical line (45d fixed-order, NOT live)**: `| `conductor_sl` | D | 44/22 | 173,938.95 | 311,714.96 | +137,776.01 | -236,347.29 | 315→262 | 154→121 | 26→25 | 20 | 23 |`

## 1. Live 2026-12-28 Paired Comparison (`comparison.json`, after modeled fees)
- Native: net `+17,191.11`, fees `+1,158.39`, trades `4` (`3W/1L`), touch `4`, unaffordable `0`, issue `none`
- Variant: net `+17,191.11`, fees `+1,158.39`, trades `4` (`3W/1L`), touch `4`, unaffordable `0`, issue `none`
- **Δ (variant − native)**: **`+0.00`** | Forecast exit gaps: `0` | Veto count: `0` | Unknown count: `0`
- Caveat: `forecast_exit_gaps > 0` invalidates Δ comparison (as on `p05_adaptive`).

## 2. Exact Window Attribution (28 Dec `trades.jsonl`)
- Matched common windows: `4`, net Δ on common: `+0.00`
- Original-only windows (absent in variant): `0`, total net `+0.00`
- Variant-only replacement windows: `0`, total net `+0.00`

### Original-Only Trades (skipped/replaced)
- None
### Variant-Only Trades (replacements)
- None

## 3. Proposal Decisions on 28 Dec (`decisions.jsonl`, total `6`)
- Decision counts: `{'allow': 6}`

## 4. Original `conductor_sl` 45d Baseline (context only)
- All 45d net `+190,918.51`, closes `319` (`48.6%` loss), G/R/Idle `18/26/1`, ex-best-2 `-79,922.84`
