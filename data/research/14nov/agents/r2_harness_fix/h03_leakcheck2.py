"""r2_harness_fix h03: finish the round-1 leak check (auditor/leakcheck.py) on the 41 generators its time box skipped,
and close two holes in it:

  1. the generator can read TODAY's full 1-minute bars through lab1s.meta()[day] (o / h / l / c / v arrays for the whole
     session) -- leakcheck scrambled ctx D / X / M only. Here today's meta arrays are scrambled after the cut minute too
     (bar k closes at 60k+59, so bars k <= cut // 60 stay).
  2. a generator (or its library) that caches per-day results in a module global returns the UNSCRAMBLED signals and
     passes. A sensitivity probe scrambles everything after 09:25 and asks whether any later signal changed; a
     generator with signals whose later signals never change is flagged "insensitive" (cached, or it reads none of
     the scrambled inputs: check by hand).
Plus a static scan of the generator and its own folder's modules for direct reads that bypass ctx (feature files with
labels, hist_wx bars, recorded tapes, today's whole-day basis).

A write guard blocks any file write outside this folder (a generator that writes is reported, not run). Time-boxed.

    py -3.13 h03_leakcheck2.py            -> leakrun2.json, leakrun2.csv
"""
import os, sys, time, glob, builtins, io, re, json
sys.path.insert(0, r"D:\ApexOptions"); sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\work")
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\agents\auditor")
import warnings; warnings.filterwarnings("ignore")
import numpy as np, pandas as pd
from apex import fastlab as FL
import arena, lab1s, leakcheck

AG = r"D:\ApexOptions\data\research\14nov\agents"
DAYS = ["2026-06-04", "2026-08-24", "2026-06-16"]          # found: two normal sessions and an expiry session
CUTS = leakcheck.CUTS
LIMIT_S = float(os.environ.get("AUD_LIMIT_S", 1100))
_open = builtins.open
_HERE = os.path.normcase(os.path.abspath(HERE))


class Blocked(Exception):
    pass


def guarded_open(file, mode="r", *a, **k):
    if isinstance(file, (str, bytes, os.PathLike)) and any(c in mode for c in "wax+"):
        p = os.path.normcase(os.path.abspath(os.fsdecode(file)))
        if not p.startswith(_HERE):
            raise Blocked(f"write to {file}")
    return _open(file, mode, *a, **k)


def _block(*a, **k):
    raise Blocked("write call")


STATIC = {
    "feature file / labels": r"hist_wx[\\/]+feat|[\"']y_|labels",
    "minute bars direct": r"arena\._wx\(|realiv_series|hist_wx",
    "recorded tape direct": r"load_day\(|ds_v2",
    "today's whole-day basis": r"\[[\"']basis[\"']\]",
    "lab1s.meta arrays": r"meta\(\)\s*\[[^\]]+\]\s*\[[\"'][ohlcv][\"']\]|meta\(\)\.get\(",
    "future rows (shift(-k) / [i+k])": r"shift\(\s*-|\[\s*i\s*\+\s*\d",
}


def static_scan(path):
    folder = os.path.dirname(path)
    txt = _open(path, encoding="utf-8", errors="ignore").read()
    mods = set(re.findall(r"^\s*(?:import|from)\s+([A-Za-z_][A-Za-z0-9_]*)", txt, re.M))
    files = [path] + [os.path.join(folder, m + ".py") for m in mods if os.path.exists(os.path.join(folder, m + ".py"))]
    hits = {}
    for f in files:
        t = _open(f, encoding="utf-8", errors="ignore").read()
        for k, rx in STATIC.items():
            n = len(re.findall(rx, t))
            if n:
                hits.setdefault(k, []).append(f"{os.path.basename(f)}:{n}")
    return hits


def meta_scrambled(day, cut, seed=7):
    """today's lab1s.meta entry with bars after the cut minute scrambled (same object swapped in the shared dict)."""
    rng = np.random.default_rng(seed)
    m = dict(lab1s.meta()[day])
    k0 = cut // 60 + 1
    for a in ("o", "h", "l", "c", "v"):
        if a in m and m[a] is not None:
            v = np.asarray(m[a], float).copy()
            if k0 < len(v):
                n = len(v) - k0
                v[k0:] = v[k0:] + (np.cumsum(rng.normal(0, 6, n)) + rng.choice([-250, 250]) if a != "v" else rng.uniform(0, 3, n) * v[k0:])
            m[a] = v
    return m


def run_scrambled(g, ctx, cut):
    M = lab1s.meta(); d = ctx["day"]; keep = M[d]
    M[d] = meta_scrambled(d, cut)
    try:
        return g(leakcheck.scrambled(ctx, cut)) or []
    finally:
        M[d] = keep


def load_fresh(path):
    """the generator with every module of its own folder re-imported, so a per-day cache in its library (vwap_lib,
    oi_lib, gk, simlib, mfeat, ...) cannot hand the scrambled run the unscrambled answer."""
    folder = os.path.normcase(os.path.dirname(os.path.abspath(path)))
    for k, m in list(sys.modules.items()):
        f = getattr(m, "__file__", None)
        if f and os.path.normcase(os.path.dirname(os.path.abspath(f))) == folder:
            del sys.modules[k]
    return arena.load_gen(path)


def check(g, path=None):
    bad = []; n_sig = 0; sens = []
    fresh = (lambda: load_fresh(path)) if path else (lambda: g)
    for d in DAYS:
        ctx = arena.context(d)
        if ctx is None:
            continue
        base = [leakcheck._norm(s) for s in (fresh()(ctx) or [])]
        for cut in CUTS:
            want = sorted(s for s in base if s[0] <= cut)
            got = sorted(leakcheck._norm(s) for s in run_scrambled(fresh(), ctx, cut) if s[0] <= cut)
            n_sig += len(want)
            if want != got:
                bad.append(dict(day=d, cut=FL.hm(cut), only_full=sorted(set(want) - set(got))[:4], only_scrambled=sorted(set(got) - set(want))[:4]))
        # sensitivity: scramble everything after 09:25; later signals should change if the generator reads its inputs
        late = sorted(s for s in base if s[0] > 10 * 60 + 59)
        got = sorted(leakcheck._norm(s) for s in run_scrambled(fresh(), ctx, 10 * 60 + 59) if s[0] > 10 * 60 + 59)
        sens.append(dict(day=d, late=len(late), changed=late != got))
    return n_sig, bad, sens


CACHED = ["greeks_select\\gen_gk_expiry.py", "greeks_select\\gen_gk_mom.py", "greeks_select\\gen_gk_mom_ng.py", "oi_flow\\gen_cwab.py",
          "oi_flow\\gen_cwab_h1800.py", "oi_flow\\gen_cwab_nf.py", "oi_flow\\gen_cwab_nf_h1800.py", "scalp\\gen_scalp_accel.py",
          "scalp\\gen_scalp_burst.py", "scalp\\gen_scalp_expfade.py", "vwap\\gen_vband2.py", "vwap\\gen_vband2_wide.py",
          "vwap\\gen_vband2_wide_g15.py", "ml_linear\\gen_B.py"]


def main_fresh():
    """re-check the generators whose libraries keep per-day caches, each run on freshly imported modules."""
    builtins.open = guarded_open; io.open = guarded_open
    saved = (pd.DataFrame.to_parquet, pd.DataFrame.to_csv, np.save, np.savez, os.replace, os.rename, os.remove, os.unlink)
    pd.DataFrame.to_parquet = _block; pd.DataFrame.to_csv = _block; np.save = _block; np.savez = _block
    os.replace = _block; os.rename = _block; os.remove = _block; os.unlink = _block
    rows = []
    try:
        for rel in CACHED:
            f = os.path.join(AG, rel); t0 = time.time()
            try:
                n, bad, sens = check(None, path=f)
                insens = all(not s["changed"] for s in sens if s["late"] > 0) and any(s["late"] > 0 for s in sens)
                rows.append(dict(gen=rel, src="fresh_modules", status="LEAK" if bad else ("ok, insensitive?" if insens else "ok"), signals=n,
                                 leaks=bad, sensitivity=sens, secs=round(time.time() - t0, 1)))
            except Blocked as e:
                rows.append(dict(gen=rel, src="fresh_modules", status="not run (writes files)", detail=str(e)[:200]))
            except Exception as e:
                rows.append(dict(gen=rel, src="fresh_modules", status="error", detail=f"{type(e).__name__}: {e}"[:200]))
            print(rel, rows[-1]["status"], rows[-1].get("signals"), rows[-1].get("secs"), flush=True)
    finally:
        builtins.open = _open; io.open = _open
        (pd.DataFrame.to_parquet, pd.DataFrame.to_csv, np.save, np.savez, os.replace, os.rename, os.remove, os.unlink) = saved
    with _open(os.path.join(HERE, "leakrun2_fresh.json"), "w", encoding="utf-8") as fh:
        json.dump(rows, fh, indent=1, default=str)


def main():
    lr = json.load(_open(os.path.join(AG, "auditor", "leakrun.json"), encoding="utf-8"))
    todo = [os.path.join(AG, x["gen"]) for x in lr if x["status"].startswith("not run")]
    fin = [AG + r"\squeeze\gen_xfade.py", AG + r"\exits_fade\gen_fade3_rt60.py", AG + r"\heavyweights\gen_thrust.py",
           AG + r"\exits_fade\gen_fade3_tp20.py"]
    done = {os.path.join(AG, x["gen"]) for x in lr}
    newer = [f for f in sorted(glob.glob(os.path.join(AG, "*", "gen_*.py")), key=os.path.getmtime)
             if f not in done and os.sep + "r2_" not in f and os.sep + "_" not in f[len(AG):] and os.sep + "auditor" + os.sep not in f
             and not f.endswith("gen_lib.py")]
    files = todo + [f for f in fin if f not in todo] + [f for f in newer if f not in todo and f not in fin]
    builtins.open = guarded_open; io.open = guarded_open
    saved = (pd.DataFrame.to_parquet, pd.DataFrame.to_csv, np.save, np.savez, os.replace, os.rename, os.remove, os.unlink)
    pd.DataFrame.to_parquet = _block; pd.DataFrame.to_csv = _block; np.save = _block; np.savez = _block
    os.replace = _block; os.rename = _block; os.remove = _block; os.unlink = _block
    t_all = time.time(); rows = []
    try:
        for f in files:
            src = "round1_unchecked" if f in todo else ("finalist_recheck" if f in fin else "newer_than_round1_run")
            rel = os.path.relpath(f, AG)
            if time.time() - t_all > LIMIT_S:
                rows.append(dict(gen=rel, src=src, status="not run (time box)")); continue
            t0 = time.time()
            st = static_scan(f)
            try:
                g = arena.load_gen(f)
                n, bad, sens = check(g)
                insens = all(not s["changed"] for s in sens if s["late"] > 0) and any(s["late"] > 0 for s in sens)
                status = "LEAK" if bad else ("ok, insensitive?" if insens else "ok")
                rows.append(dict(gen=rel, src=src, status=status, signals=n, leaks=bad, sensitivity=sens, static=st, secs=round(time.time() - t0, 1)))
            except Blocked as e:
                rows.append(dict(gen=rel, src=src, status="not run (writes files)", detail=str(e)[:200], static=st))
            except Exception as e:
                rows.append(dict(gen=rel, src=src, status="error", detail=f"{type(e).__name__}: {e}"[:200], static=st))
            print(rel, rows[-1]["status"], rows[-1].get("signals"), rows[-1].get("secs"), flush=True)
    finally:
        builtins.open = _open; io.open = _open
        (pd.DataFrame.to_parquet, pd.DataFrame.to_csv, np.save, np.savez, os.replace, os.rename, os.remove, os.unlink) = saved
    with _open(os.path.join(HERE, "leakrun2.json"), "w", encoding="utf-8") as fh:
        json.dump(rows, fh, indent=1, default=str)
    R = pd.DataFrame(rows)
    R.drop(columns=[c for c in ("leaks", "sensitivity") if c in R]).to_csv(os.path.join(HERE, "leakrun2.csv"), index=False)
    print(R.groupby(["src", "status"]).size().to_string())


if __name__ == "__main__":
    main_fresh() if "--fresh" in sys.argv else main()
