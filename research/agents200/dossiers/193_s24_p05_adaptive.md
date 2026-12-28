# Agent 193 Evidence Dossier — Shadow-24 Variant `p05_adaptive`

- **Cluster**: `09_shadow24_variants`
- **Isolated rule**: `unconfirmed_recovery` (see `research/audits/doc210/rules.py` and `research/audits/doc210/isolated.py`)
- **Doc 210 historical line (45d fixed-order, NOT live)**: `| `p05_adaptive` | R | 44/22 | -654,178.28 | -563,651.43 | +90,526.85 | -329,041.57 | 1377→1047 | 763→590 | 32→32 | 157 | 0 |`

## 1. Live 2026-12-28 Paired Comparison (`comparison.json`, after modeled fees)
- Native: net `-61,333.74`, fees `+15,710.24`, trades `83` (`33W/50L`), touch `128`, unaffordable `0`, issue `none`
- Variant: net `-55,951.37`, fees `+13,399.12`, trades `69` (`29W/40L`), touch `105`, unaffordable `0`, issue `Missing exit forecast for a shadow-only contract on 94 forecast updates. Net difference hidden.`
- **Δ (variant − native)**: **`+5,382.37`** | Forecast exit gaps: `94` | Veto count: `23` | Unknown count: `2`
- Caveat: `forecast_exit_gaps > 0` invalidates Δ comparison (as on `p05_adaptive`).

## 2. Exact Window Attribution (28 Dec `trades.jsonl`)
- Matched common windows: `55`, net Δ on common: `-1,126.82`
- Original-only windows (absent in variant): `28`, total net `-32,710.16`
- Variant-only replacement windows: `14`, total net `-26,200.97`

### Original-Only Trades (skipped/replaced)
- 09:31:16→09:31:32 `NIFTY|OPT|2026-12-29|25150|CE` 136.80→138.62 qty `715` `FORECAST GONE (edge -0.078 below -0.058)` net `+1,021.65`
- 09:33:20→09:33:47 `NIFTY|OPT|2026-12-29|25300|PE` 125.00→124.50 qty `780` `FORECAST GONE (edge -0.074 below -0.058)` net `-667.61`
- 09:35:27→09:35:34 `NIFTY|OPT|2026-12-29|25350|PE` 137.60→137.50 qty `715` `FORECAST GONE (edge -0.101 below -0.058)` net `-351.82`
- 09:37:29→09:38:04 `NIFTY|OPT|2026-12-29|25350|PE` 133.65→132.45 qty `715` `FORECAST GONE (edge -0.076 below -0.058)` net `-1,130.11`
- 09:39:30→09:39:36 `NIFTY|OPT|2026-12-29|25150|CE` 144.35→135.50 qty `650` `STOP (premium)` net `-6,011.10`
- 09:52:26→09:52:45 `NIFTY|OPT|2026-12-29|25350|PE` 125.55→125.59 qty `780` `FORECAST GONE (edge -0.077 below -0.058)` net `-246.94`
- 09:54:49→09:56:33 `NIFTY|OPT|2026-12-29|25150|CE` 142.85→134.30 qty `650` `STOP (premium)` net `-5,814.16`
- 09:58:29→09:59:15 `NIFTY|OPT|2026-12-29|25150|CE` 132.55→132.20 qty `650` `FORECAST GONE (edge -0.060 below -0.058)` net `-478.53`
- 10:18:28→10:18:55 `NIFTY|OPT|2026-12-29|25400|PE` 130.05→119.80 qty `585` `STOP (premium)` net `-6,212.31`
- 10:20:38→10:22:01 `NIFTY|OPT|2026-12-29|25450|PE` 140.51→147.75 qty `520` `TARGET (premium)` net `+3,535.84`
- 11:05:40→11:06:30 `NIFTY|OPT|2026-12-29|25350|CE` 111.95→105.85 qty `650` `STOP (premium)` net `-4,177.11`
- 11:27:07→11:28:18 `NIFTY|OPT|2026-12-29|25300|CE` 132.20→133.25 qty `520` `FORECAST GONE (edge -0.059 below -0.058)` net `+334.77`
### Variant-Only Trades (replacements)
- 09:32:16→09:32:40 `NIFTY|OPT|2026-12-29|25150|CE` 147.55→138.40 qty `650` `STOP (premium)` net `-6,210.66`
- 09:34:22→09:34:34 `NIFTY|OPT|2026-12-29|25350|PE` 147.65→148.65 qty `585` `FORECAST GONE (edge -0.059 below -0.058)` net `+331.89`
- 09:36:28→09:36:40 `NIFTY|OPT|2026-12-29|25350|PE` 139.66→142.75 qty `650` `FORECAST GONE (edge -0.071 below -0.058)` net `+1,742.22`
- 09:38:30→09:38:58 `NIFTY|OPT|2026-12-29|25150|CE` 147.85→139.45 qty `650` `STOP (premium)` net `-5,724.56`
- 09:53:26→09:53:57 `NIFTY|OPT|2026-12-29|25200|CE` 125.45→119.10 qty `715` `STOP (premium)` net `-4,791.39`
- 09:56:25→09:58:18 `NIFTY|OPT|2026-12-29|25150|CE` 139.15→131.45 qty `650` `STOP (premium)` net `-5,257.03`
- 10:22:24→10:22:58 `NIFTY|OPT|2026-12-29|25400|PE` 119.55→114.00 qty `585` `STOP (premium)` net `-3,453.52`
- 12:23:05→12:23:46 `NIFTY|OPT|2026-12-29|25200|CE` 137.00→141.64 qty `455` `FORECAST GONE (edge -0.059 below -0.058)` net `+1,910.21`
- 12:40:56→12:42:44 `NIFTY|OPT|2026-12-29|25400|PE` 122.50→129.25 qty `455` `TARGET (premium)` net `+2,886.00`
- 13:30:49→13:31:08 `NIFTY|OPT|2026-12-29|25400|PE` 107.17→112.05 qty `520` `FORECAST GONE (edge -0.099 below -0.058)` net `+2,354.05`
- 13:38:36→13:39:16 `NIFTY|OPT|2026-12-29|25250|CE` 121.60→119.95 qty `455` `FORECAST GONE (edge -0.069 below -0.058)` net `-927.68`
- 13:42:18→13:43:15 `NIFTY|OPT|2026-12-29|25400|PE` 117.64→111.75 qty `455` `STOP (premium)` net `-2,850.21`

## 3. Proposal Decisions on 28 Dec (`decisions.jsonl`, total `92`)
- Decision counts: `{'allow': 67, 'veto': 23, 'unknown': 2}`
- `veto` @ 09:31:16 `NIFTY|OPT|2026-12-29|25150|CE` src=`p05_adaptive` regime=`COMPRESSION` dir=`-1` fut=`[25237.5, 25237.0, 25238.6]` quotes=`[[143.95, 144.35], [141.9, 142.3], [136.45, 136.8]]`
- `veto` @ 09:52:26 `NIFTY|OPT|2026-12-29|25350|PE` src=`p05_adaptive` regime=`COMPRESSION` dir=`-1` fut=`[25270.0, 25275.0, 25279.5]` quotes=`[[135.8, 136.0], [134.5, 134.85], [125.3, 125.55]]`
- `veto` @ 10:18:27 `NIFTY|OPT|2026-12-29|25400|PE` src=`p05_adaptive` regime=`BREAKOUT` dir=`1` fut=`[25291.0, 25311.0, 25320.0]` quotes=`[[147.25, 147.65], [136.1, 136.25], [129.65, 130.05]]`
- `veto` @ 10:19:28 `NIFTY|OPT|2026-12-29|25400|PE` src=`p05_adaptive` regime=`BREAKOUT` dir=`1` fut=`[25320.1, 25328.0, 25331.0]` quotes=`[[129.65, 130.05], [122.3, 122.55], [120.05, 120.3]]`
- `veto` @ 10:20:38 `NIFTY|OPT|2026-12-29|25450|PE` src=`p05_adaptive` regime=`BREAKOUT` dir=`1` fut=`[25331.5, 25349.8, 25353.8]` quotes=`[[156.4, 156.9], [142.5, 142.9], [140.15, 140.5]]`
- `veto` @ 11:05:40 `NIFTY|OPT|2026-12-29|25350|CE` src=`p05_adaptive` regime=`EXHAUSTION` dir=`1` fut=`[25406.5, 25406.0, 25410.0]` quotes=`[[114.3, 114.6], [112.95, 113.2], [111.65, 111.95]]`
- `veto` @ 11:27:07 `NIFTY|OPT|2026-12-29|25300|CE` src=`p05_adaptive` regime=`DIRECTIONAL` dir=`-1` fut=`[25400.0, 25397.5, 25393.1]` quotes=`[[141.8, 142.2], [140.7, 141.05], [132.0, 132.2]]`
- `veto` @ 12:12:48 `NIFTY|OPT|2026-12-29|25200|CE` src=`p05_adaptive` regime=`BREAKOUT` dir=`-1` fut=`[25320.0, 25314.1, 25273.1]` quotes=`[[151.0, 151.1], [148.5, 148.9], [123.65, 123.85]]`
- `veto` @ 12:13:49 `NIFTY|OPT|2026-12-29|25200|CE` src=`p05_adaptive` regime=`BREAKOUT` dir=`-1` fut=`[25273.1, 25269.0, 25273.8]` quotes=`[[124.2, 124.5], [123.0, 123.35], [119.5, 119.75]]`
- `veto` @ 12:22:03 `NIFTY|OPT|2026-12-29|25200|CE` src=`p05_adaptive` regime=`RANGE` dir=`-1` fut=`[25315.0, 25305.0, 25298.1]` quotes=`[[151.15, 151.5], [139.2, 139.6], [137.0, 137.2]]`
- `unknown` @ 12:25:30 `NIFTY|OPT|2026-12-29|25250|CE` src=`p05_adaptive` regime=`RANGE` dir=`1` fut=`[25313.2, None, 25320.5]` quotes=`[[112.2, 112.5], None, [112.5, 112.7]]`
- `veto` @ 12:39:48 `NIFTY|OPT|2026-12-29|25250|CE` src=`p05_adaptive` regime=`RANGE` dir=`1` fut=`[25343.5, 25335.0, 25325.1]` quotes=`[[125.95, 126.3], [119.7, 120.0], [116.4, 116.5]]`
- `veto` @ 13:12:22 `NIFTY|OPT|2026-12-29|25300|CE` src=`p05_adaptive` regime=`RANGE` dir=`-1` fut=`[25350.4, 25350.0, 25350.0]` quotes=`[[106.0, 106.2], [103.8, 104.0], [105.2, 105.45]]`
- `veto` @ 13:29:48 `NIFTY|OPT|2026-12-29|25400|PE` src=`p05_adaptive` regime=`DIRECTIONAL` dir=`1` fut=`[25321.4, 25335.0, 25331.0]` quotes=`[[120.65, 120.95], [116.65, 116.95], [110.45, 110.75]]`
- `veto` @ 13:36:28 `NIFTY|OPT|2026-12-29|25250|CE` src=`p05_adaptive` regime=`RANGE` dir=`-1` fut=`[25342.1, 25338.0, 25345.0]` quotes=`[[130.95, 131.3], [130.6, 130.95], [128.0, 128.15]]`
- `veto` @ 13:37:36 `NIFTY|OPT|2026-12-29|25250|CE` src=`p05_adaptive` regime=`RANGE` dir=`1` fut=`[25335.1, 25335.0, 25333.6]` quotes=`[[127.0, 127.25], [124.6, 124.9], [127.6, 127.8]]`
- `unknown` @ 13:38:36 `NIFTY|OPT|2026-12-29|25250|CE` src=`p05_adaptive` regime=`RANGE` dir=`-1` fut=`[25333.6, None, 25338.2]` quotes=`[[127.6, 127.8], None, [121.3, 121.6]]`
- `veto` @ 13:40:37 `NIFTY|OPT|2026-12-29|25250|CE` src=`p05_adaptive` regime=`DIRECTIONAL` dir=`-1` fut=`[25332.0, 25324.0, 25322.5]` quotes=`[[119.25, 119.6], [118.45, 118.7], [116.45, 116.65]]`
- `veto` @ 13:56:29 `NIFTY|OPT|2026-12-29|25400|PE` src=`p05_adaptive` regime=`RANGE` dir=`1` fut=`[25346.6, 25352.0, 25352.0]` quotes=`[[103.5, 103.75], [99.65, 99.95], [98.95, 99.0]]`
- `veto` @ 14:01:11 `NIFTY|OPT|2026-12-29|25400|PE` src=`p05_adaptive` regime=`COMPRESSION` dir=`-1` fut=`[25348.6, 25350.0, 25349.0]` quotes=`[[103.9, 104.2], [101.3, 101.6], [100.5, 100.75]]`

## 4. Original `p05_adaptive` 45d Baseline (context only)
- All 45d net `-451,974.44`, closes `1448` (`49.5%` loss), G/R/Idle `12/28/5`, ex-best-2 `-517,568.39`
