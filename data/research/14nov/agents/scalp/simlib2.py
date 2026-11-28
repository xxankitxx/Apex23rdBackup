"""scalp simlib2: simlib with DISK caches so repeat passes over the found split are cheap.
  * the session (fwd, fs, T, scalars) from arena.context, saved once per day;
  * every contract price series arena._price produces (real-IV, or the model where the harness uses it), saved per day.
The trades still come from arena.run_day (pick_strike, fastlab.exit_ladder, the harness spread) unchanged."""
import sys, os, time
sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\work"); sys.path.insert(0, r"D:\ApexOptions")
import numpy as np, pandas as pd
import arena, lab1s
from apex import fastlab as FL
import simlib
HERE = os.path.dirname(os.path.abspath(__file__))
PX = os.path.join(HERE, "pxcache"); os.makedirs(PX, exist_ok=True)
_orig = simlib._orig_price
_DAY = {"day": None, "px": {}, "dirty": False}


def _load_px(day):
    if _DAY["day"] == day:
        return
    _flush()
    p = os.path.join(PX, f"{day}_px.npz")
    px = {}
    if os.path.exists(p):
        z = np.load(p)
        for k in z.files:
            a = z[k]
            px[k] = None if a.size == 1 and not np.isfinite(a).any() else a.astype(np.float64)
    _DAY.update(day=day, px=px, dirty=False)


def _flush():
    if _DAY["day"] and _DAY["dirty"]:
        p = os.path.join(PX, f"{_DAY['day']}_px.npz")
        np.savez(p, **{k: (np.array([np.nan], np.float32) if v is None else v.astype(np.float32)) for k, v in _DAY["px"].items()})
        _DAY["dirty"] = False


def _price(D, K, side, mode):
    _load_px(D["day"])
    k = f"{int(K)}_{side}_{mode}"
    if k not in _DAY["px"]:
        s, how = _orig(D, K, side, mode)
        _DAY["px"][k] = None if s is None else np.asarray(s, np.float64)
        _DAY["dirty"] = True
    s = _DAY["px"][k]
    if s is None:
        return None, None
    return s, ("realiv" if mode == "realiv" else "model")


arena._price = _price


def light_ctx(day):
    p = os.path.join(PX, f"{day}_D.npz")
    if os.path.exists(p):
        z = np.load(p, allow_pickle=True)
        sc = z["sc"].item()
        D = FL.Day(day=day, expiry=sc["expiry"], dte0=sc["dte0"], dte=sc["dte"], fwd=z["fwd"], fs=z["fs"], iv=sc["iv"], T=z["T"])
        D["P"] = FL.EXP if D["dte0"] else FL.NORM
        return dict(day=day, D=D, X=None, M=None, meta=sc["meta"])
    ctx = arena.context(day)
    if ctx is None:
        return None
    D = ctx["D"]
    sc = dict(expiry=D["expiry"], dte0=bool(D["dte0"]), dte=int(D["dte"]), iv=float(D["iv"]), meta=ctx["meta"])
    np.savez(p, fwd=np.asarray(D["fwd"], np.float64), fs=np.asarray(D["fs"], np.float64), T=np.asarray(D["T"], np.float64), sc=np.array(sc, dtype=object))
    return dict(day=day, D=D, X=ctx["X"], M=ctx["M"], meta=ctx["meta"])


def run_many(variants, split="found", day_types=("normal", "expiry"), log_every=10, logf=None):
    dl = simlib.day_lists(split)
    days = sorted(set(dl["normal"] if "normal" in day_types else []) | set(dl["expiry"] if "expiry" in day_types else []))
    out = {v: [] for v in variants}
    t0 = time.time()
    for n, d in enumerate(days):
        ctx = light_ctx(d)
        if ctx is None:
            continue
        cache = {}
        for v, f in variants.items():
            try:
                sigs = f(ctx, cache) or []
            except Exception as e:
                print("ERR", v, d, repr(e), flush=True); sigs = []
            if sigs:
                out[v].extend(arena.run_day(ctx, sigs))
        _flush()
        if n % log_every == 0:
            msg = f"  {n}/{len(days)} {d} {time.time() - t0:.0f}s"
            print(msg, flush=True)
            if logf:
                open(logf, "a").write(msg + "\n")
    return {v: pd.DataFrame(t) for v, t in out.items()}


score = simlib.score
day_lists = simlib.day_lists
