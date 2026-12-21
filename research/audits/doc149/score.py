"""Price frozen full-engine trades using recorded quotes, visible levels and a disclosed fee scenario."""
from pathlib import Path
import csv, datetime as dt, json, math, hashlib, re
from collections import Counter,defaultdict
from worker import TRACK, PAIR, TRIO, POOLS, sha

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
BASE=ROOT/"data/replay/batch/doc149"
OUT=HERE/"results"
DOC=ROOT/"docs/149_FULL_ENGINE_SUMMIT_VS_PAIR_AND_TRIO_19DEC.md"
NAMES={"conductor":"Summit","audit_pair":"Pair","audit_trio":"Trio","audit_with_leader":"Pair + Leader",
       "audit_reclaim":"Trio + reversal","audit_confirm":"Trio + confirmed reversal",
       "reclaim":"Reversal alone","confirmed":"Confirmed alone"}
MAIN=list(NAMES)[:3]
CASH=100000
LOT=65
MODES=["fees","touch","depth","stress"]
SOURCES=["ts_c20_9y","spot_orb45","apex_edge","noise_brk","spot_pb45","rev_fbreak","confirmed","reclaim"]


def save(name,rows):
    if not rows:
        (OUT/(name+".csv")).unlink(missing_ok=True)
        return
    OUT.mkdir(exist_ok=True)
    target=OUT/(name+".csv")
    tmp=target.with_suffix(".tmp")
    with tmp.open("w",newline="",encoding="utf-8-sig") as f:
        w=csv.DictWriter(f,fieldnames=list(dict.fromkeys(k for r in rows for k in r)))
        w.writeheader()
        w.writerows(rows)
    tmp.replace(target)


def data(path):
    return json.loads(path.read_bytes())


def fees(q,value,buy):
    """Current illustrative schedule, one brokerage charge for each 3510-unit slice."""
    service=20*math.ceil(q/3510)+value*(.0003553+.000001)
    return service*1.18+value*(.00003 if buy else .0015)


def book_value(levels,q):
    value=0.
    for px,n in levels:
        take=min(n,q)
        value+=take*px
        q-=take
        if q==0:
            return value
    return None


def valid(side,t,event):
    buy=side=="buy"
    if not event or not event.get("levels"):
        return "missing "+side+" depth"
    if event.get("age") is None or not (0<=event["age"]<=5):
        return "stale "+side+" depth"
    if not event.get("aligned"):
        return "unverified "+side+" depth packet"
    if event.get("depth_age") is None or not 0<=event["depth_age"]<=5:
        return "stale "+side+" depth packet"
    if abs(t["t_in" if buy else "t_out"]-event["t"])>.01:
        return "different "+side+" time"
    if event["key"]!=t["key"]:
        return "different "+side+" contract"
    if not (0<(event.get("bid") or 0)<=(event.get("ask") or 0)):
        return "bad "+side+" quote"
    p=[v[0] for v in event["levels"]]
    if p!=sorted(p,reverse=not buy):
        return "unordered "+side+" levels"
    if abs(p[0]-event["ask" if buy else "bid"])>.011:
        return "depth top mismatch "+side
    if abs(p[0]-t["entry_ask" if buy else "exit_bid"])>.011:
        return "trade quote differs from snapshot "+side
    return ""


def simulate(t,capital,mode,events):
    buy,sell=events
    if mode=="fees":
        a,b=t["entry"],t["exit"]
    else:
        a,b=t.get("entry_ask"),t.get("exit_bid")
        if not (0<(t.get("entry_bid") or 0)<=(a or 0) and 0<(b or 0)<=(t.get("exit_ask") or 0)):
            return None,"missing or crossed quote"
        if any(v is None or not 0<=v<=5 for v in ((buy or {}).get("age",t.get("trade_age_in")),t.get("exit_quote_age"))):
            return None,"missing or stale quote age"
        if mode=="depth":
            bad=valid("buy",t,buy) or valid("sell",t,sell)
            if bad:
                return None,bad
            a,b=buy["levels"][0][0],sell["levels"][0][0]
        if mode=="stress":
            a,b=a*1.0025,b*.9975
    q=math.floor(capital/(a*LOT))*LOT
    # An all-in order is never reduced simply because levels are missing. A lower bound on
    # the cost beyond the last price can establish that a lot is unaffordable.
    while q>0:
        if mode=="depth":
            levels=buy["levels"]
            v=book_value(levels,q)
            if v is None:
                lower=book_value(levels+[[levels[-1][0],q]],q)
                if lower+fees(q,lower,True)<=capital:
                    return None,"insufficient buy levels"
                q-=LOT
                continue
        else:
            v=q*a
        f=fees(q,v,True)
        if v+f<=capital+1e-8:
            break
        q-=LOT
    if q<=0:
        return None,"one lot unaffordable"
    x=book_value(sell["levels"],q) if mode=="depth" else b*q
    if x is None:
        return None,"insufficient sell levels"
    tax=f+fees(q,x,False)
    return dict(qty=q,entry=v/q,exit=x/q,charges=tax,pnl=x-v-tax,capital=capital+(x-v)-tax),""


def run_paths():
    coverage=data(BASE/"coverage.json")
    done={}
    for d in coverage["days"]:
        for p in sorted(BASE.glob(d+"_*")):
            f=p/"run.json"
            if f.is_file() and data(f).get("status")=="complete":
                if d in done:
                    raise RuntimeError("duplicate complete runs "+d)
                done[d]=p
    return coverage,dict(sorted(done.items()))


def check_repeated_prefix(done):
    """Incomplete pre-restart runs never contribute to P&L. Compare their event prefix as an extra control."""
    results=[]
    for day,p in done.items():
        for prev in BASE.glob(day+"_*"):
            if prev==p or not all((prev/n).exists() for n in ("depth.jsonl","run.json","pulse.json")):
                continue
            a,b=data(prev/"run.json"),data(p/"run.json")
            old=(prev/"depth.jsonl").read_bytes().splitlines()
            latest=(p/"depth.jsonl").read_bytes().splitlines()
            first=next((i+1 for i,v in enumerate(old) if i>=len(latest) or v!=latest[i]),None)
            results.append(dict(day=day,through=data(prev/'pulse.json')['market'],previous=prev.name,
                  same_worker=a['runner']==b['runner'],same_inputs=a['parts']==b['parts'] and a['seed']==b['seed'],
                  captured=len(old),identical_prefix=first is None,first_difference=first))
    save("restart_check",results)
    return results


def indicator_log(p,day,book,records):
    log=p/"paper"/f"{book}_{day}.jsonl"
    if not log.exists():
        return []
    facts=[]
    for s in log.read_bytes().splitlines():
        e=json.loads(s)
        if e.get("event") not in ("rule_block","occupied","pending","lost_priority","release","integrity"):
            continue
        b=e.get("book")
        opts=[x for x in records.get(b,{}).get("trades",[]) if x.get("key")==e.get("key") and
              abs((x.get("trigger_t") or x["t_in"])-e["t"])<=1.5]
        z=opts[0] if len(opts)==1 else {}
        facts.append(dict(day=day,account=book,time=e.get("time"),event=e["event"],source=b,key=e.get("key"),
                          reason=e.get("why"),matches=len(opts),return_pct=z.get("ret_pct")))
    return facts


def score():
    coverage,done=run_paths()
    daily,ledger,runs,vetoes,depth_rows,missing,checks=[],[],[],[],[],[],[]
    for day,p in done.items():
        m=data(p/"run.json")
        independent=data(p/"bookcheck.json") if (p/"bookcheck.json").is_file() else {}
        if independent:
            assert independent['provenance']['engine']==sha(p/'depth.jsonl')
            assert independent['provenance']['tapes']==m['parts']
            assert independent['provenance']['script']==sha(HERE/'bookcheck.py')
        registry=data(p/"instruments.json")["items"]
        expiry=min((x["expiry"] for x in registry if x["key"].startswith("NIFTY|OPT|") and x.get("expiry") and x["expiry"]>=day),default=None)
        st=data(p/"started.json")
        j=data(p/"engine.json")
        paper=p/"paper"/(day+".json")
        raw=data(paper)
        log=(p/"worker.log").read_text("utf8",errors="replace")
        warnings=[s for s in log.splitlines() if re.search(r"Traceback|NOT RUNNING|FAULT |could not start|could not be run|TRUNCAT|CORRUPT|skipping part|ends early|day.*not closed",s,re.I)]
        counts=re.findall(r"fast replay: (\d+) engine steps in .*?\s\((?:.+?)ms per step, (\d+) packets\)",log)
        assert j["ran_with"]["champion"]=="conductor" and "rest_brk" in st["rules"] and "iv_line" not in st["rules"]
        assert [x["book"] for x in st["summit"]]==SOURCES[:5]
        assert not st["crowd_missing"]
        assert m["steps"]>0 and m["day"]==day
        assert not counts or int(counts[0][0])+1==m["steps"]
        dropped=sum(map(int,re.findall(r'"dropped":\s*(\d+)',log)))
        integrity=[]
        for b in MAIN:
            if raw[b].get("pos") or any(t.get("adjustment") for t in raw[b]["trades"]):
                integrity.append(b)
        status="defective" if day in coverage["quarantine"] else "unresolved" if integrity else "scored"
        by={}
        for pos,line in enumerate((p/"depth.jsonl").read_bytes().splitlines()):
            row=json.loads(line)
            if independent:
                row.update(independent["checks"][pos])
            key=(row["book"],row["tin"],row["kind"])
            assert key not in by
            by[key]=row
            depth_rows.append(dict(day=day,**row))
        summ=[json.loads(s) for s in (p/"paper"/("conductor_"+day+".jsonl")).read_bytes().splitlines()]
        misses=Counter(k for s in summ if s["event"]=="summit" for k in (s.get("missing") or []))
        bad=sum("could not be run" in str(s.get("why")) for s in summ)
        runs.append(dict(day=day,status=status,steps=m["steps"],packets=int(counts[0][1]) if counts else None,
                         near_expiry=expiry,independent_packets=independent.get('packets'),packet_errors=independent.get('errors'),
                         missing_depth_matches=sum(t.get('aligned') is False for t in independent.get('checks',[])),
                         elapsed=round(m["ended"]-m["started"]),engine_books=len(j["books"]),parts=len(m["parts"]),
                         dropped=dropped,unresolved=integrity,log_warnings=len(warnings),first_warning=warnings[:1],
                         skipped_checks=dict(misses),failed_checks=bad,prior_ranges=len(st["previous_ranges"]),
                         run_dir=p.name,engine_hash=sha(paper),depth_hash=sha(p/"depth.jsonl"),worker_hash=m["runner"]))
        for book in NAMES:
            a=raw[book]
            ts=a["trades"]
            assert len(ts)==j["trades"][book]
            if book in MAIN:
                vetoes.extend(indicator_log(p,day,book,raw))
            cap={k:CASH for k in MODES}
            gross=CASH
            prev=0
            recent=[]
            hi=0
            grosswin=grossloss=0.
            for i,t in enumerate(ts):
                assert t["t_in"]>=prev and t["t_out"]>=t["t_in"]
                if book in POOLS:
                    assert t["src"] in POOLS[book]
                prev=t["t_out"]
                qty=t["qty"]
                assert abs(qty*(t["exit"]-t["entry"])-t["pnl_rs"])<.011
                assert qty%LOT==0
                if not (abs(qty-int(gross//(t["entry"]*LOT))*LOT)<.1):
                    checks.append(dict(day=day,account=book,n=i+1,issue="quantity",actual=qty,initial=gross,price=t["entry"]))
                gross+=t["pnl_rs"]
                hi=max(hi,gross-CASH)
                assert abs(t["capital_after"]-gross)<.02
                grosswin+=max(0,t["pnl_rs"])
                grossloss+=min(0,t["pnl_rs"])
                evt=[by.get((book,t["t_in"],side)) for side in ("buy","sell")]
                for session,ob in zip(("buy","sell"),evt):
                    if ob is None or ob.get("error"):
                        checks.append(dict(day=day,account=book,n=i+1,issue=session+" capture",actual=(ob or {}).get("error")))
                src=t.get("src") or book
                w=t.get("weather_trig") or {}
                trade=dict(day=day,status=status,account=book,n=i+1,source=src,contract=t["key"],trigger=t.get("trigger_time"),
                           tin=t["t_in"],tout=t["t_out"],entry_time=t["time_in"],exit_time=t["time_out"],
                           hold_s=round(t["t_out"]-t["t_in"],2),entry=t["entry"],exit=t["exit"],qty=qty,gross=t["pnl_rs"],
                           capital=t["capital_after"],ret_pct=t["ret_pct"],peak_pct=100*t.get("peak_pts",0)/t["entry"],
                           reason=t["reason"],signal=t.get("why"),expiry=t["expiry"],side=t["rr"],ask=t.get("entry_ask"),bid=t.get("exit_bid"),
                           fill_delay=t.get("fill_delay_s"),exit_delay=t.get("exit_fill_delay_s"),
                           delta=t.get("delta_in"),iv_in=t.get("iv_in"),iv_out=t.get("iv_out"),
                           peak_bid=t.get("peak_bid"),low_pts=t.get("worst_pts"),dte=t.get("dte_in"),trigger_t=t.get("trigger_t"),
                           buy_age=(evt[0] or {}).get("age"),sell_age=(evt[1] or {}).get("age"),
                           buy_size=sum(q for _,q in (evt[0] or {}).get("levels",[])),
                           sell_size=sum(q for _,q in (evt[1] or {}).get("levels",[])),
                           buy_top=(((evt[0] or {}).get("levels") or [[0,0]])[0][1]),
                           sell_top=(((evt[1] or {}).get("levels") or [[0,0]])[0][1]),
                           fut_in=t.get("fut_in"),fut_out=t.get("fut_out"),hw=w.get("wmove60"),bank=w.get("bn60"),fin=w.get("fn60"))
                for mode in MODES:
                    if cap[mode] is None:
                        continue
                    z,why=simulate(t,cap[mode],mode,evt)
                    if z is None:
                        missing.append(dict(day=day,account=book,n=i+1,mode=mode,issue=why))
                        cap[mode]=None
                        trade[mode+"_issue"]=why
                        continue
                    cap[mode]=z["capital"]
                    trade.update({mode+"_"+k:round(v,6) for k,v in z.items()})
                ledger.append(trade)
                recent.append(trade)
            assert abs(gross-a["capital"])<.02
            r=dict(day=day,status=status,account=book,closed=not a.get("pos"),trades=len(ts),near_expiry=expiry,
                   wins=sum(t["pnl_rs"]>0 for t in ts),losses=sum(t["pnl_rs"]<0 for t in ts),
                   gross_won=round(grosswin,2),gross_lost=round(grossloss,2),gross=round(gross-CASH,2),
                   booked_peak=round(hi,2),from_peak=round(hi+CASH-gross,2),
                   big_winners=sum(t["exit"]>=1.2*t["entry"]-1e-8 for t in ts))
            for mode in MODES:
                r[mode]=None if cap[mode] is None else round(cap[mode]-CASH,4)
                if cap[mode] is not None:
                    v=[x[mode+"_pnl"] for x in recent]
                    peak=max([0]+[x[mode+"_capital"]-CASH for x in recent])
                    r[mode+"_booked_peak"]=round(peak,2)
                    r[mode+"_from_peak"]=round(peak-r[mode],2)
                    r.update({mode+"_wins":sum(a>0 for a in v),mode+"_losses":sum(a<0 for a in v),
                              mode+"_won":round(sum(a for a in v if a>0),2),mode+"_lost":round(sum(a for a in v if a<0),2),
                              mode+"_charges":round(sum(x[mode+"_charges"] for x in recent),2)})
                    assert abs(sum(v)-r[mode])<.02
            daily.append(r)
    for k,v in [("daily",daily),("trades",ledger),("runs",runs),("decisions",vetoes),("depth",depth_rows),
                ("unpriced",missing),("checks",checks)]:
        save(k,v)
    return coverage,done,daily,ledger,runs,vetoes,missing,checks


if __name__=="__main__":
    print(len(score()[1]),"finished")
