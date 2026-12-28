# Agent 177 Evidence Dossier — Shadow-24 Variant `conductor_fo`

- **Cluster**: `09_shadow24_variants`
- **Isolated rule**: `unconfirmed_recovery` (see `research/audits/doc210/rules.py` and `research/audits/doc210/isolated.py`)
- **Doc 210 historical line (45d fixed-order, NOT live)**: `| `conductor_fo` | R | 43/21 | -137,431.60 | -22,623.49 | +114,808.11 | 56,873.14 | 53→25 | 34→15 | 20→9 | 9 | 2 |`

## 1. Live 2026-12-28 Paired Comparison (`comparison.json`, after modeled fees)
- Native: net `+2,643.06`, fees `+545.19`, trades `2` (`1W/1L`), touch `2`, unaffordable `0`, issue `none`
- Variant: net `+0.00`, fees `+0.00`, trades `0` (`0W/0L`), touch `0`, unaffordable `0`, issue `none`
- **Δ (variant − native)**: **`-2,643.06`** | Forecast exit gaps: `0` | Veto count: `2` | Unknown count: `0`
- Caveat: `forecast_exit_gaps > 0` invalidates Δ comparison (as on `p05_adaptive`).

## 2. Exact Window Attribution (28 Dec `trades.jsonl`)
- Matched common windows: `0`, net Δ on common: `+0.00`
- Original-only windows (absent in variant): `2`, total net `+2,643.06`
- Variant-only replacement windows: `0`, total net `+0.00`

### Original-Only Trades (skipped/replaced)
- 10:21:00→10:23:00 `NIFTY|OPT|2026-12-29|25400|PE` 110.85→110.50 qty `845` `COUNCIL BE_LOCK` net `-564.46`
- 10:52:00→10:58:58 `NIFTY|OPT|2026-12-29|25450|PE` 103.17→107.00 qty `910` `COUNCIL STALL_LOCK` net `+3,207.52`
### Variant-Only Trades (replacements)
- None

## 3. Proposal Decisions on 28 Dec (`decisions.jsonl`, total `2`)
- Decision counts: `{'veto': 2}`
- `veto` @ 10:20:59 `NIFTY|OPT|2026-12-29|25400|PE` src=`fade20` regime=`BREAKOUT` dir=`1` fut=`[25345.0, 25352.2, 25361.5]` quotes=`[[114.5, 114.75], [108.4, 108.65], [108.4, 108.7]]`
- `veto` @ 10:51:59 `NIFTY|OPT|2026-12-29|25450|PE` src=`fade60` regime=`WARMING` dir=`1` fut=`[25387.0, 25399.5, 25406.9]` quotes=`[[116.15, 116.35], [106.2, 106.45], [102.75, 102.9]]`

## 4. Original `conductor_fo` 45d Baseline (context only)
- All 45d net `-137,431.60`, closes `53` (`64.2%` loss), G/R/Idle `5/20/18`, ex-best-2 `-203,453.96`
