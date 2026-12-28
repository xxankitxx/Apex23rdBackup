# Agent 191 Evidence Dossier — Shadow-24 Variant `n06_ctl_breadth`

- **Cluster**: `09_shadow24_variants`
- **Isolated rule**: `unconfirmed_recovery` (see `research/audits/doc210/rules.py` and `research/audits/doc210/isolated.py`)
- **Doc 210 historical line (45d fixed-order, NOT live)**: `| `n06_ctl_breadth` | R | 43/21 | -1,723,951.91 | -1,656,443.65 | +67,508.26 | -858,056.02 | 3115→2974 | 1653→1582 | 41→39 | 70 | 12 |`

## 1. Live 2026-12-28 Paired Comparison (`comparison.json`, after modeled fees)
- Native: net `-56,999.48`, fees `+14,047.48`, trades `66` (`32W/34L`), touch `85`, unaffordable `0`, issue `none`
- Variant: net `-60,018.71`, fees `+12,935.96`, trades `66` (`32W/34L`), touch `85`, unaffordable `0`, issue `none`
- **Δ (variant − native)**: **`-3,019.23`** | Forecast exit gaps: `0` | Veto count: `2` | Unknown count: `5`
- Caveat: `forecast_exit_gaps > 0` invalidates Δ comparison (as on `p05_adaptive`).

## 2. Exact Window Attribution (28 Dec `trades.jsonl`)
- Matched common windows: `62`, net Δ on common: `+4,603.41`
- Original-only windows (absent in variant): `4`, total net `-9,999.30`
- Variant-only replacement windows: `4`, total net `-17,621.94`

### Original-Only Trades (skipped/replaced)
- 09:29:46→09:32:13 `NIFTY|OPT|2026-12-29|25300|PE` 128.40→120.10 qty `715` `STOP` net `-6,187.96`
- 09:33:40→09:35:11 `NIFTY|OPT|2026-12-29|25150|CE` 142.72→153.60 qty `585` `TARGET` net `+6,109.38`
- 09:36:26→09:36:44 `NIFTY|OPT|2026-12-29|25200|CE` 126.10→118.10 qty `715` `STOP` net `-5,969.97`
- 09:59:41→10:04:42 `NIFTY|OPT|2026-12-29|25150|CE` 131.91→125.54 qty `585` `HOLD-LIMIT` net `-3,950.75`
### Variant-Only Trades (replacements)
- 09:29:57→09:34:03 `NIFTY|OPT|2026-12-29|25300|PE` 128.30→112.25 qty `715` `STOP` net `-11,718.40`
- 09:35:08→09:35:33 `NIFTY|OPT|2026-12-29|25150|CE` 154.75→156.69 qty `520` `TARGET` net `+770.82`
- 09:36:34→09:36:48 `NIFTY|OPT|2026-12-29|25200|CE` 121.10→116.20 qty `650` `STOP` net `-3,412.71`
- 10:00:01→10:05:01 `NIFTY|OPT|2026-12-29|25150|CE` 126.21→121.00 qty `585` `HOLD-LIMIT` net `-3,261.65`

## 3. Proposal Decisions on 28 Dec (`decisions.jsonl`, total `68`)
- Decision counts: `{'allow': 61, 'veto': 2, 'unknown': 5}`
- `veto` @ 09:29:46 `NIFTY|OPT|2026-12-29|25300|PE` src=`n06_ctl_breadth` regime=`COMPRESSION` dir=`1` fut=`[25242.0, 25243.4, 25245.0]` quotes=`[[123.8, 124.1], [121.6, 121.85], [128.1, 128.4]]`
- `veto` @ 09:59:41 `NIFTY|OPT|2026-12-29|25150|CE` src=`n06_ctl_breadth` regime=`DIRECTIONAL` dir=`-1` fut=`[25230.0, 25229.3, 25233.0]` quotes=`[[132.65, 133.0], [131.8, 132.15], [131.1, 131.45]]`
- `unknown` @ 12:14:00 `NIFTY|OPT|2026-12-29|25200|CE` src=`n06_ctl_breadth` regime=`BREAKOUT` dir=`-1` fut=`[25275.1, None, 25281.8]` quotes=`[[121.7, 122.05], None, [126.0, 126.2]]`
- `unknown` @ 12:25:53 `NIFTY|OPT|2026-12-29|25400|PE` src=`n06_ctl_breadth` regime=`RANGE` dir=`1` fut=`[None, 25323.6, 25320.0]` quotes=`[None, [131.7, 131.95], [130.05, 130.35]]`
- `unknown` @ 13:39:41 `NIFTY|OPT|2026-12-29|25400|PE` src=`n06_ctl_breadth` regime=`RANGE` dir=`-1` fut=`[None, None, 25325.0]` quotes=`[None, None, [119.6, 119.85]]`
- `unknown` @ 13:58:39 `NIFTY|OPT|2026-12-29|25400|PE` src=`n06_ctl_breadth` regime=`RANGE` dir=`-1` fut=`[None, 25362.9, 25352.1]` quotes=`[None, [99.25, 99.5], [101.65, 101.85]]`
- `unknown` @ 14:22:57 `NIFTY|OPT|2026-12-29|25250|CE` src=`n06_ctl_breadth` regime=`COMPRESSION` dir=`1` fut=`[None, 25345.0, 25346.1]` quotes=`[None, [129.3, 129.6], [127.6, 127.95]]`

## 4. Original `n06_ctl_breadth` 45d Baseline (context only)
- All 45d net `-1,593,440.29`, closes `3267` (`51.6%` loss), G/R/Idle `5/39/1`, ex-best-2 `-1,645,978.19`
