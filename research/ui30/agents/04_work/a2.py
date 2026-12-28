import pickle,time,json
from collections import Counter,defaultdict
D=pickle.load(open('slim.pkl','rb'))
hm=lambda t:time.strftime('%H:%M:%S',time.gmtime(t+19800))
for d,R in D.items():
    print('=====',d)
    ev=Counter()
    for r in R:
        if r['trade'] and r.get('fv'):
            f=r['fv'];ev[(f.get('exit_verdict'),f.get('size_test'),r['reading'][4])]+=1
    print(ev)
    for r in R:
        for s in r.get('stages') or []:
            i,st=s
            for k,v in st.items():
                if isinstance(v,dict):
                    print(hm(r['at']),str(i)[:75],k,v.get('clock'),'net',v.get('net'),'cov',v.get('coverage'),'score',v.get('score'),'lag',v.get('lag'),'gap',v.get('gap'),'call',json.dumps(v.get('call')))
    # flat outage by minute
    c=defaultdict(Counter)
    for r in R:
        if not r['trade']:
            c[hm(r['at'])[:4]+'0'][('shown' if r['reading'][2] is not None else 'halt' if r['halted'] else 'no')]+=1
    print({k:dict(v) for k,v in c.items()})
