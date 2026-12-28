"""Trades open during the 24 Dec power cut, and trades opened soon after. Read-only."""
import json
d=json.load(open('D:/ApexOptions/data/paper/2026-12-24.json'))
A,B=1798095808,1798096833
R=[]
for k,v in d.items():
  for t in v['trades']:
    if t['t_in']<=A+5 and t['t_out']>=A: R.append((t['t_out'],k,t))
R.sort(key=lambda r:r[0])
print(len(R))
for x,k,t in R:
  print(f"{k:22s} {t['strike']:.0f}{t['rr']} {t['expiry'][5:]} in {t['time_in']} {t['entry']:.2f} out {t['time_out']} {t['exit']:.2f} bid {t.get('exit_bid')} best {t.get('best_prem')} trig {t.get('exit_trigger_px')} dly {t.get('exit_fill_delay_s')} stale {t.get('stale_exit')} age {t.get('exit_quote_age')} {t['ret_pct']:+.1f}% rs {t['pnl_rs']:.0f} net {t.get('net_rs')} lots {t['lots']} | {t['reason']} | gtpk {t.get('gt_peak')} fl {t.get('earned_floor_pct')} stop_spot {t.get('stop_spot')} tgt {t.get('target_spot')} fut_in {t['fut_in']} gx {t.get('gx')} gap {t.get('gap')}")
print('--- entries 12:50-14:00')
for k,v in d.items():
  for t in v['trades']:
    if B<=t['t_in']<=B+2700: print(k,t['strike'],t['rr'],t['time_in'],t['entry'],t['time_out'],t['exit'],t['why'][:110],t['reason'][:50])
