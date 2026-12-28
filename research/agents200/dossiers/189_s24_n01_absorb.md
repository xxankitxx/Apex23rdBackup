# Agent 189 Evidence Dossier — Shadow-24 Variant `n01_absorb`

- **Cluster**: `09_shadow24_variants`
- **Isolated rule**: `failed_thrust` (see `research/audits/doc210/rules.py` and `research/audits/doc210/isolated.py`)
- **Doc 210 historical line (45d fixed-order, NOT live)**: `| `n01_absorb` | T | 45/23 | -120,974.39 | -84,897.75 | +36,076.64 | -40,521.56 | 78→65 | 55→43 | 26→24 | 1 | 1 |`

## 1. Live 2026-12-28 Paired Comparison (`comparison.json`, after modeled fees)
- Native: net `-12,720.75`, fees `+504.00`, trades `2` (`0W/2L`), touch `3`, unaffordable `0`, issue `none`
- Variant: net `-12,720.75`, fees `+504.00`, trades `2` (`0W/2L`), touch `3`, unaffordable `0`, issue `none`
- **Δ (variant − native)**: **`+0.00`** | Forecast exit gaps: `0` | Veto count: `0` | Unknown count: `0`
- Caveat: `forecast_exit_gaps > 0` invalidates Δ comparison (as on `p05_adaptive`).

## 2. Exact Window Attribution (28 Dec `trades.jsonl`)
- Matched common windows: `2`, net Δ on common: `+0.00`
- Original-only windows (absent in variant): `0`, total net `+0.00`
- Variant-only replacement windows: `0`, total net `+0.00`

### Original-Only Trades (skipped/replaced)
- None
### Variant-Only Trades (replacements)
- None

## 3. Proposal Decisions on 28 Dec (`decisions.jsonl`, total `2`)
- Decision counts: `{'allow': 2}`

## 4. Original `n01_absorb` 45d Baseline (context only)
- All 45d net `-112,586.25`, closes `78` (`67.9%` loss), G/R/Idle `10/27/8`, ex-best-2 `-146,894.25`
