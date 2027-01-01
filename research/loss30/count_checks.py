"""Nightly count of the two Pullback checks of docs/193. Reads saved records and recorded prices only; changes nothing. Run after the close.
    py -3.13 research/loss30/count_checks.py [first day] [last day]      default: from 2026-12-28
B  DEARER   : on an ordinary (not expiry) day, a pullback buy whose option price at the signal is above its price when Nifty last crossed this level on the way out.
A  KNIFE    : a Pullback buy (any day) with the futures push against it: signal_trig.z under -1.5.
Mark, fixed 25 Dec 2026, at exactly 30 refused trades: they average below -1 %, at least 4 points worse than the kept trades, and are still worse without the refused trade that lost most.
Results are after spread and charges, from the recorded bid and ask at the buying and selling second."""
import json, sys, numpy as np
from pathlib import Path
R = Path(__file__).resolve().parents[2]; H = R / "research/loss30/px"; sys.path[:0] = [str(R / "research/loss30/agents/01_work"), str(R / "research/books25dec")]
from feat import feat
import px_extract as X
def prices(day, keys):
    keys = set(keys)
    for p in (R / f"research/books25dec/px/{day}.npz", H / f"{day}.npz"):
        if p.exists():
            with np.load(p) as z:                      # closed before it is replaced: Windows refuses otherwise (1 Jan 2027)
                k = [str(x) for x in z["keys"]]
                if keys <= set(k): return z["a"], k, int(z["base"])
            if p.parent == H: keys |= set(k) - {"NIFTY|SPOT"}      # keep what another count already needed
    if not X.parts(day): return None
    (H / "px").mkdir(parents=True, exist_ok=True); X.H = str(H).replace("\\", "/") + "/"; X.day_((day, sorted(keys)))
    (H / "px" / f"{day}.npz").replace(H / f"{day}.npz")
    with np.load(H / f"{day}.npz") as z: return z["a"], [str(x) for x in z["keys"]], int(z["base"])
def rows(a, z):
    for p in sorted((R / "data/paper").glob("20??-??-??.json")):
        if not a <= p.stem <= z: continue
        b = json.loads(p.read_bytes()); T = [t for t in (b.get("books", b).get("apex_edge") or {}).get("trades", []) if t.get("t_out") and not t.get("adjustment")]
        if not T: continue
        P = prices(p.stem, {t["key"] for t in T})
        if P is None: print(p.stem, "has no recorded prices, left out"); continue
        A, K, base = P; sp = A[K.index("NIFTY|SPOT"), 900:, 0]
        for t in T:
            k = K.index(t["key"]); i, j = int(t["t_in"]) - base, int(t["t_out"]) - base; cost = (A[k, j, 1] / A[k, i, 3] - 1) * 100 - .30
            s = int(t.get("trigger_t") or t["t_in"]) - base - 900; pull = "PULLBACK" in (t.get("ep_type") or ""); lv = np.nan
            if pull and t.get("dte_in", 1) > 0 and s > 120: lv = feat(sp, s, A[k, 900:, 0])["dear_lvl"]
            q = (t.get("signal_trig") or {}).get("z"); yield p.stem, t["time_in"], float(cost), float(lv), np.nan if q is None else q
def main(a="2026-12-28", z="9999"):
    T = [r for r in rows(a, z) if r[2] == r[2]]; print(f"Pullback trades with prices: {len(T)}, lost {sum(r[2] <= 0 for r in T)}")
    for name, f in (("B dearer than when Nifty was last here", lambda r: r[3] > 0), ("A falling knife", lambda r: r[4] < -1.5)):
        n = 0; ref = []; kept = []
        for r in T:
            if len(ref) == 30: break
            (ref if f(r) else kept).append(r[2])
        print(f"{name}: {len(ref)} of 30 counted, {sum(x <= 0 for x in ref)} lost, {sum(x > 0 for x in ref)} won")
        if not ref or not kept: print("   nothing to judge yet"); continue
        m, o = np.mean(ref), np.mean(kept); w = np.mean(sorted(ref)[1:]) if len(ref) > 1 else np.nan
        print(f"   refused {m:+.2f} % a trade, kept {o:+.2f}; refused without its worst {w:+.2f}")
        print("   " + ("NOT SETTLED YET: do not decide on this" if len(ref) < 30 else "PASS" if m < -1 and m <= o - 4 and w < o else "FAIL: drop it"))
if __name__ == "__main__": main(*sys.argv[1:3])
