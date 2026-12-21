"""Cross-check the two main candidate ledgers directly from JSON with decimal money arithmetic."""
from collections import Counter
from decimal import Decimal as D
import hashlib
import json
from pathlib import Path
import pandas as pd
import pymupdf
from doc148_extract import ROOT, OUT, save, LAST

P,O,F = "apex_edge","spot_orb45","rev_fbreak"


def verify():
    ledger = []
    days = pd.read_csv(OUT/"routes.csv")
    for day in sorted(days.day.unique()):
        raw = json.loads((ROOT/f"data/paper/{day}.json").read_bytes(),parse_float=D)
        def key(t):
            return (t["key"],round(t["t_in"],3))
        live = {key(t):t for t in raw["conductor"]["trades"]}
        winners = {k for k,t in live.items() if t["exit"]>=D("1.2")*t["entry"]}
        for route,order in [("PB_OR",[P,O]),("PB_OR_failed",[P,O,F])]:
            if route.endswith("failed") and day<"2026-11-17":
                continue
            available = [(t["trigger_t"],order.index(book),book,t) for book in order for t in raw[book]["trades"]]
            prev = 0
            cash = D(100000)
            n = 0
            for trigger,_,book,t in sorted(available,key=lambda z:z[:2]):
                if trigger<=prev:
                    continue
                assert trigger<t["t_in"]<t["t_out"]
                prev = t["t_out"]
                e,x = t["entry_ask"],t["exit_bid"]
                q = int(cash/e/65)*65
                while q:
                    fixed = D((q+3509)//3510*20)*D("1.18")
                    buy = fixed+q*e*D("1.000450434")
                    if buy<=cash:
                        break
                    q -= 65
                assert q>0
                sell = q*x*D("0.998079566")-fixed
                change = sell-buy
                cash += change
                n += 1
                ledger.append(dict(day=day,route=route,book=book,contract=t["key"],trigger=trigger,
                                   entry_time=t["time_in"],exit_time=t["time_out"],ask=e,bid=x,qty=q,
                                   pnl=round(change,4),cash=round(cash,4),same_as_account=key(t) in live,
                                   account_big=key(t) in winners,source_big=t["exit"]>=D("1.2")*t["entry"],
                                   touch_depth_short=(t.get("weather_trig") or {}).get("opt_ask_rs",D("Infinity"))<q*e))
            r = days[(days.day==day)&(days.route==route)].iloc[0]
            assert r.orders==n and abs(float(cash)-100000-r.fees)<.01,(day,route,cash,r.fees)
    save("checked_routes.csv",ledger)
    for k in ("PB_OR","PB_OR_failed"):
        seq = [r for r in ledger if r["day"]>="2026-12-01" and r["route"]==k]
        print(k,len(seq),{label:sum(r[label] for r in seq) for label in ("same_as_account","account_big","source_big","touch_depth_short")})
    for p in ("sources","tapes"):
        for r in pd.read_csv(OUT/(p+".csv")).itertuples():
            assert hashlib.sha256((ROOT/r.file).read_bytes()).hexdigest()==r.sha256,r.file
    print("Original inputs match hashes. Reconstructed candidate totals agree within one paisa.")


def docs():
    index = []
    for f in sorted((ROOT/"docs").rglob("*")):
        if not f.is_file() or f.name.startswith("148_"):
            continue
        if f.suffix==".pdf":
            with pymupdf.open(f) as doc:
                s = "\f".join(p.get_text() for p in doc)
                pages = len(doc)
        else:
            s = f.read_text("utf-8-sig",errors="replace")
            pages = None
        index.append(dict(file=f.relative_to(ROOT).as_posix(),sha256=hashlib.sha256(f.read_bytes()).hexdigest(),
                          pages=pages,chars=len(s),opening=" ".join(s.split())[:160]))
    print("Indexed",len(index),"documents,",sum(x["pages"] or 0 for x in index),"PDF pages")
    save("documents.csv",index)


if __name__=="__main__":
    verify()
    docs()
