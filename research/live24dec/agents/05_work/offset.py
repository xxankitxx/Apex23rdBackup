"""recv minus exchange time per half hour. args: tape files. NIFTY 50 index, and all 4.1 packets (sampled 1 in 20)."""
import gzip,sys,json,collections
def q(a,p): a=sorted(a); return a[min(len(a)-1,int(p*len(a)))]
for f in sys.argv[1:]:
    idx=collections.defaultdict(list); oth=collections.defaultdict(list); n=0; last=None; back=0; mxback=0
    with gzip.open(f,'rb') as g:
        try:
            for ln in g:
                if not ln.startswith(b'{"k":"p"'): continue
                n+=1; t=int(ln[13:ln.index(b",",13)])
                if last and t<last: back+=1; mxback=max(mxback,last-t)
                last=t
                isn=b'"4.1!NIFTY 50"' in ln[33:60]
                if not isn and (n%20 or b'"4.1!' not in ln[33:50]): continue
                d=json.loads(ln)['d']
                try: ex=int(d[-2])
                except Exception: continue
                if ex<1.7e9: continue
                h=(t//10**9+19800)%86400//1800
                (idx if isn else oth)[h].append(t/1e9-ex)
        except EOFError: print('truncated end')
    print(f.split('/')[-1],'packets',n,'time went backwards',back,'max back ms',mxback/1e6)
    for h in sorted(idx):
        a=idx[h]; o=oth[h] or [0]
        print('%02d:%02d idx n=%5d min %6.2f p05 %6.2f med %6.2f p95 %6.2f | all n=%6d p05 %6.2f med %6.2f p95 %6.2f'%(h//2,h%2*30,len(a),min(a),q(a,.05),q(a,.5),q(a,.95),len(o),q(o,.05),q(o,.5),q(o,.95)))
