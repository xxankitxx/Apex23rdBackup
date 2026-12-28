"""Second pass, rules fixed first.
1 Stale-quote check: quote packets 09:20-12:30 on the 4 contracts; group by print above ask / inside / below bid; mean change of the
  next book's best ask and best bid (first depth packet after the quote) against the quote's own ask / bid. Buy cost = next ask - quote ask.
2 Re-run each account's money with every leg at the NEXT book, at +1 s and at +2 s, resizing lots each time by the engine's rule.
3 Signal to fill: best ask at the trigger second against the fill; best bid at the exit decision against the fill.
4 Receipt lag: receive time minus exchange stamp."""
import runpy,io,contextlib,bisect,statistics as st
with contextlib.redirect_stdout(io.StringIO()): g=runpy.run_path('D:/ApexOptions/research/live24dec/agents/18_work/fills.py')
B,Q,D,walk,at,qat,charges=[g[k] for k in('B','Q','D','walk','at','qat','charges')]
a0=1798084200;a1=1798095600
G={'above ask':[], 'at/inside':[], 'below bid':[]}
for k in Q:
    ts=[x[0] for x in B[k]]
    for s,b,bq,a,aq,l,_ in Q[k]:
        if not a0<s<a1:continue
        i=bisect.bisect_right(ts,s)
        if i>=len(ts) or ts[i]-s>3:continue
        lv=B[k][i][1];z='above ask' if l>a+.001 else 'below bid' if l<b-.001 else 'at/inside'
        G[z].append((lv[0][4]-a,lv[0][0]-b))
for z,v in G.items(): print(z,len(v),'share %.1f%%'%(100*len(v)/sum(map(len,G.values()))),'next ask - ask %.3f'%st.mean(x[0] for x in v),'next bid - bid %.3f'%st.mean(x[1] for x in v))
print('receipt lag s: depth',[round(st.quantiles([x for x in L],n=20)[j],2) for L in [[r[0]-r2 for r,r2 in []] or [0,0]] for j in(0,)])
import json
lag=[]
for l in open(g['W']+'opt.jsonl'):
    r=json.loads(l)
    if '4.2!' in r['d'][0] and a0<r['t']/1e9<a1:lag.append(r['t']/1e9-r['d'][1])
q=st.quantiles(lag,n=20);print('depth recv - exchange stamp: 5%% %.2f median %.2f 95%% %.2f'%(q[0],q[9],q[18]))
def money(b,mode):
    cap=100000.;out=[]
    for t in b['trades']:
        k=t['key'].split('|',3)[3]
        def px(T,q,buy):
            x=at(k,T) if mode=='A' else at(k,T,1) if mode=='N' else at(k,T+mode)
            return walk(x[1],q,buy)[0]
        n=40
        while n and (lambda q:q*px(t['t_in'],q,1)+charges(q,q*px(t['t_in'],q,1),1)>cap)(n*65):n-=1
        q=n*65;p=px(t['t_in'],q,1);s=px(t['t_out'],q,0)
        net=(s-p)*q-charges(q,q*p,1)-charges(q,q*s,0);cap+=net;out.append((n,round(net)))
    return round(cap),out
for a,b in D.items():
    print(a,'booked',b['capital'])
    for m in('A','N',1,2):print('   ',m,*money(b,m))
print('signal -> fill')
seen=set()
for a,b in D.items():
    for t in b['trades']:
        k=t['key'].split('|',3)[3];q=t['qty']
        for leg,T0,T,p,buy in(('buy',t['trigger_t'],t['t_in'],t['fill_entry'],1),('sell',t.get('exit_trigger_t'),t['t_out'],t['fill_exit'],0)):
            if T0 is None or (k,T) in seen:continue
            seen.add((k,T));x=qat(k,T0);y=qat(k,T);r=x[3] if buy else x[1]
            print(f"{leg} {k} {T-T0:.2f}s quote at signal bid {x[1]} ask {x[3]} ltp {x[5]} -> fill {p:.2f} worse by Rs {((p-r) if buy else (r-p))*q:+.0f}; print above ask at fill {y[5]>y[3]}, below bid {y[5]<y[1]}")
tot=lambda b:(sum(t['fees_rs'] for t in b['trades']),sum(((t['fill_entry']-(qat(t['key'].split('|',3)[3],t['t_in'])[1]+qat(t['key'].split('|',3)[3],t['t_in'])[3])/2)+((qat(t['key'].split('|',3)[3],t['t_out'])[1]+qat(t['key'].split('|',3)[3],t['t_out'])[3])/2-t['fill_exit']))*t['qty'] for t in b['trades']),sum(t['pnl_rs'] for t in b['trades']))
for a,b in D.items():print(a,'fees %.0f spread %.0f old-style gross %.0f'%tot(b))
