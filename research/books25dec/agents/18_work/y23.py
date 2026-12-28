# since 23 Dec: accounts side by side, and how the shadows differ from the live pair
import pickle
X=pickle.load(open('ex.pkl','rb'))
for d in('2026-12-23','2026-12-24'):
    for n in('conductor','conductor_y23','conductor_pf','conductor_p4','conductor_pp','conductor_pl'):
        b=X[d]['books'].get(n); 
        if b: print(d,n,round(b['capital']),[(t['src'],t['time_in'],t['key'][-8:],t['ret_pct'],t.get('exit_plan')) for t in b['trades']])
    for s in('apex_edge','spot_orb45','ts_c20_9y','noise_brk'): print('   source',s,[(t['time_in'],t['key'][-8:],t['ret_pct'],t['time_out']) for t in X[d]['books'][s]['trades']])
print([ (e['time'],e['event'],e.get('book'),str(e.get('why'))[:80]) for n in('conductor_p4','conductor_pp','conductor_pf') for e in X['2026-12-24']['ev'][n] if e['event'] in('rule_block','occupied','pending','lost_priority','release')])
# was the tie order right? every lost_priority against the member order, live account
import collections as C; c=C.Counter()
for d,D in X.items():
    for e in D['ev']['conductor']:
        if e['event']=='lost_priority': c[(d[:7] if d<'2026-12' else d, e['book'],e['to'])]+=1
print(c.most_common(40))
# lateness: the account's own decision and trigger
z=[abs(e['t']-e['t']) for D in X.values() for e in D['ev']['conductor'] if e['event']=='entry']
z=[(e['t']-e['trigger']) for D in X.values() for e in D['ev']['conductor'] if e['event']=='entry' and e.get('trigger')]
import numpy as np; print('signal to account entry s median 95 max',np.percentile(z,[50,95,100]).round(2),len(z))
