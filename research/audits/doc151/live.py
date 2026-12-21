"""After-cost comparison of the actual four live paper ledgers, independent of replay."""
import datetime as dt
import json
from pathlib import Path
import sys
from run import score, ASOF, ROOT, IST

LABELS={"conductor":"Advanced Entry + Exits + Pressure","trial_summit":"Original Summit",
        "trial_plan_pressure":"Exits + Pressure","trial_entry":"Advanced Entry"}


def funded_price(trade, cash, buy, sell, day):
    """Recompute both legs from saved photographs. No market data lookup."""
    if str(ROOT) not in sys.path:
        sys.path.insert(0, str(ROOT))
    from apex.engine import summit_net
    from types import SimpleNamespace

    try:
        original = trade.get("funded") or {}
        if original.get("missing"):
            return None, original["missing"]
        if not original:
            return None, "missing funded estimate"

        def photo(e, side):
            px, qty, size = ("apx","aq","aqty") if side=="buy" else ("bpx","bq","bqty")
            levels = e["levels"]
            snapshot = {px:[[p for p,n in levels]], qty:[[n for p,n in levels]], size:[e["top_qty"]],
                        "depth_ns":[e["depth_ns"]], "recv_ns":[e["quote_ns"]]}
            quote = dict(id=0, age=e["age"], bid=e["bid"], ask=e["ask"], key=e["key"])
            return dict(now_s=e["t"],entry_snap=snapshot),quote

        book=SimpleNamespace(day=day,trades=[dict(funded=dict(balance=cash))])
        ctx,o=photo(buy,"buy")
        entry=summit_net.buy(book,ctx,o,trade)
        ctx,o=photo(sell,"sell")
        result=summit_net.sell(book,ctx,o,dict(trade,funded=entry))
        if result.get("missing") or result!=original:
            return None,"funded balance or depth mismatch"
        return dict(qty=result["qty"],entry=result["buy"],exit=result["sell"],pnl=result["net"],
                    charges=result["buy_fee"]+result["sell_fee"],capital=result["balance"]),""
    except (KeyError,IndexError,AttributeError,TypeError,ValueError,ArithmeticError):
        return None,"invalid saved price evidence"


def price(books, logs):
    rows=[]
    summary=[]
    for name,label in LABELS.items():
        book=books.get(name)
        if book is None:
            summary.append(dict(account=name,label=label,status="missing ledger"))
            continue
        cash=score.CASH
        gross=fees=won=lost=peak=w=l=0
        problem=""
        prev=0
        trades=book['trades']
        funded = book.get("day","") >= "2026-12-22" or any("funded" in t for t in trades)
        if not trades and not logs.get(name):
            problem="no decision log or fills, check account startup"
        for n,t in enumerate(trades,1):
            if t.get("adjustment") or t["t_in"]<prev or t["t_out"]<t["t_in"]:
                problem=problem or "adjustment or invalid chronology"
            prev=t["t_out"]
            gross+=t["pnl_rs"]
            r=dict(account=name,n=n,source=t["src"],contract=t["key"],entry=t["time_in"],exit=t["time_out"],
                   gross=t["pnl_rs"],paper_qty=t["qty"],reason=t["reason"],model=(t.get("entry_model") or {}).get("action"))
            a,b=t.get("live_buy") or {},t.get("live_sell") or {}
            if not problem:
                for event,at,side in ((a,t["t_in"],"buy"),(b,t["t_out"],"sell")):
                    if (event.get("book")!=name or event.get("key")!=t["key"] or event.get("kind")!=side
                            or abs(event.get("t",0)-at)>.01 or event.get("age") is None
                            or not 0<=event["age"]<=5):
                        problem="missing, late or stale "+side+" quote"
                        break
            if not problem:
                if funded:
                    z,problem=funded_price(t,cash,a,b,book["day"])
                else:
                    z,problem=score.simulate(t,cash,"touch",(a,b))
                if z:
                    net=z["pnl"]
                    cash=z["capital"]
                    peak=max(peak,cash-score.CASH)
                    fees+=z["charges"]
                    won+=max(0,net)
                    lost+=min(0,net)
                    w+=int(net>0)
                    l+=int(net<0)
                    r.update(units=z["qty"],ask=z["entry"],bid=z["exit"],fees=round(z["charges"],2),
                             net=round(net,2),capital=round(cash,2))
            r["issue"]=problem
            rows.append(r)
        if book.get("pos") or book.get("owner"):
            problem=problem or "open or pending at snapshot"
        if abs(book["capital"]-score.CASH-gross)>.02:
            problem=problem or "gross balance mismatch"
        result=dict(account=name,label=label,status=problem or "priced",trades=len(trades),gross=round(gross,2),
                    basis="funded" if funded else "legacy touch",
                    declined=sum(x["event"]=="entry_declined" for x in logs.get(name,[])))
        if not problem:
            result.update(wins=w,losses=l,won=round(won,2),lost=round(lost,2),charges=round(fees,2),
                          net=round(cash-score.CASH,2),giveback=round(peak+score.CASH-cash,2))
        summary.append(result)
    return summary,rows


def render(day,summary):
    method = ("Visible depth at the recorded decision times, dated estimated fees and a separate all-in balance per account."
              if any(z.get("basis")=="funded" for z in summary) else "Legacy best-quote calculation with the original Doc 150 charge assumptions.")
    lines=[f"# Live paper results · {day} IST","",
           "Recorded live-feed decisions. Each account starts with ₹1,00,000 and takes all affordable lots. " + method + " Broker execution and queue priority are unconfirmed. Missing prices invalidate the remaining net ledger.","",
           "| Account | Trades | W / L | Gross ₹ | Charges ₹ | Net ₹ | Giveback ₹ | Status |",
           "| --- | ---: | ---: | ---: | ---: | ---: | ---: | --- |"]
    for z in summary:
        def val(k):
            return f"{z[k]:,.2f}" if k in z else "—"
        lines.append(f"| {z['label']} | {z.get('trades','—')} | {z.get('wins','—')} / {z.get('losses','—')} | {val('gross')} | {val('charges')} | {val('net')} | {val('giveback')} | {z['status']} |")
    lines+=["","[Trade ledger](trades.csv) · [Account summary](summary.csv)"]
    return "\n".join(lines)+"\n"


def main(day):
    if dt.date.fromisoformat(day).isoformat()!=day:
        raise ValueError("Expected YYYY-MM-DD")
    now=dt.datetime.now(IST)
    if day>str(now.date()) or (day==str(now.date()) and now.hour<16):
        raise SystemExit("Live comparison is for after 16:00 IST.")
    source=ROOT/"data/paper"
    journal=source/(day+".json")
    if not journal.is_file():
        raise SystemExit("Missing live journal. No replay figures substituted.")
    books=score.data(journal)
    logs={}
    for k in LABELS:
        p=source/f"{k}_{day}.jsonl"
        logs[k]=[json.loads(line) for line in p.read_bytes().splitlines() if line] if p.exists() else []
    s,t=price(books,logs)
    out=Path(__file__).resolve().parent/"live"/day
    out.mkdir(parents=True,exist_ok=True)
    score.OUT=out
    score.save("summary",s)
    score.save("trades",t)
    (out/"comparison.md").write_text(render(day,s),"utf8")
    print(out/"comparison.md")
    print(json.dumps(s,ensure_ascii=True))
    if any(x["status"]!="priced" for x in s):
        raise SystemExit("Check missing data before drawing conclusions.")


if __name__=="__main__":
    main(sys.argv[1] if len(sys.argv)>1 else ASOF)
