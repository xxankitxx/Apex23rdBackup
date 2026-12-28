"""Critic's tape pass (run once per tape). Index delay on three different ways of counting; four live contracts' quotes, prints and books; busy options' print stamps."""
import gzip,json,sys,re,pickle,collections
f,out=sys.argv[1:3]
W={'63989':'25350CE','64020':'25400PE','64036':'25450PE','55329':'25500PE'}
idx=[];Q=collections.defaultdict(list);B=collections.defaultdict(list);P=collections.defaultdict(list);wk={}
lo,hi=(36000,37200) if 'p2' not in f else (50400,51600)     # 10:00-10:20 and 14:00-14:20 for the clock test
try:
    with gzip.open(f,'rb') as g:
        for ln in g:
            if ln[:9]==b'{"k":"reg':
                for r in json.loads(ln)['d']:
                    if r.get('kind')=='opt' and r.get('week')==0: wk[r['token']]=r['key']
                continue
            if ln[:8]!=b'{"k":"p"': continue
            t=int(ln[13:32])/1e9; h=ln[33:60]
            if b'NIFTY 50"' in h and b'"4.1!NIFTY 50"' in h:
                d=json.loads(ln)['d']; idx.append((t,int(d[-2]))); continue
            m=re.search(rb'"4\.([12])!(\d+)"',h)
            if not m: continue
            k=m[2].decode(); s=(t+19800)%86400
            if k in W:
                d=json.loads(ln)['d']
                if m[1]==b'2': B[W[k]].append((t,d[1],d[2]))
                elif len(d)==23: Q[W[k]].append((t,d[2],d[6],d[7],d[8],d[9],float(d[21])))
            if m[1]==b'1' and lo<=s<=hi and '4.1!'+k in wk:
                d=json.loads(ln)['d']
                if len(d)==23: P[k].append((t,float(d[21])))
except EOFError: pass
pickle.dump((idx,dict(Q),dict(B),dict(P)),open(out,'wb')); print(f,len(idx),{k:len(v) for k,v in B.items()},len(P))
