# Agent 174 Evidence Dossier — Shadow-24 Variant `conductor_f6`

- **Cluster**: `09_shadow24_variants`
- **Isolated rule**: `failed_thrust` (see `research/audits/doc210/rules.py` and `research/audits/doc210/isolated.py`)
- **Doc 210 historical line (45d fixed-order, NOT live)**: `| `conductor_f6` | T | 44/22 | 192,959.67 | 299,847.11 | +106,887.44 | -280,594.66 | 475→439 | 232→210 | 25→21 | 14 | 30 |`

## 1. Live 2026-12-28 Paired Comparison (`comparison.json`, after modeled fees)
- Native: net `+17,191.11`, fees `+1,158.39`, trades `4` (`3W/1L`), touch `4`, unaffordable `0`, issue `none`
- Variant: net `+17,191.11`, fees `+1,158.39`, trades `4` (`3W/1L`), touch `4`, unaffordable `0`, issue `none`
- **Δ (variant − native)**: **`+0.00`** | Forecast exit gaps: `0` | Veto count: `2` | Unknown count: `2`
- Caveat: `forecast_exit_gaps > 0` invalidates Δ comparison (as on `p05_adaptive`).

## 2. Exact Window Attribution (28 Dec `trades.jsonl`)
- Matched common windows: `4`, net Δ on common: `+0.00`
- Original-only windows (absent in variant): `0`, total net `+0.00`
- Variant-only replacement windows: `0`, total net `+0.00`

### Original-Only Trades (skipped/replaced)
- None
### Variant-Only Trades (replacements)
- None

## 3. Proposal Decisions on 28 Dec (`decisions.jsonl`, total `24`)
- Decision counts: `{'allow': 20, 'unknown': 2, 'veto': 2}`
- `unknown` @ 09:45:32 `NIFTY|OPT|2026-12-29|25350|PE` src=`apex_edge` regime=`WARMING` dir=`0` fut=`[None, None, 25284.9]` quotes=`None`
- `veto` @ 10:14:54 `NIFTY|OPT|2026-12-29|25300|PE` src=`apex_edge` regime=`COMPRESSION` dir=`1` fut=`[25240.0, 25231.1, 25240.0]` quotes=`None`
- `unknown` @ 10:31:13 `NIFTY|OPT|2026-12-29|25450|PE` src=`n02_relax` regime=`UNCERTAIN` dir=`1` fut=`[25342.7, None, 25368.7]` quotes=`None`
- `veto` @ 15:02:55 `NIFTY|OPT|2026-12-29|25450|PE` src=`n02_relax` regime=`RANGE` dir=`-1` fut=`[25377.0, 25374.6, 25390.0]` quotes=`None`

## 4. Original `conductor_f6` 45d Baseline (context only)
- All 45d net `+207,983.47`, closes `482` (`48.5%` loss), G/R/Idle `19/25/1`, ex-best-2 `-139,986.00`
