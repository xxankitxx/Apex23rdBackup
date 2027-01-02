"""Offline aggregate ledger, counter and sampling availability check. No strategy imports or simulated orders."""
from collections import Counter
from pathlib import Path
import json
from math import floor

ROOT = Path(__file__).resolve().parents[2]
DATA = ROOT / "data"
DAYS = ("2026-12-24","2026-12-28","2026-12-29","2026-12-30","2026-12-31","2027-01-01")


def inspect(day):
    ledger = {}
    for line in (DATA/"paper"/f"conductor_{day}.jsonl").open("rb"):
        r = json.loads(line)
        if r["event"] == "entry":
            start = r["t"]
            ledger[start] = dict(key=r["key"], qty=r["lots"]*65, marks=set(), strict=set(), checked=set(), impacted=False)
        if r["event"] == "exit":
            a = ledger[start]
            assert a["key"] == r["key"]
            a.update(end=r["t"], duration=r["t"]-start, net=r["net_rs"],
                     depth=r["fill_in"]==r["fill_out"]=="sweep")
    counter, stamps, seen, valid = 0, [], set(), []
    clocks = Counter()
    # Saved per-second clocks are sparse. This is an upper-bound calculation
    # of old baseline availability, never an estimate of a strategy return.
    for line in (DATA/"evidence"/(day+".jsonl")).open("rb"):
        r = json.loads(line)
        t = r["at"]
        total = sum(r.get(k,0) for k in ("gaps","ageRejected","inputRejected","seqResets","reordered"))
        if total != counter:
            for start,a in ledger.items():
                if start<=t<=a["end"]:
                    a["impacted"]=True
        counter = total
        if r.get("trade") and (a:=ledger.get(r["trade"][1])):
            start=r["trade"][1]
            idx=floor((t-start)/5)
            due=start+5*idx
            bid=r.get("heldExit") or {}
            if (1<=idx<=36 and due < t <= min(a["end"],due+3) and bid.get("bidSweep") and
                bid.get("units")==a["qty"] and r["trade"][0]==a["key"]):
                a["marks"].add(idx)
                if all(due+.00005<bid[k]<=t for k in ("quoteAt","depthAt")):
                    a["strict"].add(idx)
                    if (due+3<=a["end"] and t<a["end"] and bid["bidSweep"]>0 and
                        bid.get("contract")=="|".join(a["key"].split("|")[-2:]) and
                        (r.get("contract") or [None])[-1]==a["qty"] and
                        (bid.get("validUntil") or 0)>=t and type(bid.get("netRs")) in (float,int)
                        and not (r.get("halted") or r.get("pause") or (r.get("quoteClock") or {}).get("guard"))):
                        a["checked"].add(idx)
        c=r.get("quoteClock")
        if not c or int(t) in seen:
            continue
        seen.add(int(t))
        f=(r.get("srMarket") or [None,None])[1]
        good=(f and c.get("print") and 0<=t-c["print"]<=3 and
              0<=(c.get("receivedAge") if c.get("receivedAge") is not None else 99)<=3 and
              0<=(c.get("printAge") if c.get("printAge") is not None else 99)<=3 and
              abs(t-c["print"]-c["printAge"])<=.00051)
        if not good:
            stamps=[]
            clocks["unknown"]+=1
            continue
        clocks["freshWithPrice"]+=1
        valid=[s for s in valid if t-s<=64.5]+[t]
        if any(10<=t-s<=25 for s in valid): clocks["referenceClockOnly"]+=1
        if len(valid)>=8 and t-valid[0]>=45 and all(y-x<=15 for x,y in zip(valid,valid[1:])):
            clocks["minuteClockOnly"]+=1
        stamps=[p for p in stamps if t-p[0]<=64.5]+[(t,f)]
        if any(10<=t-p[0]<=14.5 for p in stamps):clocks["baseline"]+=1
        if t-stamps[0][0]<60:
            clocks["unknown"]+=1
        else:
            # Descriptive one-second path statistics in the published audit.
            travel=sum(abs(x[1]-y[1]) for x,y in zip(stamps,stamps[1:]))
            change=f-stamps[0][1]
            clocks["quiet" if travel<5 else "range" if abs(change)<travel/2 else "up" if change>0 else "down"]+=1
    daily=json.loads((DATA/"conductor"/"evolution"/"days"/(day+".json")).read_bytes())
    assert round(sum(a["net"] for a in ledger.values()),2)==daily["live"]["net_rs"]
    days=[]
    for start,a in ledger.items():
        days.append(dict(duration=round(a["duration"],2), scheduled=min(36,floor(a["duration"]/5)),
                         fullWindows=min(36,floor((a["duration"]-3)/5)),marked=len(a["marks"]),strict=len(a["strict"]),
                         fullStrict=sum(start+idx*5+3<=a["end"] for idx in a["strict"]),matched=len(a["checked"]),
                         impacted=a["impacted"],depth=a["depth"],net=a["net"]))
    shadow={s["name"]:s["delta_rs"] for s in daily.get("shadow",[])}
    return dict(day=day,counters={k:r.get(k) for k in ("gaps","skipped","ageRejected","inputRejected","seqResets","reordered")},
                distinctShadow=sum(s["status"]!="Excluded" and not s.get("same_as") for s in daily.get("shadow",[])),
                trades=days,seconds=len(seen),clock=clocks,shadow=shadow)


def main():
    records=[inspect(d) for d in DAYS]
    trades=[x for d in records for x in d["trades"]]
    pnl=sorted(t["net"] for t in trades)
    total=dict(net=round(sum(pnl),2), netExceptThree=round(sum(pnl[:-3]),2), losses=sum(n<0 for n in pnl),
               count=len(pnl),long=sum(t["duration"]>=183 for t in trades),depth=sum(t["depth"] for t in trades),
               complete=sum(t["strict"]==36 for t in trades),best=max(t["strict"] for t in trades),
               **{k:sum(t[k] for t in trades) for k in ("scheduled","fullWindows","marked","strict","fullStrict","matched","impacted")})
    for d in records:
        print(d["day"],d["counters"],d["seconds"],dict(d["clock"]))
    print(total)
    out=ROOT/"docs"/"evidence257"/"clock-audit.json"
    out.parent.mkdir(exist_ok=True)
    out.write_text(json.dumps(dict(records=records,total=total,
        scope="Counts of saved publication clocks, actual receipts and historical availability only. No new orders or simulated outcomes."),
        indent=2)+"\n",encoding="utf8")


if __name__=="__main__":
    main()
