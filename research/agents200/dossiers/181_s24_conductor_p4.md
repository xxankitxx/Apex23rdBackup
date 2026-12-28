# Agent 181 Evidence Dossier — Shadow-24 Variant `conductor_p4`

- **Cluster**: `09_shadow24_variants`
- **Isolated rule**: `failed_thrust` (see `research/audits/doc210/rules.py` and `research/audits/doc210/isolated.py`)
- **Doc 210 historical line (45d fixed-order, NOT live)**: `| `conductor_p4` | T | 44/22 | 383,905.82 | 485,518.76 | +101,612.94 | -115,643.58 | 301→277 | 145→129 | 22→21 | 8 | 21 |`

## 1. Live 2026-12-28 Paired Comparison (`comparison.json`, after modeled fees)
- Native: net `+17,191.11`, fees `+1,158.39`, trades `4` (`3W/1L`), touch `4`, unaffordable `0`, issue `none`
- Variant: net `+17,191.11`, fees `+1,158.39`, trades `4` (`3W/1L`), touch `4`, unaffordable `0`, issue `none`
- **Δ (variant − native)**: **`+0.00`** | Forecast exit gaps: `0` | Veto count: `1` | Unknown count: `1`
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
- Decision counts: `{'allow': 4, 'unknown': 1, 'veto': 1}`
- `unknown` @ 09:45:32 `NIFTY|OPT|2026-12-29|25350|PE` src=`apex_edge` regime=`WARMING` dir=`0` fut=`[None, None, 25284.9]` quotes=`None`
- `veto` @ 10:14:54 `NIFTY|OPT|2026-12-29|25300|PE` src=`apex_edge` regime=`COMPRESSION` dir=`1` fut=`[25240.0, 25231.1, 25240.0]` quotes=`None`

## 4. Original `conductor_p4` 45d Baseline (context only)
- All 45d net `+398,929.62`, closes `308` (`47.7%` loss), G/R/Idle `22/22/1`, ex-best-2 `+28,976.94`
