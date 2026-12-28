# engine starts inside market hours (gaps of >90 s in the once-a-minute journal lines) and account trades open across them
import json,glob,os,pickle
X=pickle.load(open('D:/ApexOptions/research/books25dec/agents/18_work/ex.pkl','rb'))
import datetime
for d,D in X.items():
    ts=[]
    for l in open(f'D:/ApexOptions/data/paper/conductor_{d}.jsonl',encoding='utf-8'):
        try: ts.append((json.loads(l)['t']))
        except Exception: print(d,'torn line')
    day0=datetime.datetime.fromisoformat(d+'T09:15:00+05:30').timestamp(); ts=[t for t in ts if day0<=t<=day0+22500]
    T=D['books']['conductor']['trades']
    for a,b in zip(ts,ts[1:]):
        if b-a>75 and not any(t['t_in']<=a+61 and t['t_out']>=b-61 for t in T):
            f=lambda t:datetime.datetime.fromtimestamp(t).strftime('%H:%M:%S')
            held=[(n,t['src'],t['ret_pct']) for n,bk in D['books'].items() if n.startswith('conductor') for t in bk['trades'] if t['t_in']<a and t['t_out']>b]
            print(d,'quiet',f(a),f(b),round(b-a),'s; accounts holding across',len(held),held[:4])
