import json,csv,sys,importlib.util
d=sys.argv[1]; J=json.load(open(f'data/paper/2026-12-{d}.json',encoding='utf-8')); T=(J.get('books') or J)['conductor']['trades']
rows=[json.loads(l) for l in open(f'research/ui30/doc194/12_work/ladder_{d}.jsonl')]
def fee(q,v,buy): return 1.18*(20+v*.0003563)+v*(.00003 if buy else .0015)
def walk(lv,q,buy):
    left=q;tot=0
    for x in lv:
        p,n=(x[4],x[5]) if buy else (x[0],x[1]); a=min(left,n); tot+=a*p; left-=a
        if not left: return tot/q
    return None
for i,t in enumerate(T):
    q=t['qty']; res={}
    print(f"\n{d} {t['time_in']} {t['strike']} {t['rr']} x{q} booked {t['fill_entry']:.4f}/{t['fill_exit']:.4f} {t['fill_in']}/{t['fill_out']} net {t['net_rs']}")
    for leg in ('in','out'):
        b=leg=='in'; t0=t['t_in' if b else 't_out']; tr=t.get('trigger_t' if b else 'exit_trigger_t') or t0
        fr=[(r[3],walk(r[4][2],q,b),r[4][2][0][5 if b else 1],r[4][2][0][4 if b else 0]) for r in rows if r[0]==i and r[1]==leg and len(r[4])==3 and isinstance(r[4][2],list)]
        none=sum(f[1] is None for f in fr); fr=[f for f in fr if f[1]]
        prev=[f for f in fr if f[0]<=t0][-1]; nxt=[f for f in fr if f[0]>t0][0]
        w=[f for f in fr if -3<=f[0]-t0<=3]; wa=[f for f in fr if tr<=f[0]<=t0+5]
        worst=(max if b else min)(w,key=lambda f:f[1]); wafter=(max if b else min)(wa,key=lambda f:f[1]) if wa else nxt
        res[leg]=dict(prev=prev[1],next=nxt[1],worst=worst[1],after=wafter[1])
        print(f"  {leg} trig {tr-t0:+.2f} | book before {prev[0]-t0:+.2f}s {prev[1]:.3f} (best {prev[3]} x{prev[2]}) | next {nxt[0]-t0:+.2f}s {nxt[1]:.3f} (best {nxt[3]} x{nxt[2]}) | worst ±3s {worst[1]:.3f} at {worst[0]-t0:+.2f} | worst decision..+5s {wafter[1]:.3f} at {wafter[0]-t0:+.2f} | uncovered {none}/{none+len(fr)}")
    cash=t['capital_after']-t['net_rs']
    for k in ('prev','next','worst','after'):
        a,s=res['in'][k],res['out'][k]; Q=q
        while Q*a+fee(Q,Q*a,1)>cash: Q-=65
        net=Q*(s-a)-fee(Q,Q*a,1)-fee(Q,Q*s,0)
        print(f"   {k:6} buy {a:.3f} sell {s:.3f} qty {Q} net {net:,.0f} ({net-t['net_rs']:+,.0f})")
