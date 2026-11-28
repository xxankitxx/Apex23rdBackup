| Class | What | Trades | Days (up) | Winners | Sum of days | Without best day | Normal / expiry | Account, behind the pool (days better/worse; trades taken) | Account, tier-2 filler | vs random minute with the day (z, p) |
|---|---|---|---|---|---|---|---|---|---|---|
| `vr` | VR v1: reclaim of the running average (TWAP) after a failed break, day 70 % on one side | 27 | 11 (5) | 11 | +25.9 | -19.3 | -20.8 / +46.7 | -163.7 (4/7; 22) | -2.9 (6/5; 7 take-overs) | +0.43, 0.32 |
| `vr_vwap` | VR v1 on the future's true session VWAP | 18 | 7 (2) | 8 | +41.8 | -36.2 | -19.7 / +61.5 | -185.2 (3/4; 13) | -17.5 (3/4; 6 take-overs) | +0.89, 0.19 |
| `vr_share85` | VR, day 85 % on one side | 12 | 8 (4) | 4 | +27.4 | -17.9 | -10.0 / +37.3 | -44.1 (3/4; 10) | -8.0 (3/4; 3 take-overs) | +0.05, 0.46 |
| `vr_5min` | VR, the failed break lasted 5+ minutes | 8 | 6 (3) | 5 | +48.0 | -1.6 | -1.6 / +49.6 | -23.0 (2/4; 7) | +44.6 (3/3; 3 take-overs) | +1.18, 0.12 |
| `sq` | SQ v1 (flawed first-cross): tight 15-min box broken with the day | 14 | 7 (2) | 5 | -56.9 | -67.7 | -23.1 / -33.8 | -252.9 (0/6; 11) | -186.3 (0/6; 2 take-overs) | -1.18, 0.88 |
| `sq2` | SQ2 = sq_expand: tight 15-min box broken with the day (first cross) | 26 | 12 (6) | 12 | +216.5 | +51.3 | +40.7 / +175.8 | +51.8 (4/6; 20) | -21.4 (3/7; 8 take-overs) | +1.33, 0.10 |
| `l2` | L2 v1 (flawed first-cross): second leg after a 20-min shallow pause | 1 | 1 (1) | 1 | +6.7 | +0.0 | +6.7 / +0.0 | +0.0 (0/0; 0) | +0.0 (0/0; 0 take-overs) | -0.14, 0.47 |
| `l22` | L2 v2: second leg after a 20-min pause that gave back < 38 % of the leg | 14 | 7 (3) | 6 | +3.9 | -28.2 | -1.0 / +5.0 | +27.9 (4/1; 8) | +44.0 (4/1; 5 take-overs) | -0.89, 0.81 |
| `l22_p10` | L2 v2, 10-min pause | 22 | 10 (6) | 10 | +30.5 | +4.7 | +44.5 / -14.0 | +20.2 (4/2; 10) | +36.4 (4/2; 5 take-overs) | -0.30, 0.59 |
| `l22_p30` | L2 v2, 30-min pause | 12 | 7 (3) | 5 | +8.2 | -23.9 | +4.3 / +3.9 | +35.2 (4/1; 7) | +44.0 (4/1; 5 take-overs) | -0.80, 0.78 |
| `l22_ret25` | L2 v2, pause gave back < 25 % | 11 | 6 (3) | 5 | +10.3 | -32.5 | +21.8 / -11.6 | +65.3 (3/1; 6) | +84.9 (3/1; 4 take-overs) | -0.77, 0.76 |
| `h1` | H1: first-hour range break after 10:15, BANKNIFTY and FINNIFTY beyond their own ranges | 9 | 8 (3) | 4 | +26.2 | -30.2 | +46.7 / -20.5 | -2.1 (0/1; 1) | -7.5 (0/1; 1 take-overs) | -0.01, 0.47 |
| `h1_alone` | H1 control: the index alone, no sister agreement | 12 | 9 (4) | 5 | -4.4 | -60.7 | +42.5 / -46.9 | +2.9 (1/0; 2) | -6.1 (0/1; 2 take-overs) | -0.41, 0.63 |
| `h1_rearm` | H1, a side may fire again after 20 min back inside | 10 | 8 (3) | 4 | +22.7 | -33.6 | +43.3 / -20.5 | -6.2 (0/2; 2) | -11.7 (0/2; 1 take-overs) | -0.24, 0.57 |
| `h1_loose` | H1, sisters only on the trade's side of their own open | 10 | 8 (4) | 5 | +8.8 | -47.5 | +55.7 / -46.9 | -1.2 (0/1; 1) | -6.7 (0/1; 1 take-overs) | -0.27, 0.58 |
| `nh` | NH v1 (flawed first-cross): new day extreme after noon on a trend day | 1 | 1 (1) | 1 | +6.7 | +0.0 | +6.7 / +0.0 | +0.0 (0/0; 0) | +0.0 (0/0; 0 take-overs) | -0.45, 0.62 |
| `nh2` | NH v2: new day extreme after 12:00 (stood 10 min), day 0.17 % from the open, opposite extreme in the first hour | 14 | 7 (3) | 5 | +48.6 | -35.4 | +63.1 / -14.4 | +23.7 (3/1; 8) | +43.4 (3/1; 4 take-overs) | -0.66, 0.74 |
| `nh2_from11` | NH v2 from 11:00 | 16 | 7 (4) | 7 | +109.0 | +25.0 | +107.0 / +2.0 | +23.7 (3/1; 8) | +43.4 (3/1; 4 take-overs) | -0.13, 0.53 |
| `nh2_age20` | NH v2, the extreme stood 20 min | 13 | 7 (3) | 5 | +49.2 | -34.8 | +63.1 / -13.8 | +23.8 (3/1; 7) | +43.4 (3/1; 4 take-overs) | -0.66, 0.73 |
| `nh2_noearly` | NH v2 without the first-hour condition | 16 | 8 (3) | 5 | +17.9 | -66.1 | +49.1 / -31.2 | +22.4 (3/2; 9) | +36.6 (3/2; 5 take-overs) | -0.99, 0.84 |
