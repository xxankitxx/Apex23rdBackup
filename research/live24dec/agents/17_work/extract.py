"""Agent 17: one price per second (index, NIFTY 29-Dec options) from both 24 Dec tapes, streamed."""
import gzip,sys,numpy as np,re,json,time
import json as J
T0=1798083900 # 09:15:00 IST
N=23000
def lines(p):          # the first tape has no end marker: the power went at 12:33:28
    h=gzip.open(p,'rt',encoding='utf8',errors='replace')
    try:
        for l in h: yield l
    except EOFError: print('tape ends without a marker:',p[-28:])
tok={};px={};last={}
t=time.time()
for f in ('data/ticks/2026-12-24.jsonl.gz','data/ticks/2026-12-24.p2.jsonl.gz'):
    for l in lines(r'D:/ApexOptions/'+f):
        if l.startswith('{"k":"reg"'):
            for x in J.loads(l)['d']:
                if x['key']=='NIFTY|SPOT' or x['key']=='NIFTY|FUT' or (x['kind']=='opt' and x['sym']=='NIFTY' and x['expiry']=='2026-12-29'):
                    tok[x['token']]=x['key']
            continue
        if not l.startswith('{"k":"p"'): continue
        i=l.find('"d":["')+6; tk=l[i:l.find('"',i)]
        k=tok.get(tk)
        if not k: continue
        
        try: r=J.loads(l)
        except ValueError: continue
        s=int(r['t']/1e9-T0)
        if 0<=s<N:
            a=px.setdefault(k,np.full(N,np.nan)); v=r['d'][2]
            if v and v>0: a[s]=v
print(len(px),round(time.time()-t),'s')
np.savez_compressed(r'D:/ApexOptions/research/live24dec/agents/17_work/sec.npz',**{k.replace('|','_'):v for k,v in px.items()})
