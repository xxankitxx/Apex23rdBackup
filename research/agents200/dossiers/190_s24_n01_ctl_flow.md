# Agent 190 Evidence Dossier — Shadow-24 Variant `n01_ctl_flow`

- **Cluster**: `09_shadow24_variants`
- **Isolated rule**: `trend_conflict` (see `research/audits/doc210/rules.py` and `research/audits/doc210/isolated.py`)
- **Doc 210 historical line (45d fixed-order, NOT live)**: `| `n01_ctl_flow` | D | 44/22 | -484,706.43 | -442,916.61 | +41,789.82 | -210,106.61 | 777→750 | 439→424 | 37→35 | 12 | 3 |`

## 1. Live 2026-12-28 Paired Comparison (`comparison.json`, after modeled fees)
- Native: net `-18,622.04`, fees `+5,482.29`, trades `22` (`9W/13L`), touch `32`, unaffordable `0`, issue `none`
- Variant: net `-18,622.04`, fees `+5,482.29`, trades `22` (`9W/13L`), touch `32`, unaffordable `0`, issue `none`
- **Δ (variant − native)**: **`+0.00`** | Forecast exit gaps: `0` | Veto count: `0` | Unknown count: `0`
- Caveat: `forecast_exit_gaps > 0` invalidates Δ comparison (as on `p05_adaptive`).

## 2. Exact Window Attribution (28 Dec `trades.jsonl`)
- Matched common windows: `22`, net Δ on common: `+0.00`
- Original-only windows (absent in variant): `0`, total net `+0.00`
- Variant-only replacement windows: `0`, total net `+0.00`

### Original-Only Trades (skipped/replaced)
- None
### Variant-Only Trades (replacements)
- None

## 3. Proposal Decisions on 28 Dec (`decisions.jsonl`, total `22`)
- Decision counts: `{'allow': 22}`

## 4. Original `n01_ctl_flow` 45d Baseline (context only)
- All 45d net `-407,793.01`, closes `794` (`54.7%` loss), G/R/Idle `12/32/1`, ex-best-2 `-545,565.91`
