"""Illustrative first-available portfolios constructed from recorded successful source fills, no live edits."""
from doc148_forward import read
from doc148_study import dump, ledger, BASE, DEC, pnl
import pandas as pd

P,O,L,F,N,S,H = "apex_edge spot_orb45 ts_c20_9y rev_fbreak noise_brk c20_9s c20_9h".split()
ROUTES = {"PB":[P], "PB_OR":[P,O], "PB_OR_failed":[P,O,F], "PB_OR_leader":[P,O,L],
          "PB_OR_stale":[P,O,S], "PB_OR_half":[P,O,H], "PB_OR_failed_leader":[P,O,F,L],
          "four":[P,O,L,N],"four_trigger":[P,O,L,N],"four_trigger_more":[P,O,L,N]}


def main():
    o,books = read("orders"),read("books")
    p = read("source_predictions").rename(columns={"src":"account"})
    o = o.merge(p[["day","account","n","trigger_pred","trigger_more_pred"]],how="left",on=["day","account","n"],validate="one_to_one")
    out,log = [],[]
    for name,order in ROUTES.items():
        for day in sorted(books.day.unique()):
            if (day < "2026-11-17" and name!="PB_OR") or (N in order and day<"2026-12-03"):
                continue
            assert set(books[(books.day==day)&(~books.open)].account)>=set(order)
            c = o[(o.day==day)&o.account.isin(order)].copy()
            c["priority"] = c.account.map({b:i for i,b in enumerate(order)})
            rows = []
            free = 0
            for t in c.sort_values(["trigger_t","priority","n"]).itertuples():
                assert t.trigger_t <= t.t_in < t.t_out
                decision = "busy" if t.trigger_t<=free else "take"
                if decision=="take" and "trigger" in name:
                    score = t.trigger_more_pred if name.endswith("_more") else t.trigger_pred
                    assert pd.notna(score)
                    if score<0:
                        decision = "negative_estimate"
                if decision=="take":
                    rows.append(t)
                    free = t.t_out
                log.append(dict(route=name,day=day,book=t.account,n=t.n,time_in=t.time_in,decision=decision))
            r = dict(day=day,route=name,orders=len(rows))
            for mode in ("ltp","fees","stress"):
                vals = ledger(rows,mode) if rows else []
                r[mode] = vals[-1,2]-BASE if rows else 0.
            for bp in (10,25,50):
                cash = BASE
                for t in rows:
                    cash += pnl(cash,t.entry_ask*(1+bp/10000),t.exit_bid*(1-bp/10000),"fees")[1]
                r["fees_plus_"+str(bp)] = cash-BASE
            out.append(r)
    df = pd.DataFrame(out)
    dump(df,"routes")
    dump(pd.DataFrame(log),"route_decisions")
    groups = []
    for tag,s in [("Nov17_30",df[(df.day<DEC)&(df.day>="2026-11-17")]),("Dec01_18",df[df.day>=DEC]),("Dec03_18",df[df.day>="2026-12-03"])]:
        for name,v in s.groupby("route"):
            if N in ROUTES[name] and tag!="Dec03_18":
                continue
            groups.append(dict(window=tag,route=name,days=len(v),orders=sum(v.orders),
                               up=sum(v.fees>0),down=sum(v.fees<0),flat=sum(v.fees==0),
                               ltp=v.ltp.sum(),fees=v.fees.sum(),stress=v.stress.sum(),
                               median=v.fees.median(),worst=v.fees.min(),ex_best=v.fees.sum()-v.fees.max()))
    dump(pd.DataFrame(groups),"route_summary")


if __name__=="__main__":
    main()
