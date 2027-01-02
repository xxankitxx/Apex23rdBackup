"""Nightly count of the two Pullback checks of docs/193. Reads saved records and recorded prices only; changes nothing. Run after the close.
    py -3.13 research/loss30/count_checks.py [first day] [last day]      default: from 2026-12-28
B  DEARER   : on an ordinary (not expiry) day, a pullback buy whose option price at the signal is above its price when Nifty last crossed this level on the way out.
A  KNIFE    : a Pullback buy (any day) with the futures push against it: signal_trig.z under -1.5.
Mark, fixed 25 Dec 2026, at exactly 30 refused trades: they average below -1 %, at least 4 points worse than the kept trades, and are still worse without the refused trade that lost most.
Results are after spread and charges, from the recorded bid and ask at the buying and selling second."""
import json, os, sys, tempfile, numpy as np
from pathlib import Path
R = Path(__file__).resolve().parents[2]
DATA = Path(os.environ.get("APEX_DATA") or R / "data").resolve()
H = (R / "research/loss30/px") if DATA == R / "data" else DATA / "research/loss30/px"
sys.path[:0] = [str(R / "research/loss30/agents/01_work"), str(R / "research/books25dec")]
from feat import feat
import px_extract as X
def prices(day, keys, *, observed_only=False):
    """Default: legacy carried prices. Opt in to fields seen in the exact second.

    The old packet age alone cannot prove that a particular side was quoted.
    Never substitute another data directory's cache or tape.
    """
    keys = set(keys)
    target = H / f"{day}.npz"
    def read(p):
        with np.load(p) as z:
            if not {"keys", "a", "base"}.issubset(z.files):
                return None
            k = [str(x) for x in z["keys"]]
            if p == target:
                keys.update(set(k) - {"NIFTY|SPOT"})
            if not keys <= set(k) or (observed_only and "observed" not in z):
                return None
            values = z["a"]
            if observed_only:
                mask = z["observed"]
                if (mask.shape != values.shape or mask.dtype != bool
                        or not np.issubdtype(values.dtype, np.floating)):
                    return None
                values[~mask] = np.nan
            return values, k, int(z["base"])
    paths = [target]
    if DATA == R / "data":
        paths.insert(0, R / f"research/books25dec/px/{day}.npz")
    for p in paths:
        if p.exists() and (result := read(p)) is not None:
            return result
    if not X.parts(day): return None
    H.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=H) as work:
        (Path(work) / "px").mkdir()
        old = X.H
        try:
            X.H = Path(work).as_posix() + "/"
            X.day_((day, sorted(keys)))
        finally:
            X.H = old
        (Path(work) / "px" / target.name).replace(target)
    return read(target)
def rows(a, z):
    for p in sorted((DATA / "paper").glob("20??-??-??.json")):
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
