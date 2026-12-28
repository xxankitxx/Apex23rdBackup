"""Pull the fields recorded live on every trade (data/paper/DAY.json) into one small file. Read only."""
import json,glob,os,re,sys
os.chdir('D:/ApexOptions')
out=open('research/live23dec/L/trades.jsonl','w',encoding='utf-8')
def scal(d):
    r={}
    for k,v in (d or {}).items():
        if isinstance(v,(int,float,str,bool)) or v is None:
            r[k]=v[:120] if isinstance(v,str) else v
    return r
for f in sorted(glob.glob('data/paper/20??-??-??.json')):
    day=os.path.basename(f)[:10]
    d=json.load(open(f,encoding='utf-8'));n=0
    for b,x in d.items():
        if not isinstance(x,dict):continue
        for t in x.get('trades') or []:
            r=scal(t);r['day']=day;r['book']=b
            c=t.get('conviction')
            if isinstance(c,dict):
                r['conv']=scal(c);r['conv']['chips']=c.get('chips');r['conv']['cc']=c.get('chips_checked')
                q=c.get('reach') or {};r['conv']['reach']=scal(q);r['conv']['reach']['p']=q.get('p')
            for k in ('signal','edge_in','weather_trig','edge_trig'):r[k]=scal(t.get(k)) if isinstance(t.get(k),dict) else None
            r['adv']={k:v.get('veto') for k,v in (t.get('advisors') or {}).items() if isinstance(v,dict)}
            wh=t.get('weather_hold') or []
            r['wh60']=scal(wh[0]) if wh and isinstance(wh[0],dict) else None
            r['other']=[k for k,v in t.items() if isinstance(v,(dict,list))]
            out.write(json.dumps(r)+'\n');n+=1
    print(day,n,flush=True)
