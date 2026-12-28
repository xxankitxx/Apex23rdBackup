"""How far is the rebuilt index from the true one, second by second? Chosen on this error alone, never on profit."""
import sys, json; sys.argv = ["sim.py"]
import sim; from sim import *
from apex import fastlab as FL
def anchored(fs, sb, lag=0):
    """the future's shape, tied to the index's own open and close of every minute, then held inside its high and low"""
    f = np.r_[np.full(lag, fs[0]), fs[:len(fs) - lag]] if lag else fs
    F = f[:NB * 60].reshape(NB, 60); w = np.arange(60) / 59.0
    p = F + (sb[0] - F[:, 0])[:, None] * (1 - w) + (sb[3] - F[:, -1])[:, None] * w
    p = np.clip(p, sb[2][:, None], sb[1][:, None]); r = np.arange(NB); a, b = p.argmax(1), p.argmin(1)
    p[r, a] = sb[1]; p[r, b] = sb[2]
    return np.r_[p.ravel(), p[-1, -1]]
if __name__ == "__main__":
    E = {}
    for d in sorted(json.loads(l)["day"] for l in open(os.path.join(OUT, "rec.jsonl"))):
        sp = ff(np.load(os.path.join(ROOT, "research", "reprice7dec", "out", f"spot_{d}.npz"))["spot"]); sp[~np.isfinite(sp)] = sp[np.isfinite(sp)][0]
        q = sp[:NB * 60].reshape(NB, 60); sb = np.stack([q[:, 0], q.max(1), q.min(1), q[:, -1]])
        fs = ff(np.load(os.path.join(FL.CACHE, d + ".npz"))["fmid"].astype(float)); fs[~np.isfinite(fs)] = fs[np.isfinite(fs)][0]
        G = [i for i in range(1800, 20700, 600) if vmin30(sp, i)]
        if len(G) < 32: print(d, "index frozen for part of the day", 32 - len(G))
        for n, x in [("first rebuild (smoothed gap)", spot_from_fut(fs, sb))] + [(f"anchored, future {k} s later", anchored(fs, sb, k)) for k in (0, 1, 2, 3)]:
            e = x[600:20700] - sp[600:20700]; v = [abs(vmin30(x, i) / vmin30(sp, i) - 1) for i in G]
            E.setdefault(n, []).append((np.sqrt(np.mean(e * e)), np.percentile(abs(e), 95), 100 * np.mean(v), 100 * (np.mean([vmin30(x, i) for i in G]) / np.mean([vmin30(sp, i) for i in G]) - 1)))
    print("typical error (points), 95 % of seconds within, error of the movement reading %, its bias %")
    for n, x in E.items(): print(f"{n:32s}", np.round(np.mean(x, 0), 2))
