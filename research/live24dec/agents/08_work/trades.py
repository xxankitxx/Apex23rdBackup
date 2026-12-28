"""Agent 08: which book trades were open when the feed stopped (last message 14:48:06 laptop clock) until it came back 14:50:31, with their exit after it; and entries in the 5 minutes after. Counts only."""
import json,collections
d=json.load(open(r'D:\ApexOptions\data\paper\2026-12-24.json')); G0,G1='14:48:06','14:50:31'; op=[]; ins=[]; aft=[]; f=None; n=0
for b,v in d.items():
    if not isinstance(v,dict): continue
    for t in v.get('trades') or []:
        n+=1; f=f or sorted(t); a=str(t.get('time_in')); z=str(t.get('time_out'))
        if a<=G0 and z>=G0: op.append((b,a,z,t['rr'],int(t['strike']),t.get('pnl_net',t.get('pnl')),t.get('reason') or t.get('exit_why') or t.get('why_out')))
        if G0<a<G1: ins.append((b,a))
        if G1<=a<'14:55:32': aft.append((b,a,t['rr'],int(t['strike'])))
print('trades',n,'fields',f); print('open across the drop',len(op)); [print(' ',o) for o in sorted(op,key=lambda q:q[2])]; print('entries inside',ins); print('entries in the 5 min after',len(aft),aft)
