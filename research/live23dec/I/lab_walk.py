"""Letter I, 23 Dec: runs the LAB ONLY (no engine, no option simulation) over recorded sessions in the configuration that
runs now (trained models off), each day started from the state the live Lab had that morning
(data/forecast_lab/state_morning_<day>.json, so it knows nothing of the day), and keeps every futures forecast.
Parts that do not touch the futures forecast are skipped (features for the trained models, heavyweights, option greeks).
Read only outside this folder. Usage: py -3.13 lab_walk.py <day> [<day> ...]"""
import json, os, sys, time, glob
os.environ["OMP_NUM_THREADS"] = "1"; os.environ["OPENBLAS_NUM_THREADS"] = "1"
ROOT = r"D:\ApexOptions"; sys.path.insert(0, ROOT)
import numpy as np
from apex.forecast_lab import core as C, tape
LABD = os.path.join(ROOT, "data", "forecast_lab"); OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "origins")
os.makedirs(OUT, exist_ok=True)

class Kf0:
    def step(self, *a): return 0.0
class FutLab(C.Lab):
    def _chain(self, inp, t):
        if int(t) % C.FULL_EVERY and self.chain is not None and self.chain.get("exp") == inp["expiry"]: return
        super()._chain(inp, t)
        self.opt_hist = {}
    def _new_day(self, day):
        super()._new_day(day); self.kf = Kf0()

def make(day):
    s = json.load(open(os.path.join(LABD, f"state_morning_{day}.json"), encoding="utf-8"))
    lab = FutLab(state=None, brain=None); lab.simulate = False; lab.kf = Kf0()
    return lab, lab.load(s, bounds=True)[1]

def second(z, i, K, o, age):
    stale = not (z["fa"][i, 0] <= 3.0); f = z["fut"][i]
    return dict(t=float(z["t"][i]), fb=np.nan if stale else f[0], fa=np.nan if stale else f[1], fl=f[2], fv=f[3], fbq=f[4], faq=f[5],
                K=K, ob=o[i, :, :, 0], oa=o[i, :, :, 1], og=age[i], expiry=str(z["expiry"]))

def walk(lab, day, on=None):
    for p in tape.parts_for(day):
        n0 = np.load(p); 
        if n0["t"].ndim != 1 or len(n0["t"]) == 0 or n0["opt"].ndim < 4: continue
        z = {k: n0[k] for k in ("t", "fut", "fa", "expiry")}; z["fut"] = z["fut"].astype(float)
        n = len(n0["strikes"]); order = np.argsort(n0["strikes"]); K = n0["strikes"][order].astype(float)
        o = n0["opt"][:, :n].astype(float)[:, order]; age = n0["age"][:, :n].astype(float)[:, order]
        for i in range(len(z["t"])):
            lab.step(second(z, i, K, o, age))
            if on is not None: on(lab, float(z["t"][i]))

def run(day):
    C.B.features = lambda *a: (None, None)
    lab, why = make(day); rows, S, seen = [], [], [None]
    def grab(lb, t):
        if lb.n and lb.last_t == t: S.append((t, lb.fm[(lb.n - 1) % len(lb.fm)]))
        fp = lb.fpath
        if fp is not None and fp["t"] == t and seen[0] != t:
            seen[0] = t; rows.append(np.r_[t, fp["F"], fp["mu"], fp["sd"], fp["cf"] * fp["qz"][:, 0], fp["cf"] * fp["qz"][:, 4]])
    a = time.process_time(); walk(lab, day, grab)
    np.savez_compressed(os.path.join(OUT, f"{day}.npz"), R=np.array(rows), S=np.array(S))
    sc = lab.score
    print(day, why, "origins", len(rows), "n", sc["n"][:4], "dir_n", sc["dir_n"], "dir_hit", sc["dir_hit"], "width", (sc["width"] / sc["n"]).round(1)[:4], "cov", (sc["cov"] / sc["n"]).round(3), f"{time.process_time()-a:.0f}s cpu", flush=True)
if __name__ == "__main__":
    for d in sys.argv[1:]:
        if not os.path.exists(os.path.join(OUT, d + ".npz")): run(d)
