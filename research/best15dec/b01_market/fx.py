"""Where the market is at the signal second, read only from the future's tape up to that second."""
import sys; sys.path.insert(0, r"D:\ApexOptions\research\best15dec")
import akit as AK, numpy as np
_C = {}
def _day(day):
    if day not in _C:
        f = AK.tape(day); a = np.asarray(f["fmid"], float).copy()
        # forward-fill gaps (uses only earlier seconds)
        idx = np.where(np.isfinite(a), np.arange(len(a)), 0); np.maximum.accumulate(idx, out=idx); a = a[idx]
        ok = np.isfinite(a); first = int(np.argmax(ok)) if ok.any() else 0; a[:first] = a[first]
        _C[day] = (float(f["t_open"]), a, np.maximum.accumulate(a), np.minimum.accumulate(a), np.cumsum(a))
    return _C[day]
def feats(day, when, side):
    t0, a, hi, lo, cs = _day(day); i = int(min(max(float(when) - t0, 0), len(a) - 1)); s = 1.0 if side == "CE" else -1.0
    p = a[i]; H = hi[i]; L = lo[i]; rng = max(H - L, 1e-9); o = a[0]; avg = cs[i] / (i + 1)
    F = {"mins": i / 60.0, "rng": H - L, "rng_pct": 100 * (H - L) / o}
    pos = (p - L) / rng; F["pos"] = pos if s > 0 else 1 - pos          # 1 = at the day's extreme in the trade's direction
    F["d_ext"] = (H - p) if s > 0 else (p - L)                         # points still short of the day's extreme on the trade's side
    F["d_opp"] = (p - L) if s > 0 else (H - p)                         # points already away from the opposite extreme
    F["open"] = s * (p - o); F["avg"] = s * (p - avg)
    for m in (1, 3, 5, 10, 15, 30, 60):
        j = max(i - 60 * m, 0); F[f"mv{m}"] = s * (p - a[j])
    for m in (5, 15, 30):
        j = max(i - 60 * m, 0); w = a[j:i + 1]; h, l = w.max(), w.min()
        F[f"r{m}"] = h - l; F[f"r{m}_share"] = (h - l) / rng
        F[f"pb{m}"] = (h - p) if s > 0 else (p - l)                    # points pulled back from the window's extreme on the trade's side (0 = chasing)
        F[f"wpos{m}"] = ((p - l) / max(h - l, 1e-9)) if s > 0 else ((h - p) / max(h - l, 1e-9))
    F["speed5_15"] = F["mv5"] - F["mv15"] / 3.0                        # last 5 min faster (+) or slower (-) than the 15-min pace
    F["newext"] = 1.0 if F["d_ext"] <= 2.0 else 0.0
    # seconds since the day's extreme on the trade's side was last set
    ext = hi if s > 0 else lo; k = i
    v = ext[i]; k = int(np.searchsorted(ext[:i + 1], v) if s > 0 else np.searchsorted(-ext[:i + 1], -v)); F["ext_age"] = (i - k) / 60.0
    opp = lo if s > 0 else hi; v = opp[i]; k = int(np.searchsorted(-opp[:i + 1], -v) if s > 0 else np.searchsorted(opp[:i + 1], v)); F["opp_age"] = (i - k) / 60.0
    return F
