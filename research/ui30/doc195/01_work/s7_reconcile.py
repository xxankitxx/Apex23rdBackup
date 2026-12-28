"""46 days, four independent records of the account: event log (names it), daily export, commentary cards, the account's own journal. One line a day."""
import os; os.environ.update(OMP_NUM_THREADS="1",OPENBLAS_NUM_THREADS="1",MKL_NUM_THREADS="1")
import ctypes; ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(),0x4000)
import json,csv,re,collections
ev=json.load(open("events_account.json",encoding="utf-8")); m={x["day"]:x for x in json.load(open("match.json"))}; acc=json.load(open("account.json")); tr=json.load(open("true.json"))
by=collections.OrderedDict()
for x,t in zip(acc,tr): x["tf"]=t["tf"]; by.setdefault(x["day"],[]).append(x)
out=[]
for d,g in by.items():
    names=[]
    for t,k,x in ev[d]["champ"]:
        q=re.search(r"champion (\S+)",x)
        if k=="SYSTEM" and q and q.group(1) not in names: names.append(q.group(1))
    ex=ev[d]["exits"]; caps=[int(re.search(r"capital \D*([\d,]+)",x).group(1).replace(",","")) for _,x in ex]
    pn=[int(re.search(r"\u20b9([+\-][\d,]+)",x).group(1).replace(",","")) for _,x in ex]
    gross=sum(x["pnl"] for x in g); ledcap=100000+gross
    caplast=g[-1]["cap"]
    ok_time=[t for t,_ in ex]==[x["time_out"] for x in g]
    out.append(dict(day=d,account_named_in_event_log="+".join(names),trades=len(g),event_entries=len(ev[d]["entries"]),event_exits=len(ex),exit_times_equal=ok_time,
        event_capital_close=caps[-1],ledger_capital_close=round(caplast,2),capital_equal=abs(caps[-1]-caplast)<1.01,
        export=("equal" if m[d]["export_match"] else "missing"),cards=("none kept" if m[d]["cards"] is None else ("equal" if (m[d]["cards_match"] and m[d]["cards"]==len(g)) else "differ")),
        journal=("none yet" if m[d]["journal_exits"] is None or d=="2026-11-06" else ("equal" if "conductor" in (m[d]["journal_match"] or []) else "differ")),
        result_last_print_no_charges=round(gross,2),result_document=round(sum(x["net"] for x in g),2),result_ask_bid_charges=round(sum(x["tf"] for x in g),2)))
with open("account_by_day.csv","w",newline="",encoding="utf-8") as f:
    w=csv.DictWriter(f,fieldnames=list(out[0])); w.writeheader(); w.writerows(out)
print("days",len(out),"event names found",sum(bool(o["account_named_in_event_log"]) for o in out))
for k in("exit_times_equal","capital_equal","export","cards","journal"): print(k,collections.Counter(o[k] for o in out))
print("not equal:",[(o["day"],o["event_entries"],o["event_exits"],o["trades"],o["event_capital_close"],o["ledger_capital_close"]) for o in out if not(o["capital_equal"] and o["exit_times_equal"]) or o["event_entries"]!=o["trades"]])
c=collections.OrderedDict()
for o in out: c.setdefault(o["account_named_in_event_log"],[]).append(o)
for k,v in c.items(): print(f"{k:22s} days {len(v)} up {sum(o['result_document']>0 for o in v)} trades {sum(o['trades'] for o in v)} sum doc {sum(o['result_document'] for o in v):.2f} at quotes {sum(o['result_ask_bid_charges'] for o in v):.2f}")
# sensitivity of the sum
import random
for nm,k in(("document","result_document"),("ask/bid","result_ask_bid_charges"),("no charges","result_last_print_no_charges")):
    v=[(o[k],o["day"]) for o in out]; s=sum(a for a,_ in v); srt=sorted(v,reverse=True)
    print(nm,"sum",round(s,2),"best days",[(d,round(a)) for a,d in srt[:5]],"worst",[(d,round(a)) for a,d in srt[-4:]])
    print("   without best 1,2,3 days:",[round(s-sum(a for a,_ in srt[:i]),2) for i in(1,2,3)],"median day",sorted(a for a,_ in v)[22:24],"share of 17 Nov %",round(100*dict((d,a) for a,d in v)["2026-11-17"]/s,1),"share of 2+9 Nov %",round(100*sum(a for a,d in v if d in("2026-11-02","2026-11-09"))/s,1))
    R=random.Random(195); n=len(v); xs=[a for a,_ in v]; bs=sorted(sum(R.choice(xs) for _ in range(n)) for _ in range(10000))
    print("   46 days drawn again 10,000 times: middle 95 % of the sum",round(bs[250]),"to",round(bs[9749]),"share above zero",sum(b>0 for b in bs)/1e4)
    run=0;lo=0;top=0
    for a,_ in v:
        run+=a; lo=min(lo,run)
    print("   lowest running total",round(lo),"sum of losing days",round(sum(a for a in xs if a<0)),"sum of winning days",round(sum(a for a in xs if a>0)))
