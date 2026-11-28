"""after B_verify: concentration, null summary, and the futures-roll check on the gap feature (read-only)."""
import os, sys
sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\work")
import numpy as np, pandas as pd
import arena, lab1s, lab1

V = r"D:\ApexOptions\data\research\14nov\agents\_verify\ml_linear"
pd.set_option("display.width", 250)


def ddays(sp):
    return [d for d in arena.sessions(sp) if d in lab1s.meta() and not arena.is_expiry(d) and (d in arena.REC or os.path.exists(arena._fut_path(d)))]


days = {sp: ddays(sp) for sp in ("found", "judged", "window")}

# ── null summary ──
R = pd.read_csv(os.path.join(V, "B_res_tests.csv"))
for k in ("nullT", "nullD"):
    g = R[R.variant.str.startswith(k)].groupby("split")[["trades", "winners", "per_trade", "day_sum", "pooled_gain"]].agg(["mean", "std", "min", "max"]).round(2)
    print(k); print(g.to_string())
print(R[~R.variant.str.startswith("null")].to_string(index=False))

# ── concentration (both the repro pass and the internal pass) ──
for f in ("B_tr_repro.parquet", "B_tr_idea.parquet"):
    T = pd.read_parquet(os.path.join(V, f))
    P = T[T.split.isin(["found", "judged"])].copy()
    P = P[P.apply(lambda r: r.day in days[r.split], axis=1)]
    tot = sum(arena.stats(P[P.split == sp], days[sp])["day_sum"] for sp in ("found", "judged"))
    for n in (5, 10):
        top = P.sort_values("ret", ascending=False).head(n)
        rem = sum(arena.stats(P[(P.split == sp) & ~P.index.isin(top.index)], days[sp]).get("day_sum", 0.0) for sp in ("found", "judged"))
        print(f"{f} top{n}: {top.ret.round(1).tolist()} sum {top.ret.sum():.1f} share(sum) {100 * top.ret.sum() / tot:.1f}% | "
              f"total {tot:.1f} without {rem:.1f} share(removal) {100 * (tot - rem) / tot:.1f}%")
    print(P.sort_values("ret", ascending=False).head(5)[["day", "split", "side", "i_in", "ret", "why", "price"]].to_string(index=False))

T = pd.read_parquet(os.path.join(V, "B_tr_repro.parquet"))
T = T[T.apply(lambda r: r.day in days[r.split], axis=1)]
print(T.groupby(["split", "side"]).ret.agg(["count", "mean", "median", lambda r: 100 * (r > 0).mean()]).round(2).to_string())
print(T.groupby(["split", "why"]).ret.agg(["count", "mean"]).round(2).to_string())
T["half"] = np.where(T.minute < 90, "10:00-10:44", "10:45-11:29")
print(T.groupby(["split", "half"]).ret.agg(["count", "mean", "median"]).round(2).to_string())
print(T.groupby(["split", "price"]).ret.agg(["count", "mean"]).round(2).to_string())
dd = T.groupby("day").ret.apply(lambda r: 100 * (np.prod(1 + r.to_numpy() / 100) - 1))
print("per-month day_sum:"); print(dd.groupby(dd.index.str[:7]).agg(["sum", "count"]).round(1).to_string())

# ── the gap feature vs the futures roll: near-contract change between sessions, and the spot gap ──
M = lab1s.meta()
fut = lab1._tab("fut"); spot = lab1._tab("spot")
near = fut.groupby("day").expiry.min()
sd = sorted(near.index)
roll = {d: (i > 0 and near[d] != near[sd[i - 1]]) for i, d in enumerate(sd)}
so = spot.sort_values("ts").groupby("day").c.agg(["first", "last"])
rows = []
for d in sorted(T.day.unique()):
    m = M[d]
    i = sd.index(d) if d in sd else None
    prev = sd[i - 1] if i else None
    sg = (so.loc[d, "first"] - so.loc[prev, "last"]) if (prev in so.index and d in so.index) else np.nan
    g = m["o"][0] - m["pc"]
    tt = T[T.day == d]
    dr = 100 * (np.prod(1 + tt.ret.to_numpy() / 100) - 1)
    rows.append(dict(day=d, split=tt.split.iloc[0], n=len(tt), sides="".join(s[0] for s in tt.side), fut_gap=round(g, 1), em=round(m["em"], 1),
                     gap_em=round(g / m["em"], 2), spot_gap=round(sg, 1), spot_gap_em=round(sg / m["em"], 2) if np.isfinite(sg) else np.nan,
                     roll=roll.get(d), day_ret=round(dr, 1)))
G = pd.DataFrame(rows)
print(G.to_string(index=False))
print("roll days:", int(G.roll.sum()), "of", len(G), "trade days; their day_ret sum", round(G[G.roll == True].day_ret.sum(), 1),
      "| non-roll", round(G[G.roll != True].day_ret.sum(), 1))
k = np.isfinite(G.spot_gap_em)
print("spot gap sign agrees with fut gap:", int((np.sign(G.spot_gap[k]) == np.sign(G.fut_gap[k])).sum()), "of", int(k.sum()),
      "| |spot gap/em| >= 0.62:", int((G.spot_gap_em[k].abs() >= 0.62).sum()))
G.to_csv(os.path.join(V, "B_gapdays.csv"), index=False)

# ── why judged moved: the agent's own judged trades (16:11) vs this re-run, per day and pricing mode ──
A = pd.read_parquet(r"D:\ApexOptions\data\research\14nov\agents\ml_linear\trades_B_judged_window.parquet")
A = A[A.split == "judged"]; B = T[T.split == "judged"]
print("claim judged by price:"); print(A.groupby("price").ret.agg(["count", "mean", "sum"]).round(2).to_string())
print("re-run judged by price:"); print(B.groupby("price").ret.agg(["count", "mean", "sum"]).round(2).to_string())
a = A.groupby("day").agg(n_a=("ret", "size"), ret_a=("ret", "sum"), price_a=("price", "first"))
b = B.groupby("day").agg(n_b=("ret", "size"), ret_b=("ret", "sum"), price_b=("price", "first"))
J = a.join(b, how="outer")
J["has_wx_now"] = [arena.has_wx(d) for d in J.index]
diff = J[(J.n_a.fillna(0) != J.n_b.fillna(0)) | ((J.ret_a.fillna(0) - J.ret_b.fillna(0)).abs() > 0.05) | (J.price_a != J.price_b)]
print(diff.round(2).to_string())
print("judged trade days now real-IV priced:", int(J.has_wx_now.sum()), "of", len(J))
