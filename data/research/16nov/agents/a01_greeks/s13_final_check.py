"""s13: the proposals re-run with lab's OWN functions only (lab.veto_test, lab.photo_admit, lab.account, lab.compare),
exactly as written in the structured answer, so that anyone can repeat them without my helper module."""
import sys

sys.path.insert(0, r"D:\ApexOptions\data\research\16nov")
import lab

base = lab.account()
print("BASELINE"); lab.summary(base, show=True)


def num(v):
    return v is not None and v == v


PROPS = {
    "A  expiry day and the option's own IV fell 0.5 or more in 5 min":
        lambda w: w.get("dte") == 0 and num(w.get("opt_iv_chg5")) and w["opt_iv_chg5"] <= -0.5,
    "D  premium's own 5-minute volatility <= 1.34":
        lambda w: num(w.get("prem_rv5")) and w["prem_rv5"] <= 1.34,
    "C  last 15 minutes' range <= 35 points":
        lambda w: num(w.get("range15")) and w["range15"] <= 35,
}
import pandas as pd  # noqa: E402
pd.set_option("display.width", 250)
df = lab.trades()
con = df[df.book == "conductor"].copy()
con["dte_bucket"] = pd.cut(con.w_dte.astype(float), [-1, 0, 3, 9], labels=["expiry day (0)", "1 to 3 days", "4 to 6 days"])
by_day = {d: base[d]["ret_day_pct"] for d in base}
g = con.groupby("dte_bucket", observed=True).agg(days=("day", "nunique"), trades=("ret_pct", "size"), winners=("ret_pct", lambda x: int((x > 0).sum())),
                                                 mean_ret=("ret_pct", "mean"), median_gearing=("w_gearing", "median"),
                                                 median_prem_rv5=("w_prem_rv5", "median"))
g["sum_of_day_results"] = [round(sum(by_day[d] for d in con.loc[con.dte_bucket == b, "day"].unique()), 1) for b in g.index]
print("\nTHE LIVE ACCOUNT BY DAYS TO EXPIRY"); print(g.round(2))
nd = con[con.w_dte.astype(float) >= 1].copy()
nd["quiet"] = nd.w_prem_rv5.astype(float) <= 1.34
print("\nlive account, normal days, by 'premium quiet' (prem_rv5 <= 1.34):")
print(nd.groupby("quiet").agg(days=("day", "nunique"), trades=("ret_pct", "size"), winners=("ret_pct", lambda x: int((x > 0).sum())),
                              mean_ret=("ret_pct", "mean"), sum_ret=("ret_pct", "sum")).round(2))

for name, blk in PROPS.items():
    print("\n" + "=" * 110 + "\n" + name)
    for books in (["c20_9y"], lab.LIVE_POOL, ["conductor"]):
        lab.veto_test(lambda r, blk=blk: bool(blk({k[2:]: (None if (isinstance(v, float) and v != v) else v) for k, v in r.items() if k.startswith("w_")})),
                      books=books)
    res = lab.account(admit=lab.photo_admit(lambda w, t, m, blk=blk: not blk(w)))
    lab.summary(res, show=True)
    lab.compare(res, base)
    for pool in (["c20_9y"], ["tp_c20_9y"], ["c20_9t"]):
        b0 = lab.account(members=pool)
        r1 = lab.account(members=pool, admit=lab.photo_admit(lambda w, t, m, blk=blk: not blk(w)))
        c = lab.compare(r1, b0, show=False)
        print(f"   pool {pool}: {lab.summary(b0)['sum_pct']:+.1f} -> {lab.summary(r1)['sum_pct']:+.1f} ({c['sum_diff']:+.1f}), better {c['better']}, worse {c['worse']}")
