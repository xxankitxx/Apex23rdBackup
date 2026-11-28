"""run every policy on every session; trades saved to out/trades_<policy>.pkl. Policies were written down before any
result was seen (28 Nov)."""
import os, pickle, sys, time
import fplab as L
OUT = os.path.join(L.HERE, "out"); os.makedirs(OUT, exist_ok=True)
POL = {
 "B0":   dict(L.BASE),
 "V075": dict(L.BASE, k_tgt=0.75), "V100": dict(L.BASE, k_tgt=1.0), "V125": dict(L.BASE, k_tgt=1.25),
 "U100": dict(L.BASE, k_tgt=1.0, hi=40.0), "U125": dict(L.BASE, k_tgt=1.25, hi=40.0),
 "S100": dict(L.BASE, k_tgt=1.0, k_stop=0.5),
 "T15":  dict(L.BASE, hold=900), "T45": dict(L.BASE, hold=2700),
 "C5":   dict(L.BASE, confirm=5.0), "C10": dict(L.BASE, confirm=10.0), "C15": dict(L.BASE, confirm=15.0),
 "P10":  dict(L.BASE, tgt=10.0), "P30": dict(L.BASE, tgt=30.0),      # for the +10 % / +30 % probability check only
 # written 28 Nov after the H1 quintile table showed the book's whole result in fast pullbacks (>= 11 pts/min, the H1
 # top-quintile edge). H1 is where this was seen; H2 and R are the test.
 "SLOW10": dict(L.BASE, slow_tgt=10.0), "SLOW12": dict(L.BASE, slow_tgt=12.0), "A45": dict(L.BASE, min_rng=45.0),
 "A45S10": dict(L.BASE, min_rng=45.0, slow_tgt=10.0),
}
SKIPF = {"FAST": lambda e: e["pb_speed"] < 11.0}
if len(sys.argv) > 1:
    SKIPF = {k: v for k, v in SKIPF.items() if k in sys.argv[1].split(",")}
    POL = {k: POL[k] for k in sys.argv[1].split(",") if k in POL}; SKIP = {}
SKIP = {"F15": 0.15, "F20": 0.20}
def main():
    real = [d for d in L.FL.days()]
    hist = L.hist_days()
    res = {k: [] for k in list(POL) + list(SKIP) + list(SKIPF)}
    t0 = time.time(); n = 0
    for kind, days in (("real", real), ("hist", hist)):
        for d in days:
            try:
                S = L.real_session(d) if kind == "real" else L.hist_session(d)
            except Exception as ex:
                print("ERR", kind, d, repr(ex)[:120], flush=True); continue
            if S is None:
                continue
            n += 1
            for k, p in POL.items():
                res[k] += L.run_day(S, p)
            for k, p0 in SKIP.items():
                res[k] += L.run_day(S, L.BASE, skip=lambda e, p0=p0: L.fp_of(e, 20.0, 10.0)["p_tgt"] < p0)
            for k, fn in SKIPF.items():
                res[k] += L.run_day(S, L.BASE, skip=fn)
            if n % 25 == 0:
                print(kind, d, n, round(time.time() - t0), "s", len(res["B0"]), flush=True)
    for k, v in res.items():
        pickle.dump(v, open(os.path.join(OUT, f"trades_{k}.pkl"), "wb"))
    print("done", n, "sessions", round(time.time() - t0), "s")
if __name__ == "__main__":
    main()
