import json,glob,os,datetime as dt
T=dt.timezone(dt.timedelta(hours=5,minutes=30)); hm=lambda t:dt.datetime.fromtimestamp(t,T).strftime('%H:%M:%S')
for p in sorted(glob.glob('D:/ApexOptions/data/paper/2026-*.json')):
    d=os.path.basename(p)[:10]
    if d<'2026-11-17': continue
    j=json.load(open(p,encoding='utf-8')); m=[(t['t_in'],t['t_out']) for t in j['conductor_f2']['trades']]
    for t in j['orbfade']['trades']:
        x=t.get('trigger_t') or t['t_in']; busy=any(a-15<=x<=b for a,b in m); last=max([b for a,b in m if b<x],default=None); w=t.get('weather_trig') or {}
        print(d,hm(x),t['rr'],'account busy' if busy else 'free','idle min',None if last is None else round((x-last)/60),{k:v for k,v in w.items() if 'idle' in k or 'since' in k},'ret',round(t['ret_pct'],1))
