# five-level book around every buy and sale second of the best-four books' trades (all their own trades), from the raw tape
import sys,gzip,json,glob,re,pickle,os,zlib
sys.path.insert(0,'D:/ApexOptions/research/loss30'); import tools as L
W='D:/ApexOptions/research/loss30/agents/30_work/'; os.makedirs(W+'dep',exist_ok=True)
for d in sys.argv[1:]:
    want={}
    ex={(r.rr,r.strike):r.expiry for r in L.facts()[lambda x:x.day==d][['rr','strike','expiry']].drop_duplicates().itertuples()}
    for b in ('apex_edge','orb_right','sq_expand','rev_fbreak'):
        for r in L.legs(b,d):
            e=r.get('expiry') or ex.get((r['rr'],r['strike']))
            for s in (r['a'],r['z']): want.setdefault(f"NIFTY|OPT|{e}|{int(r['strike'])}|{r['rr']}",set()).add(int(s))
    D=L.B.day(d); base=D.base; out={}
    ps=sorted(glob.glob(f'D:/ApexOptions/data/ticks/{d}*.jsonl.gz'),key=lambda p:int((re.search(r'\.p(\d+)\.',p) or [0,1])[1]))
    nd=0
    for p in ps:
        tok={}; rx=None
        try:
            for l in gzip.open(p,'rb'):
                if l.startswith(b'{"k":"reg"'):
                    for it in json.loads(l)['d']:
                        if it['key'] in want and it.get('depth_token'): tok[it['depth_token']]=it['key']
                    rx=re.compile(b'|'.join(re.escape(('"'+t+'"').encode()) for t in tok)) if tok else None; continue
                if rx is None or b'"4.2!' not in l[:60] or not rx.search(l[:80]): continue
                r=json.loads(l); k=tok[r['d'][0]]; s=int(r['t'])/1e9-base; nd+=1
                for w in want[k]:
                    if -8<=s-w<=3: out.setdefault((k,w),[]).append((s-w,r['d']))
        except (EOFError,OSError,zlib.error): pass
    pickle.dump(dict(want=want,out=out),open(W+f'dep/{d}.pkl','wb')); print(d,len(want),sum(map(len,want.values())),'covered',len(out),nd,flush=True)
