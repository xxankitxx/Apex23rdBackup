import json,glob,os,csv
os.chdir('D:/ApexOptions'); out=[]
for f in sorted(glob.glob('data/paper/2026-*.json')):
    try: b=json.load(open(f,encoding='utf-8')).get('apex_edge')
    except Exception as e: print(f,e); continue
    if not b: print(f,'no book'); continue
    for t in b['trades']:
        ed=t.get('edge_in') or {}; pb=t.get('pb') or {}
        out.append(dict(day=f[-15:-5],t_in=t.get('t_in'),t_out=t.get('t_out'),time_in=t['time_in'],time_out=t.get('time_out'),key=t['key'],side=t['rr'],entry=t['entry'],exit=t.get('exit'),ret=t.get('ret_pct',t.get('ret')),best=t.get('best_prem'),reason=t.get('exit_reason',t.get('reason')),dte=t.get('dte_in'),iv=t.get('iv_in'),delta=t.get('delta_in'),rng=pb.get('rng'),f=pb.get('f'),origin=pb.get('origin'),ext=pb.get('ext_px'),spot=t.get('spot_in')))
if out:
    w=csv.DictWriter(open('research/live24dec/agents/10_work/live.csv','w',newline=''),out[0].keys()); w.writeheader(); w.writerows(out)
print(len(out)); T=json.load(open('data/paper/2026-12-24.json',encoding='utf-8'))['apex_edge']['trades']
print([k for k in T[0]][-60:])
for r in out[-9:]: print(r)
L=[r for r in out if r['day']>='2026-11-09']; print(len(L),sum((r['ret'] or 0)<=0 for r in L))
