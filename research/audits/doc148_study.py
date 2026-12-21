"""Daily consistency and paired action diagnostics. Run doc148_extract.py first. No engine writes."""
import hashlib
import json
import math
from decimal import Decimal as D
import numpy as np
import pandas as pd
from doc148_extract import ROOT, OUT, ACCOUNTS, BOOKS, save

BASE = 100000
LOT = 65
DEC = "2026-12-01"
# Current quoted fee schedule used as a scenario, not an invoice. Brokerage per slice.
def cost(q, px, buy):
    value = px*q
    return (20*math.ceil(q/3510) + (.0003553 + .000001)*value)*1.18 + (.00003 if buy else .0015)*value


def pnl(cash, e, x, mode):
    stress = .005 if mode=="stress" else 0.
    q = int((D(str(round(cash,8))) / (D(str(e))*LOT*(1+D(str(stress))))) // 1)*LOT
    fee = cost if mode=="fees" else lambda n,p,b: stress*n*p
    while q>0 and q*e+fee(q,e,True)>cash+1e-7:
        q -= LOT
    assert q>0
    return q, q*(x-e)-fee(q,e,True)-fee(q,x,False)


def ledger(group, mode, case="base"):
    capital = BASE
    values = []
    for a in group:
        e,x = (a.entry,a.exit) if mode in ("recorded","stress","ltp") else (a.entry_ask,a.exit_bid)
        if case!="base":
            if case.startswith("delay"):
                e = getattr(a,case)
            else:
                x = getattr(a,case)
        if mode=="recorded":
            q,v = a.qty,a.pnl_rs
        else:
            q,v = pnl(capital,e,x,mode)
        capital += v
        values.append((q,v,capital))
    return np.asarray(values)


def dump(df,name):
    df.to_csv(OUT/(name+".csv"),index=False,float_format="%.8f")


def tape(day):
    files, frames = [], []
    for f in sorted((ROOT/"data/research/ds_v2").glob(day+"*.npz")):
        files.append(dict(file=f.relative_to(ROOT).as_posix(),sha256=hashlib.sha256(f.read_bytes()).hexdigest()))
        with np.load(f) as z:
            if not len(z["t"]):
                continue
            a = {k:z[k] for k in "t fut fa opt age strikes expiry hw hwa w sym".split()}
            frames.append(a)
    return files,frames


def path(t,frames,source=False):
    chunks = []
    horizon = t.t_in+t.minutes*60 if not source and pd.notna(t.minutes) else t.t_out
    for f in frames:
        if str(f["expiry"])!=t.expiry or t.strike not in f["strikes"]:
            continue
        j = int(np.where(f["strikes"]==t.strike)[0][0])
        i = (f["t"]>=t.t_in-5)&(f["t"]<=max(t.t_out,horizon))
        side = int(t.rr=="PE")
        if not i.any():
            continue
        ft = f["fut"][i]
        fm = (ft[:,0].astype(float)+ft[:,1])/2
        fm[(f["fa"][i,0]>2)|(ft[:,0]<=0)|(ft[:,1]<ft[:,0])] = np.nan
        chunk = np.column_stack((f["t"][i],f["opt"][i,j,side],f["age"][i,j,side],fm,
                                 f["hw"][i],f["hwa"][i]))
        chunks.append(chunk)
    if not chunks and source:
        return {}
    assert chunks,(t.day,t.time_in)
    arr = np.concatenate(chunks)
    arr = arr[np.argsort(arr[:,0],kind="stable")]
    w = frames[0]["w"]
    assert all(np.array_equal(w,f["w"]) and np.array_equal(frames[0]["sym"],f["sym"]) for f in frames)
    when,bid,ask,age,fut = arr[:,:5].T
    hw,hwa = np.split(arr[:,5:],2,axis=1)
    good = (bid>0)&(ask>=bid)&(age>=0)&(age<=1.5)
    valid = good&(when>t.t_in)&(when-age>t.t_in)&(when<=t.t_out)
    fills = when-age
    side = 1 if t.rr=="CE" else -1
    before = np.flatnonzero((when<=t.t_in)&(when>=t.t_in-2)&np.isfinite(fut))
    signed, basket = np.full(len(when),np.nan),np.full(len(when),np.nan)
    if len(before):
        k = before[-1]
        signed = (fut-fut[k])*side
        usable = (hw>0)&(hw[k]>0)&(hwa<=5)&(hwa[k]<=5)
        denom = (usable*w).sum(axis=1)
        enough = denom >= .8*w.sum()
        rel = np.divide(hw-hw[k],hw[k],out=np.zeros_like(hw),where=usable)
        basket[enough] = side*(rel[enough]*w).sum(axis=1)/denom[enough]
    r = {}
    if not valid.any() and source:
        return {}
    if not source and t.day>=DEC and pd.notna(t.p20) and pd.notna(t.minutes):
        mask = good&(fills>t.t_in)&(when<=horizon)
        passage = (bid[mask]/t.entry-1)*100
        ts = when[mask]
        hit = np.flatnonzero((passage>=20-1e-7)|(passage<=-t.stop_pct+1e-7))
        r["first20"] = int(len(hit)>0 and passage[hit[0]]>0)
        r["stop_first"] = int(len(hit)>0 and passage[hit[0]]<0)
        r["race_gap"] = np.diff(np.r_[t.t_in,ts,horizon]).max()
        r["race_after_exit"] = int(len(hit)>0 and ts[hit[0]]>t.t_out)
    g = 100*(bid/t.entry_ask-1)
    high = np.maximum.accumulate(np.where(valid,g,-np.inf))
    r["fresh_rows"] = int(valid.sum())
    r["bid_max_pct"] = np.max(g[valid]) if valid.any() else None
    r["bid_min_pct"] = np.min(g[valid]) if valid.any() else None
    r["from_paid_pct"] = 100*(bid[valid].max()/t.entry-1) if valid.any() else None
    r["first_gap_s"] = min(when[valid])-t.t_in if valid.any() else None
    r["max_gap_s"] = np.diff(np.r_[t.t_in,when[valid],t.t_out]).max()
    r["need10_linear"] = .10*t.entry_ask/abs(t.delta_in) if abs(t.delta_in)>0 else np.nan
    r["need20_linear"] = r["need10_linear"]*2
    r["best_direction_pts"] = np.max(signed[valid&np.isfinite(signed)],initial=-np.inf)
    r["fut_signed"] = side*(t.fut_out-t.fut_in)
    r["iv_change"] = t.iv_out-t.iv_in
    r["delta_proxy"] = (t.fut_out-t.fut_in)*t.delta_in
    r["residual"] = t.exit-t.entry-r["delta_proxy"]
    # Exits earlier than the source signal only. Any unavailable replacement leaves the original order intact.
    stop = t.t_out-(t.exit_fill_delay_s if pd.notna(t.exit_fill_delay_s) else 0.)-.05
    # One checkpoint, based on an observed, fresh quote at five minutes. No features from later rows.
    ck = np.flatnonzero(valid&(when>=t.t_in+300)&(when<=t.t_in+303)&(when<stop))
    if len(ck):
        i = ck[0]
        later_tick = np.flatnonzero(good&(fills>when[i])&(when>when[i])&(when<=when[i]+5)&(when<stop))
        r.update(observed=when[i],gain=g[i],give=high[i]-g[i],side_move=signed[i],
                 basket_bp=basket[i]*10000,spread=100*(ask[i]-bid[i])/t.entry_ask)
        if len(later_tick):
            j = later_tick[0]
            r.update(sale=round(float(bid[j]),2),sale_time=when[j])
    if source:
        return r
    def later(key,mask,buy=False):
        hit = np.flatnonzero(mask&valid&(when<stop))
        r[key] = t.entry_ask if buy else t.exit_bid
        if not len(hit):
            return
        at = when[hit[0]]
        r[key+"_decision"] = at
        ok = np.flatnonzero(good&(when>at)&(fills>at)&(when<stop)&(when<=at+5))
        if len(ok):
            sub = ok[0]
            r[key+"_fill"] = when[sub]
            r[key] = round(float((ask if buy else bid)[sub]),2)
    half = (high >= 10)&(g<=high*.50)
    adverse = (signed<0)&(basket<0)
    later("half",half)
    later("half_fail",half&adverse)
    later("failed", (when>=t.t_in+180)&(g<=-5)&adverse&(high<3))
    later("stalled", (when>=t.t_in+600)&(abs(g)<3)&(high<8))
    # Diagnostic matching only. Delay until confirmation or one minute. Always keep original if unpaired.
    later("delay_confirm",((signed>0)&(basket>0))|(when>=t.t_in+60),True)
    later("delay_fixed",when>=t.t_in+60,True)
    return r


def main():
    o = pd.read_csv(OUT/"orders.csv")
    a = o[o.account=="conductor"].copy()
    assert len(a)==176 and a.day.nunique()==28
    assert ((a.entry_bid>0)&(a.entry_ask>=a.entry_bid)&(a.exit_bid>0)&(a.exit_ask>=a.exit_bid)).all()
    daily, details, sources, paths, samples = [],[],[],[],[]
    for day,v in a.groupby("day"):
        rows = list(v.itertuples())
        cash = v.pnl_rs.cumsum()
        r = dict(day=day,n=len(rows),wins=sum(v.pnl_rs>0),expiry=bool((v.day==v.expiry).all()),
                 high=max(0,cash.max()),low=min(0,cash.min()),giveback=max(0,cash.max())-cash.iloc[-1],
                 best_trade=v.pnl_rs.max(),worst_trade=v.pnl_rs.min())
        for mode in ("recorded","ltp","touch","fees","stress"):
            z = ledger(rows,mode)
            r[mode] = round(z[-1,2]-BASE,4)
            v[mode+"_pnl"] = z[:,1]
            v[mode+"_qty"] = z[:,0]
        r["paired_touch"] = ((v.exit_bid-v.entry_ask)*v.qty).sum()
        r["paired_fees"] = r["paired_touch"]-sum(cost(t.qty,t.entry_ask,True)+cost(t.qty,t.exit_bid,False) for t in rows)
        daily.append(r)
        details.append(v)
        fs,frames = tape(day)
        sources += fs
        for t in rows:
            paths.append(dict(day=day,n=t.n,**path(t,frames)))
        for t in o[(o.day==day)&o.account.isin(BOOKS[:5])&(o.hold_s>300)].itertuples():
            samples.append(dict(day=day,n=t.n,account=t.account,**path(t,frames,True)))
    dump(o.merge(pd.DataFrame(samples),on=["day","n","account"],validate="one_to_one"),"training")
    save("tapes.csv",sources)
    days = pd.DataFrame(daily)
    a = pd.concat(details).merge(pd.DataFrame(paths),on=["day","n"],validate="one_to_one")
    a["support"] = ((a.wmove60>0).astype(int)+(a.bn60>0).astype(int)+(a.fn60>0).astype(int)).where(a[["wmove60","bn60","fn60"]].notna().all(axis=1))
    a["return_pct"] = (a.exit/a.entry-1)*100
    a["net_return_pct"] = a.fees_pnl/a.fees_qty/a.entry_ask*100
    dump(a,"trades")
    dump(days,"daily")
    scenarios = []
    for day,grp in a.groupby("day"):
        rows = list(grp.itertuples())
        for case in ("base","half","half_fail","failed","stalled","delay_confirm","delay_fixed"):
            z = ledger(rows,"fees",case)
            hit = grp[case+"_fill"].notna() if case!="base" else pd.Series(False,index=grp.index)
            delta = z[:,1]-grp.fees_pnl.to_numpy()
            scenarios.append(dict(day=day,case=case,pnl=z[-1,2]-BASE,delta=delta.sum(),changed=hit.sum(),
                                  positive=(z[:,1]>0).sum(),negative=(z[:,1]<0).sum(),
                                  baseline_winners=(hit&(grp.fees_pnl>0)).sum(),
                                  win_to_loss=((grp.fees_pnl>0)&(z[:,1]<=0)).sum(),
                                  loss_to_win=((grp.fees_pnl<=0)&(z[:,1]>0)).sum(),
                                  unpaired=grp[case+"_decision"].count()-hit.sum() if case!="base" else 0))
    dump(pd.DataFrame(scenarios),"scenarios")
    # Freeze the published pick's source trades. Days with no trades also count.
    study = json.loads((ROOT/"research/rest17dec/pick_days.json").read_bytes())
    ps = []
    for day in study["pick"]["days"]:
        d = day["day"]
        rows = [t for t in study["ledger"] if t["day"]==d]
        bal = BASE
        for t in rows:
            bal += pnl(bal,t["entry"],t["exit"],"ltp")[1]
        assert abs((bal-BASE)/1000-day["fresh_pct"])<.006
        ps.append(dict(day=d,orders=len(rows),losses=sum(t["exit"]<=t["entry"] for t in rows),pick=bal-BASE))
    dump(pd.DataFrame(ps).merge(days[["day","recorded"]],how="left",on="day"),"selected")
    # Use the full set of saved 150 tests, with day-level summaries independent of carry rounding.
    grid = json.loads((ROOT/"research/rest17dec/pick.json").read_bytes())
    comps = []
    for i,r in enumerate(grid["rows"]):
        f = np.array(r["days"])
        y = dict(id=i,**{k:r[k] for k in ["level","rest","drop","take","lost","trades","up","down","sum_fresh","worst"]})
        y.update(median=np.median(f),lower_quarter=np.percentile(f,25),mean_worst_5=np.mean(np.sort(f)[:5]),
                 days_up_last5=int((f[-5:]>0).sum()),sum_last5=sum(f[-5:]),distinct_path_key=hashlib.sha256(str(r["days"]).encode()).hexdigest()[:16])
        comps.append(y)
    dump(pd.DataFrame(comps),"grid")
    print(days[["day","recorded","fees","stress","high"]].tail(5).round(2).to_string(index=False))


if __name__ == "__main__":
    main()
