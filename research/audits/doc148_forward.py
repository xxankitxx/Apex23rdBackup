"""Earlier-day estimates of incremental value. Diagnostic only. No threshold or hyperparameter search."""
import numpy as np
import pandas as pd
from doc148_study import OUT, ROOT, DEC, BOOKS, dump, ledger, cost, BASE


def read(name):
    return pd.read_csv(OUT/(name+".csv"))


def features(df, mode):
    x = pd.DataFrame(index=df.index)
    for b in BOOKS[:5]:
        x[b] = (df.src==b).astype(float)
    x["dte0"] = (df.expiry==df.day).astype(float)
    if mode.startswith("hold"):
        x["gain"] = df.gain
        if mode=="hold_more":
            x["give"] = df.give
            x["spread"] = df.spread
            x["signed_future"] = df.side_move
            x["basket_bp"] = df.basket_bp
    else:
        if mode.startswith("trigger"):
            x["elasticity"] = 100*df.delta.abs()/df.premium
            x["spread"] = df.spread_pct
        else:
            x["elasticity"] = 100*df.delta_in.abs()/df.entry_ask
            x["spread"] = 100*(df.entry_ask-df.entry_bid)/df.entry_ask
        if mode.endswith("_more"):
            for k in ["wmove60","bn60","fn60","dom_z","breadth60_dir"]:
                x[k] = df[k]
    return x


def predict(train, test, mode, target):
    x,y = features(train,mode),features(test,mode)
    med = x.median().fillna(0)
    x,y = x.fillna(med),y.fillna(med)
    mu,sd = x.mean(),x.std(ddof=0).replace(0.,1.)
    x = ((x-mu)/sd).clip(-4,4).to_numpy()
    y = ((y-mu)/sd).clip(-4,4).to_numpy()
    response = train[target].clip(-30,30).to_numpy()
    weights = np.linalg.solve(x.T@x+np.eye(x.shape[1])*len(x)*.5,x.T@(response-response.mean()))
    return y@weights+response.mean()


def main():
    a = read("trades")
    d = a[a.day>=DEC].copy()
    tr = read("training").dropna(subset=["sale"]).copy()
    tr["remaining"] = 100*(tr.exit_bid-tr.sale)/tr.entry_ask * (1-.0015-1.18*.0003563)
    o = read("orders")
    e = o[o.account.isin(BOOKS[:5])].copy()
    # Each source trade is valued on its own with 65-unit lots from a fresh reference capital.
    from doc148_study import pnl
    e["value"] = [pnl(BASE,v.entry_ask,v.exit_bid,"fees")[1]/1000 for v in e.itertuples()]
    for day,grp in d.groupby("day"):
        earlier = tr[tr.day<day]
        entries = e[e.day<day]
        test = grp.dropna(subset=["sale"])
        d.loc[grp.index,"entry_train_n"] = len(entries)
        for mode in ("entry","entry_more","trigger","trigger_more"):
            d.loc[grp.index,mode+"_pred"] = predict(entries,grp,mode,"value")
            if mode.startswith("trigger"):
                candidates = e[e.day==day]
                e.loc[candidates.index,mode+"_pred"] = predict(entries,candidates,mode,"value")
        d.loc[test.index,"hold_train_n"] = len(earlier)
        for mode in ("hold","hold_more"):
            d.loc[test.index,mode+"_pred"] = predict(earlier,test,mode,"remaining")
    scenarios = []
    d["real_remaining"] = 100*(d.exit_bid-d.sale)/d.entry_ask*(1-.0015-1.18*.0003563)
    for case in ("hold","hold_more","always_sell"):
        acts = d.sale.notna()
        if case!="always_sell":
            acts &= d[case+"_pred"] < 0
        d[case] = d.exit_bid.where(~acts,d.sale)
        for day,grp in d.groupby("day"):
            z = ledger(list(grp.itertuples()),"fees",case)
            hit = acts.loc[grp.index]
            diff = z[:,1]-grp.fees_pnl.to_numpy()
            scenarios.append(dict(day=day,case=case,pnl=z[-1,2]-BASE,delta=diff.sum(),changed=hit.sum(),
                            win_to_loss=((grp.fees_pnl>0)&(z[:,1]<=0)).sum(),
                            loss_to_win=((grp.fees_pnl<=0)&(z[:,1]>0)).sum()))
    for mode in ("trigger","trigger_more"):
        for day,grp in d.groupby("day"):
            keep = grp[grp[mode+"_pred"]>=0]
            end = ledger(list(keep.itertuples()),"fees")[-1,2] if len(keep) else BASE
            scenarios.append(dict(day=day,case=mode,pnl=end-BASE,delta=end-BASE-grp.fees_pnl.sum(),
                                  changed=len(grp)-len(keep)))
    dump(e[e.day>=DEC][["day","time_in","src","rr","n","trigger_pred","trigger_more_pred","value"]],"source_predictions")
    dump(d[["day","time_in","src","rr","n","entry_train_n","entry_pred","entry_more_pred","trigger_pred","trigger_more_pred",
            "hold_train_n","hold_pred","hold_more_pred","real_remaining","observed","sale_time","sale","exit_bid",
            "fees_pnl","net_return_pct","return_pct","bid_max_pct"]],"predictions")
    dump(pd.DataFrame(scenarios),"forward")
    # Same-clock descriptive opportunity attribution only. Some stand-ins compete for the same second.
    events = read("summit")
    events = events[events.event!="summit"].copy()
    reasons = {"same side after":"Leader same side","falling knife":"Domino","filler trades":"Filler window",
               "against the day":"ORB vs open","move against":"Pullback displacement","twice running":"Repeated loss",
               "already won":"Crowd","volatility":"Volatility","top tenth":"High call"}
    events["why"] = [next((v for k,v in reasons.items() if k in str(r.reason)),r.event) for r in events.itertuples()]
    dump(events,"opportunities")
    book = read("books")
    u = book[book.day>=DEC]
    agg = u.groupby("account").agg(days=("day","size"),orders=("n","sum"),wins=("wins","sum"),
               green=("gross",lambda x:sum(x>0)),red=("gross",lambda x:sum(x<0)),
               total=("gross","sum"),median=("gross","median"),worst=("gross","min"),best=("gross","max"),
               open_count=("open","sum"),fee_days=("fee_result","count"),
               fee_green=("fee_result",lambda x:sum(x>0)),fee_red=("fee_result",lambda x:sum(x<0)),
               fee_total=("fee_result","sum"),fee_median=("fee_result","median"),
               fee_best=("fee_result","max"),fee_worst=("fee_result","min")).reset_index()
    agg["without_best"] = agg.total-agg.best
    agg["fee_without_best"] = agg.fee_total-agg.fee_best
    dump(agg,"december_books")


if __name__ == "__main__":
    main()
