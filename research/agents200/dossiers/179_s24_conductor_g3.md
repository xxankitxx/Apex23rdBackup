# Agent 179 Evidence Dossier — Shadow-24 Variant `conductor_g3`

- **Cluster**: `09_shadow24_variants`
- **Isolated rule**: `failed_thrust` (see `research/audits/doc210/rules.py` and `research/audits/doc210/isolated.py`)
- **Doc 210 historical line (45d fixed-order, NOT live)**: `| `conductor_g3` | T | 44/22 | 462,593.79 | 489,483.18 | +26,889.39 | -191,793.94 | 331→315 | 153→143 | 21→20 | 6 | 27 |`

## 1. Live 2026-12-28 Paired Comparison (`comparison.json`, after modeled fees)
- Native: net `+1,448.02`, fees `+797.73`, trades `3` (`2W/1L`), touch `3`, unaffordable `0`, issue `none`
- Variant: net `+1,448.02`, fees `+797.73`, trades `3` (`2W/1L`), touch `3`, unaffordable `0`, issue `none`
- **Δ (variant − native)**: **`+0.00`** | Forecast exit gaps: `0` | Veto count: `1` | Unknown count: `1`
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
- Decision counts: `{'allow': 4, 'unknown': 1, 'veto': 1}`
- `unknown` @ 09:45:32 `NIFTY|OPT|2026-12-29|25350|PE` src=`apex_edge` regime=`WARMING` dir=`0` fut=`[None, None, 25284.9]` quotes=`None`
- `veto` @ 10:14:54 `NIFTY|OPT|2026-12-29|25300|PE` src=`apex_edge` regime=`COMPRESSION` dir=`1` fut=`[25240.0, 25231.1, 25240.0]` quotes=`None`

## 4. Original `conductor_g3` 45d Baseline (context only)
- All 45d net `+477,604.62`, closes `338` (`45.9%` loss), G/R/Idle `23/21/1`, ex-best-2 `+149,736.68`
