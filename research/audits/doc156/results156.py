"""Paired account paths with the same fee, book depth and stress scenarios as Summit."""
import csv
import json
import os
from pathlib import Path
import re
from collections import Counter, defaultdict
from decimal import Decimal as D

import bridge156 as bridge
import dated_costs
from bridge156 import run
import report151 as prior
import verify
from run import score, sha

HERE=Path(__file__).resolve().parent
OUT=HERE/"results"
LABELS=("reference","lock","reentry","bounce","lock_reentry","lock_bounce",
        "reentry_bounce","combined","pressure","pressure_bounce")
CASH=score.CASH
MODES=score.MODES


def save(name, rows):
    path=OUT/(name+".csv")
    tmp=path.with_suffix(".writing")
    with tmp.open("w",encoding="utf-8-sig",newline="") as f:
        writer=csv.DictWriter(f,fieldnames=list(dict.fromkeys(k for r in rows for k in r)))
        writer.writeheader()
        writer.writerows(rows)
    os.replace(tmp,path)


def evidence(folder, meta):
    audit=score.data(folder/"bookcheck.json")
    assert audit["provenance"]==dict(script=sha(Path(run.bookcheck.__file__)),
        engine=sha(folder/"depth.jsonl"),tapes=meta["parts"])
    by={}
    for event,check in zip(run.bookcheck.events(folder),audit["checks"],strict=True):
        event.update(check)
        idx=event["book"],event["tin"],event["kind"]
        assert idx not in by
        by[idx]=event
    return audit,by


def verify_price(t,mode,pair,balance,v):
    """Independent cash and maximum-lot check using exact decimal costs."""
    q=v["qty"]
    if mode=="depth":
        buys,sells=[e["levels"] for e in pair]
    else:
        if mode=="fees":
            a,b=D(str(t["entry"])),D(str(t["exit"]))
        else:
            a,b=D(str(t["entry_ask"])),D(str(t["exit_bid"]))
            if mode=="stress":
                a,b=a*D("1.0025"),b*D(".9975")
        buys,sells=[(a,q+65)],[(b,q)]
    x,y=verify.available(q,buys),verify.available(q,sells)
    larger=verify.available(q+65,buys+[(buys[-1][0],65)])
    paid=x*D("1.00003")+verify.service(q,x)
    assert paid<=balance+D(".0000001")
    assert larger*D("1.00003")+verify.service(q+65,larger)>balance-D(".0000001")
    change=y*D(".9985")-verify.service(q,y)-paid
    verify.match(change,v["pnl"])
    verify.match(y-x-change,v["charges"])
    verify.match(balance+change,v["capital"])
    return balance+change


def account(day, label, book, quotes, status):
    """Verify the paper path. Reprice its ordered trades with four independent balances."""
    rows=[]
    cash={m:CASH for m in MODES}
    audited={m:D(CASH) for m in MODES}
    issues={}
    gross=CASH
    last=None
    for i,t in enumerate(book["trades"],1):
        start=t["t_in"]
        assert last is None or last<=start
        assert start<=t["t_out"]
        last=t["t_out"]
        assert t["qty"]==int(gross//(score.LOT*t["entry"]))*score.LOT>0
        gross=round(gross+round(round(t["exit"]-t["entry"],2)*t["qty"],2),2)
        assert abs(gross-t["capital_after"])<.001
        pair=[quotes.get((label,start,k)) for k in ("buy","sell")]
        row=dict(day=day,status=status,account=label,n=i,source=t["src"],contract=t["key"],
                 tin=start,tout=last,entry_time=t["time_in"],exit_time=t["time_out"],
                 entry=t["entry"],exit=t["exit"],qty=t["qty"],gross=t["pnl_rs"],balance=gross,
                 peak_pct=100*(t.get("peak_pts") or 0)/t["entry"],reason=t["reason"],
                 exception=bool(t.get("exception156")),details=json.dumps(t.get("study156")))
        for mode in MODES:
            if mode not in issues:
                v,why=score.simulate(t,cash[mode],mode,pair)
                if v is None:
                    issues[mode]=f"trade {i} {why}"
                else:
                    assert v["qty"]%score.LOT==0 and v["qty"]>0
                    assert abs(v["capital"]-cash[mode]-v["pnl"])<.0001
                    audited[mode]=verify_price(t,mode,pair,audited[mode],v)
                    cash[mode]=v["capital"]
                    row.update({mode+"_"+k:x for k,x in v.items()})
            if mode in issues:
                row[mode+"_issue"]=issues[mode]
        rows.append(row)
    assert abs(gross-book["balance"])<.001
    counted=Counter(e["event"] for e in book["events"])
    filled=Counter(e.get("kind") for e in book["events"] if e["event"]=="filled")
    dayrow=dict(day=day,status=status,account=label,trades=len(rows),gross=gross-CASH,
                runners=sum(map(prior.runner,rows)),
                stalls=None if "touch" in issues else sum(map(prior.stalled,rows)),
                wins=None if "touch" in issues else sum(t["touch_pnl"]>0 for t in rows),
                win_net=None if "touch" in issues else sum(max(0,t["touch_pnl"]) for t in rows),
                loss_net=None if "touch" in issues else sum(min(0,t["touch_pnl"]) for t in rows),
                losses=None if "touch" in issues else sum(t["touch_pnl"]<0 for t in rows),
                lock_fills=filled["lock"],bounce_fills=filled["bounce"],
                exceptions=sum(t["exception"] for t in rows),cheaper_checks=counted["cheaper"],
                permitted=sum(bool(e.get("allowed")) for e in book["events"]),
                missing_basis=sum(e["event"]=="basis" and "issue" in e["buy"] for e in book["events"]),
                missing_bids=sum((t.get("study156") or {}).get("misses",0) for t in book["trades"]),
                expired=counted["expired"],missed_checks=counted["missed_checkpoint"],
                **{m:cash[m]-CASH if m not in issues else None for m in MODES},
                issues=json.dumps(issues))
    return dayrow,rows


def check_day(folder,day,original,quarantine):
    info=score.data(folder/"d156.json")
    meta=score.data(folder/"run.json")
    ctrl=score.data(original/"run.json")
    books=info["accounts"]
    assert day==info["day"]==meta["day"] and meta["status"]==ctrl["status"]=="complete"
    assert info["source"]==sha(folder/"run.json") and info["steps"]>0
    assert meta["runner"]==sha(run.batch.CODE/"worker.py")
    assert info["files"]==bridge.signatures() and tuple(books)==LABELS
    assert info["depth"]==sha(folder/"checks156/depth.jsonl")
    assert meta["parts"]==ctrl["parts"] and meta["seed"]==ctrl["seed"]
    assert meta["results"]==ctrl["results"]
    a=ctrl["results"]["conductor"]
    ref=books["reference"]
    assert (a["orders"],a["balance"],a["open"])==(len(ref["trades"]),ref["balance"],ref["open"])
    audit,quotes=evidence(folder/"checks156",meta)
    log=(folder/"worker.log").read_text("utf8",errors="replace")
    if any(term in log for term in ("Traceback", "FAULT ", "ENGINE NOT RUNNING")):
        raise RuntimeError(f"Engine failure in {folder}")
    counts=re.findall(r"fast replay: (\d+) engine steps in .*?\s\((?:.+?)ms per step, (\d+) packets\)",log)
    assert counts and int(counts[-1][0])+1==meta["steps"] and int(counts[-1][1])==audit["packets"]
    assert audit["packets"]>0
    dropped=sum(map(int,re.findall(r'"dropped":\s*(\d+)',log)))
    unresolved=any(b["open"] or any(t.get("adjustment") for t in b["trades"]) for b in books.values())
    status=("quarantine" if day in quarantine else "unresolved" if unresolved else
            "damaged" if audit["errors"] or dropped else "intact")
    summary=dict(day=day,status=status,steps=meta["steps"],packets=audit["packets"],dropped=dropped,
                 errors=audit["errors"],directory=str(folder),ledger=sha(folder/"d156.json"),
                 depth_unaligned=sum(e.get("aligned") is False for e in quotes.values()))
    return summary,books,quotes


def compare(day,paths,archived):
    result=[]
    def index(rows):
        by={(t["contract"],float(t["tin"])):t for t in rows}
        assert len(by)==len(rows)
        return by
    base=index(paths["reference"])
    old=index([t for k,t in archived.items() if k[0]==day])
    for label,rows in paths.items():
        current=index(rows)
        for k in sorted(base.keys()|current.keys()|old.keys(),key=lambda k:k[1]):
            a,b,h=base.get(k),current.get(k),old.get(k)
            archive_match=None
            if day<run.ASOF:
                archive_match=bool(h and a and h["source"]==a["source"] and h["reason"]==a["reason"]
                    and all(a.get(f) is not None and h.get(f) is not None and abs(float(h[f])-a[f])<.0001
                            for f in ("entry","exit","qty","gross","tout","touch_pnl"))) if h or a else None
            result.append(dict(day=day,account=label,contract=k[0],tin=k[1],
                control_matches_archive=archive_match,
                change=("matched" if a and b else "displaced" if a else "added" if b else "archive_only"),
                reference_src=a and a["source"],new_src=b and b["source"],
                reference_net=a and a.get("touch_pnl"),new_net=b and b.get("touch_pnl"),
                reference_runner=bool(a and prior.runner(a)),new_runner=bool(b and prior.runner(b)),
                archive_runner=bool(h and prior.runner(h)),archive_stall=bool(h and prior.stalled(h)),
                archive_orb=bool(h and h["source"]=="spot_orb45"),archive_net=h and h["touch_pnl"],
                reference_exit=a and a["exit_time"],new_exit=b and b["exit_time"],
                reference_reason=a and a["reason"],new_reason=b and b["reason"]))
    return result


def summarize(daily,paired):
    table=[]
    for day in daily:
        for name,r in daily[day].items():
            ref=daily[day]["reference"]
            r["delta"]=None if None in (r["touch"],ref["touch"]) else r["touch"]-ref["touch"]
    for m in MODES:
        for sample in ("all comparable","intact"):
            days=[d for d,x in sorted(daily.items()) if x["reference"]["status"] in
                  (("intact","damaged") if sample=="all comparable" else ("intact",))
                  and all(r[m] is not None and r["touch"] is not None for r in x.values())]
            if not days:
                continue
            for label in LABELS:
                series=[daily[d][label] for d in days]
                differences=[daily[d][label][m]-daily[d]["reference"][m] for d in days]
                outcomes=[r[m] for r in series]
                p=[r for r in paired if r["account"]==label and r["day"] in days]
                table.append(dict(sample=sample,mode=m,account=label,days=len(days),
                    net=sum(outcomes),delta=sum(differences),green=sum(x>0 for x in outcomes),
                    red=sum(x<0 for x in outcomes),worst=min(outcomes),
                    improved=sum(x>.005 for x in differences),worse=sum(x<-.005 for x in differences),
                    delta_without_best=sum(differences)-max(differences),
                    trades=sum(r["trades"] for r in series),touch_losses=sum(r["losses"] for r in series),
                    touch_win_net=sum(r["win_net"] for r in series),touch_loss_net=sum(r["loss_net"] for r in series),
                    touch_stalls=sum(r["stalls"] for r in series),runners=sum(r["runners"] for r in series),
                    displaced=sum(x["change"]=="displaced" for x in p),
                    displaced_wins=sum(x["change"]=="displaced" and x["reference_net"]>0 for x in p),
                    added=sum(x["change"]=="added" for x in p),
                    archived_runners=sum(x["archive_runner"] for x in p),
                    retained=sum(x["archive_runner"] and x["new_runner"] for x in p),
                    archive_stalls=sum(x["archive_stall"] for x in p),
                    stalls_absent=sum(x["archive_stall"] and x["new_src"] is None for x in p),
                    archive_orbs=sum(x["archive_orb"] for x in p),
                    archived_orb_runners=sum(x["archive_orb"] and x["archive_runner"] for x in p),
                    retained_orb_runners=sum(x["archive_orb"] and x["archive_runner"] and x["new_runner"] for x in p)))
    return table


def render(coverage,daily,summary,final,archive_differences):
    def rs(x):
        return "—" if x is None else f"{x:+,.2f}"
    count=len(daily)
    needed=len(coverage["days"])
    state="Complete engine coverage" if final else "In progress"
    lines=["# Doc 156 · Summit and the three Doc 155 changes","",
           f"**{state}** · {count} of {needed} inventoried recordings have completed both the replay and packet checks.",
           "The table retains the original frozen fee scenario of 3,510 units per order on every date.",
           "See the [dated fee comparison](dated_daily.csv) and [individual trades](dated_trades.csv) for a separate calculation using 1,755 units from 2 November.",
           "Both models apply to fixed paper decisions and start each day at ₹100,000. Neither establishes actual broker fills.",
           (f"**Control discrepancy.** {archive_differences} unmatched archive rows require reconciliation before a claim of improvement."
            if archive_differences else "Control archive checks cover only matched historical dates."),
           "","Only comparable, priced days count below. The intact sample also excludes damaged recordings. No results means no verdict yet.",
           "","| Sample | Account | Days | Net ₹ | vs Summit ₹ | Green/red | Trades | Losing trades | Worst day ₹ | Old runners retained |",
           "|---|---|---:|---:|---:|---:|---:|---:|---:|---:|"]
    for r in summary:
        if r["mode"]=="touch":
            lines.append(f'| {r["sample"]} | {r["account"]} | {r["days"]} | {rs(r["net"])} | {rs(r["delta"])} | {r["green"]}/{r["red"]} | {r["trades"]} | {r["touch_losses"]} | {rs(r["worst"])} | {r["retained"]}/{r["archived_runners"]} |')
    lines+=["","## Daily net rupees and win/loss counts","",
            "| Day | Recording | Summit | Lock | Re-entry | Bounce | Combined | Combined minus Summit |",
            "|---|---|---:|---:|---:|---:|---:|---:|"]
    for day,group in sorted(daily.items()):
        cells=[day,group["reference"]["status"]]
        for k in ("reference","lock","reentry","bounce","combined"):
            t=group[k]
            cells.append(f'{rs(t["touch"])} ({t["wins"]}/{t["losses"]})' if t["touch"] is not None else "unpriced")
        lines.append("| "+" | ".join(cells+[rs(group["combined"]["delta"])])+" |")
    lines+=["","[All scenarios](summary.csv) · [All accounts by date](daily.csv) · [Trades](trades.csv) · [Displaced trades and runners](pairs.csv) · [Rule decisions](events.csv) · [Recording checks](runs.csv)",
            "","Pending dates are listed in [coverage](coverage.csv). Blank values mean unavailable. See [the protocol](../../../../docs/156_SUMMIT_EXECUTION_REPLAY_21DEC.md) for assumptions."]
    temp=OUT/"progress.writing"
    temp.write_text("\n".join(lines)+"\n",encoding="utf8")
    os.replace(temp,OUT/"PROGRESS.md")


def publish(final=False):
    bridge.prepare()
    coverage,originals=score.run_paths()
    _,archived=prior.benchmark()
    daily={}
    runs,paired,trades,events=[],[],[],[]
    dated_days, dated_rows = [], []
    for d,orig in originals.items():
        folder=bridge.completed(d)
        if not folder or not (folder/"checks156/bookcheck.json").exists():
            continue
        audit,books,quotes=check_day(folder,d,orig,coverage["quarantine"])
        runs.append(audit)
        daily[d]={}
        paths={}
        for label,b in books.items():
            dayrow,rows=account(d,label,b,quotes,audit["status"])
            dated_day, dated_trades = dated_costs.ledger(d, label, b["trades"], quotes, CASH)
            dated_day["status"] = audit["status"]
            for m in MODES:
                dated_day["frozen_" + m] = dayrow[m]
            dated_days.append(dated_day)
            dated_rows.extend(dict(row, status=audit["status"]) for row in dated_trades)
            daily[d][label]=dayrow
            paths[label]=rows
            trades.extend(rows)
            events.extend(dict(day=d,account=label,time=e["t"],event=e["event"],detail=json.dumps(e)) for e in b["events"])
        paired.extend(compare(d,paths,archived))
    if final:
        assert set(daily)==set(coverage["days"]) and run.ASOF in daily
    summary=summarize(daily,paired)
    OUT.mkdir(parents=True,exist_ok=True)
    index=[dict(day=d,status=daily[d]["reference"]["status"] if d in daily else "pending") for d in coverage["days"]]
    index.extend(dict(day=d,status=v) for d,v in coverage["empty"].items())
    for name,rows in (("coverage",index),("runs",runs),("summary",summary),("pairs",paired),
                      ("daily",[r for by in daily.values() for r in by.values()]),("trades",trades),("events",events)):
        save(name,rows)
    save("dated_daily", dated_days)
    save("dated_trades", dated_rows)
    differences = sum(r["control_matches_archive"] is False for r in paired if r["account"]=="reference")
    render(coverage,daily,summary,final,differences)
    run.write(OUT/"verification.json",dict(complete=final,finished=len(daily),expected=len(coverage["days"]),
        decimal_checks=sum(m+"_pnl" in r for r in trades for m in MODES),
        archive_differences=differences, archive_review_required=bool(differences),
        dated_costs_sha=sha(Path(dated_costs.__file__)),
        source=sha(Path(__file__)),study=score.data(bridge.BASE/"study.json"),
        files={p.name:sha(p) for p in OUT.glob("*.csv")}))
    print("Doc 156 verified comparisons",len(daily),"of",len(coverage["days"]),flush=True)


if __name__=="__main__":
    import psutil
    import sys
    psutil.Process().nice(psutil.IDLE_PRIORITY_CLASS)
    publish(final="--final" in sys.argv)
