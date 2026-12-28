# Agent 176 Evidence Dossier — Shadow-24 Variant `conductor_fd`

- **Cluster**: `09_shadow24_variants`
- **Isolated rule**: `failed_thrust` (see `research/audits/doc210/rules.py` and `research/audits/doc210/isolated.py`)
- **Doc 210 historical line (45d fixed-order, NOT live)**: `| `conductor_fd` | T | 43/21 | 116,157.24 | 231,591.47 | +115,434.23 | -269,865.17 | 458→426 | 229→209 | 25→23 | 12 | 32 |`

## 1. Live 2026-12-28 Paired Comparison (`comparison.json`, after modeled fees)
- Native: net `+50,621.22`, fees `+1,694.03`, trades `5` (`4W/1L`), touch `4`, unaffordable `0`, issue `none`
- Variant: net `+17,191.11`, fees `+1,158.39`, trades `4` (`3W/1L`), touch `4`, unaffordable `0`, issue `none`
- **Δ (variant − native)**: **`-33,430.11`** | Forecast exit gaps: `0` | Veto count: `2` | Unknown count: `1`
- Caveat: `forecast_exit_gaps > 0` invalidates Δ comparison (as on `p05_adaptive`).

## 2. Exact Window Attribution (28 Dec `trades.jsonl`)
- Matched common windows: `4`, net Δ on common: `-4,432.93`
- Original-only windows (absent in variant): `1`, total net `+28,997.18`
- Variant-only replacement windows: `0`, total net `+0.00`

### Original-Only Trades (skipped/replaced)
- 09:40:00→09:45:32 `NIFTY|OPT|2026-12-29|25200|CE` 103.85→136.07 qty `910` `TAKEOVER by apex_edge` net `+28,997.18`
### Variant-Only Trades (replacements)
- None

## 3. Proposal Decisions on 28 Dec (`decisions.jsonl`, total `9`)
- Decision counts: `{'allow': 6, 'veto': 2, 'unknown': 1}`
- `veto` @ 09:39:59 `NIFTY|OPT|2026-12-29|25200|CE` src=`orbfade` regime=`RANGE` dir=`-1` fut=`[25248.5, 25250.0, 25237.0]` quotes=`None`
- `unknown` @ 09:45:32 `NIFTY|OPT|2026-12-29|25350|PE` src=`apex_edge` regime=`WARMING` dir=`0` fut=`[None, None, 25284.9]` quotes=`None`
- `veto` @ 10:14:54 `NIFTY|OPT|2026-12-29|25300|PE` src=`apex_edge` regime=`COMPRESSION` dir=`1` fut=`[25240.0, 25231.1, 25240.0]` quotes=`None`

## 4. Original `conductor_fd` 45d Baseline (context only)
- All 45d net `+108,403.88`, closes `467` (`49.9%` loss), G/R/Idle `17/26/1`, ex-best-2 `-212,135.73`
