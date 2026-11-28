"""pass 1 (FOUND split only): every day-extreme / near-extreme box break, its causal features and the harness's
isolated results for the fade, the follow, delayed and confirmation entries, plus the fade20 / fade60 / orbfade
references. Writes ev_<split>.parquet (one row per event) and lab_<split>.parquet (one row per candidate trade)."""
import sys, os, time, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\agents\auditor")
import numpy as np, pandas as pd
import xlib as XL
import arena
import gens as AG

SPLIT = sys.argv[1] if len(sys.argv) > 1 else "found"
assert SPLIT == "found", "pass 1 labels the tuning half only"
HERE = os.path.dirname(os.path.abspath(__file__))
days = XL.norm_days(SPLIT) + XL.exp_days(SPLIT)
EV, LB, REF = [], [], []
t0 = time.time()
log = open(os.path.join(HERE, f"p1_{SPLIT}.log"), "w")


def add(day, eid, name, i, side, exits, ctx, extra=None):
    if i is None or i >= XL.N:
        return
    t = XL.lab(ctx, i, side, exits, tag=name)
    if t is None:
        return
    r = dict(day=day, eid=eid, lab=name, i=int(i), side=side, i_in=int(t["i_in"]), i_out=int(t["i_out"]), ret=float(t["ret"]),
             why=t["why"], K=float(t["K"]), price=t["price"])
    LB.append(r)


for n, d in enumerate(days):
    ctx = arena.context(d)
    if ctx is None or not ctx["meta"].get("em"):
        continue
    D = ctx["D"]; fs = D["fs"]; exp = bool(D["dte0"])
    evs = XL.events(ctx)
    for k, e in enumerate(evs):
        eid = f"{d}#{k}"
        f = XL.feats(ctx, e)
        cb = XL.conf_back(fs, e); ch = XL.conf_hold(fs, e)
        EV.append(dict(day=d, eid=eid, exp=exp, i=e["i"], bside=e["bside"], W=e["W"], hb=e["hb"], lb=e["lb"], zr=e["zr"], zrv=e["zrv"],
                       xday=e["xday"], top10=e["top10"], cb=cb if cb is not None else -1, ch=ch if ch is not None else -1, **f))
        i, bs, fd = e["i"], e["bside"], XL.opp(e["bside"])
        if not exp:
            add(d, eid, "fx0", i, fd, XL.XE, ctx); add(d, eid, "fr0", i, fd, XL.RV, ctx)
            add(d, eid, "fn0", i, bs, None, ctx); add(d, eid, "fl0", i, bs, XL.XE, ctx)
            if e["xday"]:
                add(d, eid, "fx120", i + 120, fd, XL.XE, ctx); add(d, eid, "fr120", i + 120, fd, XL.RV, ctx)
                add(d, eid, "fn120", i + 120, bs, None, ctx)
                if cb is not None:
                    add(d, eid, "cbx", cb, fd, XL.XE, ctx); add(d, eid, "cbr", cb, fd, XL.RV, ctx)
                    add(d, eid, "cbx120", cb + 120, fd, XL.XE, ctx); add(d, eid, "cbr120", cb + 120, fd, XL.RV, ctx)
                if ch is not None:
                    add(d, eid, "chn", ch, bs, None, ctx); add(d, eid, "chn120", ch + 120, bs, None, ctx)
        elif e["xday"]:
            add(d, eid, "fx0", i, fd, XL.XE, ctx); add(d, eid, "fr0", i, fd, XL.RV, ctx)
            add(d, eid, "fe0", i, bs, None, ctx); add(d, eid, "fe120", i + 120, bs, None, ctx)
            add(d, eid, "fx120", i + 120, fd, XL.XE, ctx)
            if cb is not None:
                add(d, eid, "cbx", cb, fd, XL.XE, ctx)
    for g in ("fade20", "fade60", "orbfade"):
        for t in arena.run_day(ctx, AG.GENS[g](ctx)):
            t["ref"] = g; REF.append(t)
    log.write(f"{n + 1}/{len(days)} {d} exp={exp} ev={len(evs)} lab={len(LB)} {time.time() - t0:.0f}s\n"); log.flush()

pd.DataFrame(EV).to_parquet(os.path.join(HERE, f"ev_{SPLIT}.parquet"))
pd.DataFrame(LB).to_parquet(os.path.join(HERE, f"lab_{SPLIT}.parquet"))
pd.DataFrame(REF).to_parquet(os.path.join(HERE, f"ref_{SPLIT}.parquet"))
log.write(f"done {time.time() - t0:.0f}s\n"); log.close()
