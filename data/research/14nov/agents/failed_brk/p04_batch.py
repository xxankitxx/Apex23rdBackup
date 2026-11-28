"""failed_brk 04: score batches of variants from the cached FOUND events (fb_sim: exact run_day sequencing, arena
stats / pool, every variant recorded with arena.record).   py -3.13 p04_batch.py <batch>"""
import os, sys, json
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\work")
import numpy as np, pandas as pd
import fb_sim

E0 = pd.read_parquet(os.path.join(HERE, "events_found.parquet"))


def filt(E, fams=None, c=None, ttf_max=None, ttf_min=None, pmax_em=None, pmin=None, age=None, tmin=0, tmax=999, trend=None, dmin=None,
         days="both", ep_max=None, m60_em=None):
    m = np.ones(len(E), bool)
    if fams is not None:
        m &= E.fam.isin(fams).to_numpy()
    if c is not None:
        m &= (E.c == c).to_numpy()
    if ttf_max is not None:
        m &= (E.ttf <= ttf_max).to_numpy()
    if ttf_min is not None:
        m &= (E.ttf >= ttf_min).to_numpy()
    if pmax_em is not None:
        m &= (E.P <= pmax_em * E.em).to_numpy()
    if pmin is not None:
        m &= (E.P >= pmin).to_numpy()
    if age is not None:
        m &= ((E.age >= age) | ~E.fam.isin(["rw1200", "rw3600", "day"])).to_numpy()
    m &= ((E.minute >= tmin) & (E.minute < tmax)).to_numpy()
    if trend == "with":
        m &= (E.m3600 > 0).to_numpy()
    elif trend == "against":
        m &= (E.m3600 < 0).to_numpy()
    if dmin is not None:
        m &= (E.depth >= dmin).to_numpy()
    if ep_max is not None:
        m &= (E.ep <= ep_max).to_numpy()
    if m60_em is not None:              # the 60-minute move toward the trade is at least this many day-sigmas
        m &= (E.m3600 >= m60_em * E.em).to_numpy()
    if days == "normal":
        m &= ~E.dte0.to_numpy()
    elif days == "expiry":
        m &= E.dte0.to_numpy()
    return E[m]


def run(batch):
    V = BATCHES[batch]
    out = []
    for name, spec in V.items():
        spec = dict(spec)
        if "parts" in spec:
            fr = []
            for q in spec["parts"]:
                q = dict(q); a, b_ = q.pop("exn", "E0"), q.pop("exe", "E0")
                fr.append(filt(E0, **q).assign(exn=a, exe=b_))
            E = pd.concat(fr, ignore_index=True)
            exn = exe = "E0"
        else:
            exn, exe = spec.pop("exn", "E0"), spec.pop("exe", "E0")
            E = filt(E0, **spec)
        R, T = fb_sim.score(E, name, exn, exe, note=f"{batch}: " + json.dumps(dict(spec, exn=exn, exe=exe), default=str))
        h = fb_sim.halves(T)
        for typ in ("normal", "expiry"):
            Tt = T[T.dte.eq(0) == (typ == "expiry")] if len(T) else T
            hh = fb_sim.halves(Tt) if len(Tt) else {}
            R.loc[R.days == typ, "h1"] = hh.get("h1"); R.loc[R.days == typ, "h2"] = hh.get("h2")
        out.append(R)
    A = pd.concat(out, ignore_index=True)
    A.to_csv(os.path.join(HERE, f"scan_{batch}.csv"), index=False)
    cols = ["idea", "days", "trades", "per_day", "winners", "per_trade", "day_sum", "t", "days_up", "worst_day", "h1", "h2", "pooled_gain"]
    with pd.option_context("display.width", 250, "display.max_rows", 500):
        print(A[cols].to_string(index=False))


BATCHES = {}
# batch b1 (not run: too broad): each family alone, every c, default ladder and the three alternatives (broad map)
b = {}
for fam in ("rw1200", "rw3600", "day", "or15", "or30", "pdx"):
    for c in (2.0, 6.0, 12.0):
        for ex in ("E0", "E1", "E2", "E3"):
            b[f"{fam}_c{int(c)}_{ex}"] = dict(fams=[fam], c=c, exn=ex, exe=ex)
BATCHES["b1"] = b
OR15S = dict(fams=["or15"], c=6.0, ttf_min=420, days="expiry", exe="E0")
PDXE = dict(fams=["pdx"], c=2.0, days="expiry", exe="E0")
MID = dict(fams=["or15", "or30", "day"], c=6.0, tmin=90, tmax=150, days="normal", exn="E0")
BATCHES["b2"] = {
    "x1_pdx_c2": PDXE,
    "x2_pdx_c6": dict(PDXE, c=6.0),
    "x3_or15slow_c6": OR15S,
    "x4_or15slow_c2": dict(OR15S, c=2.0),
    "x5_or15slow_c6_E1": dict(OR15S, exe="E1"),
    "x6_pdx_or15slow": dict(parts=[PDXE, OR15S]),
    "x7_slow900_all_c6": dict(fams=["day", "or15", "rw3600", "pdx"], c=6.0, ttf_min=900, days="expiry", exe="E0"),
    "x8_pdx_or15slow_rw60slow": dict(parts=[PDXE, OR15S, dict(fams=["rw3600"], c=6.0, ttf_min=900, days="expiry", exe="E0")]),
    "n1_pdx_c2_E3": dict(fams=["pdx"], c=2.0, days="normal", exn="E3"),
    "n2_pdx_c6_E3": dict(fams=["pdx"], c=6.0, days="normal", exn="E3"),
    "n3_pdx_c12_E3": dict(fams=["pdx"], c=12.0, days="normal", exn="E3"),
    "n4_mid_c6_E0": MID,
    "n5_mid_c12_E0": dict(MID, c=12.0),
    "n6_pdxE3_midE0": dict(parts=[dict(fams=["pdx"], c=6.0, days="normal", exn="E3"), MID]),
}


# batch b3: plateau of the expiry slow-failure rule over c and the minimum time to fail
BATCHES["b3"] = {
    "x9_or15slow_c12": dict(OR15S, c=12.0),
    "x10_or15slow900_c6": dict(OR15S, ttf_min=900),
    "x11_or15slow300_c6": dict(OR15S, ttf_min=300),
    "x12_or15slow600_c6": dict(OR15S, ttf_min=600),
}
if __name__ == "__main__":
    run(sys.argv[1])
