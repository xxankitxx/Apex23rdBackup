import json,glob,os,datetime as dt
T=dt.timezone(dt.timedelta(hours=5,minutes=30)); hm=lambda t:dt.datetime.fromtimestamp(t,T).strftime('%H:%M:%S')
for p in sorted(glob.glob('D:/ApexOptions/data/paper/2026-??-??.json')):
    d=os.path.basename(p)[:10]
    if d<'2026-10-23': continue
    j=json.load(open(p,encoding='utf-8')); o=[]
    for b in ('spot_orb45','spot_orb45_r002','spot_orb45_r003','spot_orb45_r005'):
        v=j.get(b)
        if not v: continue
        done=v.get('orb_done') or []; tr=[(t['rr'],t.get('trigger_time') or hm(t['t_in'])) for t in v['trades']]
        burned=[('CE' if x>0 else 'PE') for x in done if ('CE' if x>0 else 'PE') not in [a for a,_ in tr]]
        o.append(f"{b[10:] or 'base'} {tr} BURNED {burned}" if burned else f"{b[10:] or 'base'} {tr}")
    print(d,' | '.join(o))
