"""pass 3: the finalists (fixed before this pass ran) on JUDGED and WINDOW, ONCE, through the harness's own path:
for every session arena.context -> generator -> arena.run_day, scored by arena.stats and pooled with the champion by
arena.pool (exactly arena.evaluate's loop, but every generator shares one context load, so the machine is spared).
Also: the round-1 xfade re-scored on real-IV (task item 1), the fade20 / fade60 / orbfade references, each finalist
pooled on top of champion + references (distinctness), and declared robustness rows (all entries 120 s late), which
were NOT used to choose anything."""
import sys, os, time, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\agents\auditor")
import numpy as np, pandas as pd
import xlib as XL
import arena
import gens as AG

HERE = os.path.dirname(os.path.abspath(__file__))
THEME = "r2_xfade_two_sided"
SPLITS = tuple(sys.argv[1].split(",")) if len(sys.argv) > 1 else ("judged", "window")
assert "holdout" not in SPLITS
FIN = json.load(open(os.path.join(HERE, "finalists.json")))          # {name: generator path}
G = {k: arena.load_gen(v) for k, v in FIN.items()}


def delayed(g, s=120):
    def f(ctx):
        return [(int(x[0]) + s,) + tuple(x[1:]) for x in (g(ctx) or [])]
    return f


GD = {k + "_d120": delayed(v) for k, v in G.items() if not k.startswith("REF")}
ALL = dict(G, **GD)
C = arena.champion_trades()
TR = {k: [] for k in ALL}; REF = []
t0 = time.time()
log = open(os.path.join(HERE, f"p3_{'_'.join(SPLITS)}.log"), "w")
days = []
for sp in SPLITS:
    days += [(sp, d) for d in XL.norm_days(sp) + XL.exp_days(sp)]
# correctness check only (not scored): the generators on 4 found sessions, to compare with the found-pass replay
VER = []
for d in XL.norm_days("found")[:3] + XL.exp_days("found")[:1]:
    ctx = arena.context(d)
    for k, g in G.items():
        for t in arena.run_day(ctx, g(ctx) or []):
            t["gen"] = k; VER.append(t)
pd.DataFrame(VER).to_parquet(os.path.join(HERE, "verify_found_trades.parquet"))
log.write(f"verify done {time.time() - t0:.0f}s\n"); log.flush()
for n, (sp, d) in enumerate(days):
    ctx = arena.context(d)
    if ctx is None:
        continue
    for k, g in ALL.items():
        for t in arena.run_day(ctx, g(ctx) or []):
            t["split"] = sp; TR[k].append(t)
    for r in ("fade20", "fade60", "orbfade"):
        for t in arena.run_day(ctx, AG.GENS[r](ctx)):
            t["ref"] = r; t["split"] = sp; REF.append(t)
    log.write(f"{n + 1}/{len(days)} {sp} {d} {time.time() - t0:.0f}s\n"); log.flush()

R = pd.DataFrame(REF)
R.to_parquet(os.path.join(HERE, f"ref_{'_'.join(SPLITS)}.parquet"))
rows = []
for k in ALL:
    T = pd.DataFrame(TR[k])
    if len(T):
        T.to_parquet(os.path.join(HERE, f"trades_{k}_{'_'.join(SPLITS)}.parquet"))
    for sp in SPLITS:
        for typ, dd in (("normal", XL.norm_days(sp)), ("expiry", XL.exp_days(sp))):
            Tt = T[T.split == sp] if len(T) else T
            r = XL.score(Tt, dd, C, k, sp, typ)
            # distinctness: on top of champion + the three fade references (references first, then the idea)
            Ct = C[C.day.isin(dd)]; Rt = R[R.day.isin(dd)] if len(R) else R
            base = arena.pool(Ct, Rt) if len(Rt) else Ct
            both = arena.pool(base, Tt[Tt.day.isin(dd)]) if len(Tt) else base
            sb, sbb = arena.stats(base, dd), arena.stats(both, dd)
            r.update(cref_day_sum=sb.get("day_sum", 0), cref_plus_day_sum=sbb.get("day_sum", 0),
                     cref_gain=round(sbb.get("day_sum", 0) - sb.get("day_sum", 0), 1))
            rows.append(r)
    rr = pd.DataFrame([x for x in rows if x["idea"] == k])
    arena.record(THEME, f"FINAL_{k}", rr, "final pass " + ",".join(SPLITS) + (" (declared robustness row, not a selection input)" if k.endswith("_d120") else ""))
# reference rows alone
for rname in ("fade20", "fade60", "orbfade"):
    for sp in SPLITS:
        for typ, dd in (("normal", XL.norm_days(sp)), ("expiry", XL.exp_days(sp))):
            Tt = R[(R.ref == rname) & (R.split == sp)] if len(R) else R
            rows.append(XL.score(Tt, dd, C, "REF_" + rname, sp, typ))
out = pd.DataFrame(rows)
out.to_csv(os.path.join(HERE, f"p3_{'_'.join(SPLITS)}.csv"), index=False)
cols = ["idea", "split", "days", "trades", "per_day", "winners", "per_trade", "day_sum", "t", "days_up", "worst_day", "champ_day_sum",
        "pooled_day_sum", "pooled_gain", "cref_day_sum", "cref_gain"]
with pd.option_context("display.width", 250, "display.max_columns", 30):
    print(out[[c for c in cols if c in out]].to_string(index=False))
log.write(f"done {time.time() - t0:.0f}s\n"); log.close()
