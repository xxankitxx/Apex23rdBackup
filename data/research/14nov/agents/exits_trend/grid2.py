"""exits_trend grid round 2 (FOUND only): pure time stops, conditional time stops (confirm-or-leave), time-of-day
holds. Same one-pass machinery as grid.py."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import grid, fam, lab1s
NO = 999.0
def W(T, sl=0.30): return lambda c, i, s: dict(hold=T, sl=sl, trail=NO, floor=None, ptrail=False)
NV = {f"t{T}w": W(T) for T in (60, 120, 180, 300, 450)}
NV.update({
 "cf120": lambda c, i, s: dict(stall=(120, 0.04, 1.0)),
 "cf300": lambda c, i, s: dict(stall=(300, 0.08, 1.0)),
 "pm300w": lambda c, i, s: dict(hold=300, sl=0.30, trail=NO, floor=None) if i >= 3600 else dict(hold=0),
 "tod": lambda c, i, s: (dict(hold=300, sl=0.30, trail=NO, floor=None) if i < 3 * 3600 else dict(hold=3600)),
})
EV = {f"t{T}w": W(T) for T in (60, 120, 180, 300, 450)}
EV.update({
 "t300wc300": lambda c, i, s: dict(hold=300, sl=0.30, trail=NO, floor=None, ptrail=False, cool=300),
 "t300s15": lambda c, i, s: dict(hold=300, sl=0.15, trail=NO, floor=None, ptrail=False),
})
PB = {f"t{T}w": W(T) for T in (120, 600, 900)}


def entries(D, X):
    if D["dte0"]:
        return {"exp": lab1s.sig_exp(D, X)}
    return {"pb": fam.sig_pb(D, X, W=1200, vmin=40.0, pb=0.5, amax=900, rs=5.0),
            "brk": fam.sig_brk(D, X, W=1200, vmin=40.0, gap=900),
            "brk600": fam.sig_brk(D, X, W=600, vmin=30.0, gap=900),
            "dayx": fam.sig_dayx(D, X)}

# hold=0 would still trade one second; drop those signals instead (pm300w = no morning entries)
_orig_run = grid.arena.run_day
def run_day(c, s2, mode=None):
    return _orig_run(c, [x for x in s2 if not (x[3] and x[3].get("hold") == 0)], mode)
grid.arena.run_day = run_day


class Mix(dict):
    pass


def main():
    grid.entries = entries
    # per entry ladders: pb gets PB, others NV
    V = {}
    grid.NV = NV; grid.EV = EV
    orig_entries = entries
    import time, pandas as pd
    t0 = time.time(); out = []
    A = grid.arena
    for n, d in enumerate(A.sessions("found")):
        typ = "expiry" if A.is_expiry(d) else "normal"
        if typ == "expiry" and not A.has_wx(d):
            continue
        c = A.context(d)
        if c is None:
            continue
        grid._MEMO.clear()
        D, X = c["D"], c["X"]
        for en, sig in orig_entries(D, X).items():
            Vs = EV if typ == "expiry" else (PB if en == "pb" else NV)
            for vn, f in Vs.items():
                s2 = [(i, side, tag, f(c, i, side)) for (i, side, tag) in sig]
                for t in A.run_day(c, s2):
                    t["ent"] = en; t["var"] = vn; out.append(t)
        if n % 20 == 0:
            print(n, d, round(time.time() - t0, 1), len(out), flush=True)
    pd.DataFrame(out).to_parquet("grid_found2.parquet")
    print("done", round(time.time() - t0, 1))


if __name__ == "__main__":
    main()
