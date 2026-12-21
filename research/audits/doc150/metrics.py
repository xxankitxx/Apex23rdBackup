import random, statistics as stats
def stats_for(rows,mode):
    v=[r[mode] for r in rows]
    assert v and None not in v
    won=mode+"_won" if mode!="gross" else "gross_won"
    lost=mode+"_lost" if mode!="gross" else "gross_lost"
    head=mode+"_" if mode!="gross" else ""
    pos=sum(r[won] for r in rows)
    neg=sum(r[lost] for r in rows)
    equity=peak=draw=0
    for r in sorted(rows,key=lambda a:a['day']):
        equity+=r[mode]
        peak=max(peak,equity)
        draw=max(draw,peak-equity)
    return dict(days=len(v),trades=sum(r['trades'] for r in rows),wins=sum(r[head+'wins'] for r in rows),
        losses=sum(r[head+'losses'] for r in rows),green=sum(x>0 for x in v),red=sum(x<0 for x in v),
        flat=v.count(0),idle=sum(r['trades']==0 for r in rows),won=round(pos,2),lost=round(neg,2),
        pnl=round(sum(v),2),median=round(stats.median(v),2),best=max(v),worst=min(v),worst_day=rows[v.index(min(v))]['day'],
        positive_days=round(sum(x for x in v if x>0),2),negative_days=round(sum(x for x in v if x<0),2),
        charges=round(sum(r.get(mode+'_charges',0) for r in rows),2),
        ex_best=round(sum(v)-max(v),2),ex_three=round(sum(sorted(v)[:-3]),2),max_closed_drawdown=round(draw,2),
        profit_factor=round(pos/-neg,3) if neg else None)


def compare(ds,idx,mode,ctrl,test):
    days=sorted(d for d in ds if all(idx[d,k][mode] is not None for k in (ctrl,test)))
    if not days:
        return {}
    dif=[idx[d,test][mode]-idx[d,ctrl][mode] for d in days]
    n=len(dif)
    # Descriptive circular, three-session blocks, paired by day. Not an out-of-sample test.
    rng=random.Random(149)
    blocks=[(dif+dif+dif)[i:i+3] for i in range(n)]
    rep=sorted(sum(x for block in rng.choices(blocks,k=(n+2)//3) for x in block)/n
               if n%3==0 else sum(sum(rng.choices(blocks,k=(n+2)//3),[])[:n])/n for _ in range(5000))
    return dict(baseline=ctrl,challenger=test,mode=mode,days=n,better=sum(x>0 for x in dif),
        worse=sum(x<0 for x in dif),tied=dif.count(0),gain=round(sum(dif),2),median=round(stats.median(dif),2),
        best_day=days[dif.index(max(dif))],best=round(max(dif),2),worst_day=days[dif.index(min(dif))],
        worst=round(min(dif),2),gain_ex_best=round(sum(dif)-max(dif),2),mean=round(sum(dif)/n,2),
        block_low=round(rep[124],2),block_high=round(rep[4874],2))


