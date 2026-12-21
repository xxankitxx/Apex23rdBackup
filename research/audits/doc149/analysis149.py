"""Paired accounting and observed-data reconciliation for report 149."""
import csv, random, math, statistics as stats
from collections import Counter
from score import MAIN, NAMES, HERE, ROOT, BASE, save, data, CASH


def group(records,**where):
    return [x for x in records if all(x[k]==v for k,v in where.items())]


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


def reconcile(done,idx,trades):
    folder=HERE.parent/"doc148_results"
    def read(name):
        f=folder/(name+".csv")
        if not f.exists():
            return []
        with f.open(encoding="utf-8-sig",newline="") as fp:
            return list(csv.DictReader(fp))
    historical={r["day"]:r for r in read("daily")}
    variants={(r["day"],r["route"]):r for r in read("routes")}
    details=[]
    rows=[]
    for day in sorted(done):
        if day in historical:
            old=historical[day]
            paper=ROOT/"data/paper"/(day+".json")
            if not paper.exists():
                continue
            live=data(paper)["conductor"]["trades"]
            replay=group(trades,day=day,account=MAIN[0])
            assert abs(sum(t["pnl_rs"] for t in live)-float(old['recorded']))<.02
            used=set()
            for i,t in enumerate(live):
                opts=[r for r in replay if r["n"] not in used and t["src"]==r["source"] and
                      t["key"]==r["contract"] and abs(t["t_in"]-r["tin"])<=2]
                z=min(opts,key=lambda r:abs(r["tin"]-t["t_in"])) if opts else {}
                if z:
                    used.add(z["n"])
                details.append(dict(day=day,live_n=i+1,source=t["src"],contract=t["key"],live_in=t["time_in"],
                    live_out=t["time_out"],live_pnl=t["pnl_rs"],replay_n=z.get("n"),replay_in=z.get("entry_time"),
                    replay_out=z.get("exit_time"),replay_pnl=z.get("gross"),live_entry=t["entry"],live_exit=t["exit"],
                    replay_entry=z.get("entry"),replay_exit=z.get("exit")))
            for z in replay:
                if z['n'] not in used:
                    details.append(dict(day=day,source=z['source'],contract=z['contract'],replay_n=z["n"],replay_in=z["entry_time"],
                        replay_out=z["exit_time"],replay_pnl=z["gross"],replay_entry=z["entry"],replay_exit=z["exit"]))
            row=idx[day,MAIN[0]]
            rows.append(dict(day=day,account=MAIN[0],before="recorded paper",old_n=len(live),engine_n=len(replay),
                old_gross=float(old['recorded']),engine_gross=row['gross'],old_net=float(old["fees"]),
                engine_net=row["touch"],matched=len(used)))
        for k,name in zip(MAIN[1:],("PB_OR","PB_OR_failed")):
            if (day,name) not in variants:
                continue
            old=variants[day,name]
            row=idx[day,k]
            rows.append(dict(day=day,account=k,before="source fill reconstruction",old_n=int(old["orders"]),
                engine_n=row["trades"],old_gross=float(old["ltp"]),engine_gross=row["gross"],
                old_net=float(old["fees"]),engine_net=row['touch']))
    save("doc148_vs_engine",rows)
    save("live_matches",details)
    return rows,details


def summarize(days,idx,trades):
    common={}
    summary=[]
    paired=[]
    attribution=[]
    overlap=[]
    runner=[]
    for mode in ("gross","fees","touch","depth","stress"):
        complete=common[mode]=[d for d in days if all(idx[d,k][mode] is not None for k in MAIN)]
        # Require a complete common set across the three core accounts for the main comparison.
        for k in NAMES:
            valid=[d for d in complete if idx[d,k][mode] is not None]
            windows={'pooled':valid,'Oct–Nov':[d for d in valid if d<'2026-12'],
                     'Dec':[d for d in valid if d>='2026-12']}
            for cohort,subset in windows.items():
                if subset:
                    summary.append(dict(mode=mode,cohort=cohort,account=k,
                        **stats_for([idx[d,k] for d in subset],mode)))
        for ctrl,test in [(MAIN[0],MAIN[1]),(MAIN[0],MAIN[2]),(MAIN[1],MAIN[2]),(MAIN[1],"audit_with_leader"),
                          (MAIN[2],"audit_reclaim"),(MAIN[2],"audit_confirm"),("audit_reclaim","audit_confirm"),
                          ("reclaim","confirmed")]:
            x=compare(complete,idx,mode,ctrl,test)
            if x:
                paired.append(x)
    for k in NAMES:
        rows=[x for x in trades if x['day'] in common['touch'] and idx[x['day'],k]['touch'] is not None and x['account']==k]
        for src in sorted({x['source'] for x in rows}):
            ts=group(rows,source=src)
            v=[t["touch_pnl"] for t in ts]
            attribution.append(dict(account=k,source=src,trades=len(ts),positive=sum(g>0 for g in v),negative=sum(g<0 for g in v),
                gross=round(sum(t["gross"] for t in ts),2),won=round(sum(g for g in v if g>0),2),
                lost=round(sum(g for g in v if g<0),2),net=round(sum(v),2),charges=round(sum(t['touch_charges'] for t in ts),2),
                never_3=sum(t['peak_pct']<3 for t in ts),peak10_red=sum(t['peak_pct']>=10 and t['touch_pnl']<0 for t in ts),
                book20=sum(t['exit']>=1.2*t['entry']-1e-8 for t in ts),median_seconds=stats.median(t['hold_s'] for t in ts)))
    def key(t):
        return (t["day"],t["source"],t["contract"],t["tin"])
    for ctrl,test in [(MAIN[0],MAIN[1]),(MAIN[0],MAIN[2]),(MAIN[1],MAIN[2]),(MAIN[2],"audit_confirm"),(MAIN[2],"audit_reclaim")]:
        ds={d for d in common["touch"] if idx[d,test]["touch"] is not None}
        a,b=[{key(t):t for t in trades if t["day"] in ds and t["account"]==k} for k in (ctrl,test)]
        shared=a.keys() & b.keys()
        new=b.keys()-a.keys()
        dropped=a.keys()-b.keys()
        for src_key,t in sorted(a.items()):
            if t["exit"]>=1.2*t["entry"]-1e-8:
                runner.append(dict(baseline=ctrl,challenger=test,day=t['day'],source=t['source'],contract=t['contract'],
                    time=t['entry_time'],base_pct=t['ret_pct'],base_net=t['touch_pnl'],same_fill=src_key in shared,
                    alt_pct=b.get(src_key,{}).get('ret_pct'),alt_net=b.get(src_key,{}).get('touch_pnl')))
        missed=sum(a[i]['touch_pnl'] for i in dropped if a[i]['touch_pnl']>0)
        avoided=-sum(a[i]['touch_pnl'] for i in dropped if a[i]['touch_pnl']<0)
        added=sum(b[i]['touch_pnl'] for i in new)
        changed=sum(b[i]['touch_pnl']-a[i]['touch_pnl'] for i in shared)
        net=sum(idx[d,test]["touch"]-idx[d,ctrl]["touch"] for d in ds)
        assert abs(net-(-missed+avoided+added+changed))<.05
        overlap.append(dict(baseline=ctrl,challenger=test,days=len(ds),shared=len(shared),lost_winners=sum(a[i]['touch_pnl']>0 for i in dropped),
            avoided_losses=sum(a[i]['touch_pnl']<0 for i in dropped),new=len(new),wins_missed=round(missed,2),
            losses_saved=round(avoided,2),new_net=round(added,2),shared_change=round(changed,2),gain=round(net,2)))
    for name,items in [('summary',summary),('paired',paired),('sources',attribution),('overlap',overlap),('runners',runner)]:
        save(name,items)
    return common,summary,paired,attribution,overlap,runner
