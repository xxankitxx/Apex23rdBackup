# Agent 195 Evidence Dossier — Shadow-24 Variant `spot_dc12_t12_first`

- **Cluster**: `09_shadow24_variants`
- **Isolated rule**: `failed_thrust` (see `research/audits/doc210/rules.py` and `research/audits/doc210/isolated.py`)
- **Doc 210 historical line (45d fixed-order, NOT live)**: `| `spot_dc12_t12_first` | T | 44/22 | -209,616.17 | -139,076.89 | +70,539.28 | -296,929.43 | 1830→1784 | 1177→1141 | 32→29 | 10 | 43 |`

## 1. Live 2026-12-28 Paired Comparison (`comparison.json`, after modeled fees)
- Native: net `+19,984.74`, fees `+12,018.01`, trades `38` (`12W/26L`), touch `50`, unaffordable `0`, issue `none`
- Variant: net `+24,005.71`, fees `+11,689.04`, trades `37` (`12W/25L`), touch `48`, unaffordable `0`, issue `none`
- **Δ (variant − native)**: **`+4,020.97`** | Forecast exit gaps: `0` | Veto count: `1` | Unknown count: `4`
- Caveat: `forecast_exit_gaps > 0` invalidates Δ comparison (as on `p05_adaptive`).

## 2. Exact Window Attribution (28 Dec `trades.jsonl`)
- Matched common windows: `37`, net Δ on common: `+0.00`
- Original-only windows (absent in variant): `1`, total net `-4,020.97`
- Variant-only replacement windows: `0`, total net `+0.00`

### Original-Only Trades (skipped/replaced)
- 15:17:58→15:20:09 `NIFTY|OPT|2026-12-29|25300|CE` 117.15→113.60 qty `1040` `TRAIL` net `-4,020.97`
### Variant-Only Trades (replacements)
- None

## 3. Proposal Decisions on 28 Dec (`decisions.jsonl`, total `38`)
- Decision counts: `{'allow': 33, 'unknown': 4, 'veto': 1}`
- `unknown` @ 09:45:29 `NIFTY|OPT|2026-12-29|25200|CE` src=`spot_dc12_t12_first` regime=`WARMING` dir=`0` fut=`[None, None, 25278.4]` quotes=`None`
- `unknown` @ 11:00:08 `NIFTY|OPT|2026-12-29|25350|CE` src=`spot_dc12_t12_first` regime=`RANGE` dir=`1` fut=`[None, 25397.0, 25408.7]` quotes=`None`
- `unknown` @ 12:11:30 `NIFTY|OPT|2026-12-29|25400|PE` src=`spot_dc12_t12_first` regime=`RANGE` dir=`-1` fut=`[None, 25318.1, 25321.7]` quotes=`None`
- `unknown` @ 14:11:31 `NIFTY|OPT|2026-12-29|25400|PE` src=`spot_dc12_t12_first` regime=`COMPRESSION` dir=`-1` fut=`[25343.1, None, 25345.0]` quotes=`None`
- `veto` @ 15:17:58 `NIFTY|OPT|2026-12-29|25300|CE` src=`spot_dc12_t12_first` regime=`COMPRESSION` dir=`-1` fut=`[25380.0, 25382.0, 25377.0]` quotes=`None`

## 4. Original `spot_dc12_t12_first` 45d Baseline (context only)
- All 45d net `-680,573.65`, closes `1865` (`63.2%` loss), G/R/Idle `10/34/1`, ex-best-2 `-860,759.52`
