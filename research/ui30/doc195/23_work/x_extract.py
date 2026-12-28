# one pass over the archive: windows round each contact of 195E, and the +/-10 % and +/-5 % outcome of each spaced purchase
from lib23 import *
import itertools
from collections import defaultdict, Counter
a, b = int(sys.argv[1]), int(sys.argv[2])
t00 = time.time()
con = defaultdict(list)
for n, r in enumerate(read(DOCS / "195E_FROZEN_OPTION_LEVEL_CONTACTS_25DEC.csv")):
    if r["contact_s"] != "" and r["outcome"] in ("held", "broke", "unresolved"):
        r["n"] = n; con[r["session"]].append(r)
cols = "session book row rr expiry key t_in qty support support_label resistance resistance_label levels_px".split()
buy = defaultdict(lambda: defaultdict(list))
extra = {}
for r in read(W / "x_slim.csv"):
    buy[r["session"]][r["key"]].append(r); extra[(r["session"], r["book"], r["row"])] = (r["sup_unique"], r["res_unique"])
print("read", round(time.time() - t00, 1), "s", flush=True)

def amounts(p, q, day, isbuy):
    v = p * q
    return 1.18 * (20 * math.ceil(q / (3510 if day < "2026-11-02" else 1755)) + v * .0003563) + v * (.00003 if isbuy else .0015)

ids, win, meta, out, stat = [], [], [], [], Counter()
for path in sorted(PX.glob("20*.npz"))[a:b]:
    day = path.stem
    if day not in con and day not in buy: continue
    with np.load(path, allow_pickle=False) as z:
        names = list(map(str, z["keys"])); A = z["a"]; age = z["age"]; base = int(z["base"])
    ix = {k: j for j, k in enumerate(names)}
    N = A.shape[1]
    for r in con[day]:
        j = ix[r["key"]]; c = int(float(r["level_epoch"])) - base + int(r["contact_s"])
        s0, s1 = c - 60, c + 181
        w = np.full((241, 6), np.nan, np.float32)
        lo, hi = max(0, s0), min(N, s1)
        q = np.round(A[j, lo:hi].astype(float), 2); ag = age[j, lo:hi]
        l_, b_, bq, a_, aq = q.T
        ok = (ag == 0) & (b_ > 0) & (a_ >= b_) & (bq > 0) & (aq > 0) & (a_ <= b_ * 1.05) & np.isfinite(b_ + bq + a_ + aq)
        w[lo - s0:hi - s0, :5] = q; w[lo - s0:hi - s0, 5] = ok
        ids.append(r["n"]); win.append(w)
    for key, lst in buy[day].items():
        if key not in ix: continue
        j = ix[key]
        q = np.round(A[j].astype(float), 2); l_, b_, bq, a_, aq = q.T
        ok = (age[j] == 0) & (b_ > 0) & (a_ >= b_) & (bq > 0) & (aq > 0) & (a_ <= b_ * 1.05) & np.isfinite(b_ + bq + a_ + aq)
        T = np.where(ok)[0]; mid = (a_ + b_) / 2; last = -1e10
        for r in sorted(lst, key=lambda x: (float(x["t_in"]), x["book"])):
            t = float(r["t_in"])
            if t - last < 180: continue
            last = t; stat["spaced"] += 1
            i = int(t) - base
            l0, l1 = T.searchsorted([i - 60, i]); h = T[l0:l1]
            if len(h) < 25 or i - h[-1] > 3 or h[0] > i - 50: stat["thin"] += 1; continue
            m = mid[h[-1]]
            if abs(m / float(r["levels_px"]) - 1) > .03: stat["price"] += 1; continue
            stat["eligible"] += 1
            f = T[T.searchsorted(i + 1):]
            if not len(f) or f[0] > i + 5: stat["no quote after"] += 1; continue
            k = f[0]; p0 = a_[k]; qty = int(float(r["qty"])); val = p0 * qty; feeb = amounts(p0, qty, day, True)
            res = {}
            for name, lim, hz in (("m10", .10, 1800), ("m5", .05, 600)):
                if base + k + hz > base + 23340:            # full time must fit before 15:29:00
                    res[name] = "late"; continue
                x = f[(f > k) & (f <= k + hz)]
                if not len(x): res[name] = "hole"; continue
                bb = b_[x]; vs = bb * qty
                net = (bb - p0) * qty - feeb - (1.18 * (20 * math.ceil(qty / (3510 if day < "2026-11-02" else 1755)) + vs * .0003563) + vs * .0015)
                hit = np.flatnonzero((net >= lim * val) | (net <= -lim * val))
                end = hit[0] if len(hit) else len(x) - 1
                holes = np.flatnonzero(np.diff(np.r_[k, x[:end + 1]]) > 60)
                if len(holes): res[name] = "hole"
                elif len(hit): res[name] = "up" if net[hit[0]] > 0 else "down"
                elif k + hz - x[-1] > 60: res[name] = "hole"
                else: res[name] = "neither"
                res[name + "_s"] = int(x[end] - k)
                res[name + "_net"] = round(float(net[end] / val * 100), 4)
            hm = mid[h]; dt = np.diff(h); dm = np.diff(hm)
            step = math.sqrt((dm ** 2).sum() / dt.sum()) if len(h) > 1 else 0.
            su, ru = extra[(day, r["book"], r["row"])]
            out.append(dict(session=day, key=key, t_in=r["t_in"], book=r["book"], rr=r["rr"], expiry=r["expiry"], sec=i, ask=p0, bid=b_[k], mid=m, qty=qty,
                            spread=round((a_[k] - b_[k]) / mid[k] * 100, 5), move=round((m / hm[0] - 1) * 100, 5), rng=round((hm.max() - hm.min()) / m * 100, 5),
                            step=round(step / m * 100, 6), support=r["support"], sup=r["support_label"], resistance=r["resistance"], res=r["resistance_label"], nsup=su, nres=ru, **res))
print(stat, len(ids), "contacts", len(out), "purchases", round(time.time() - t00, 1), "s")
np.savez_compressed(W / f"x_con_{a:02d}.npz", ids=np.array(ids, int), w=np.array(win, np.float32) if win else np.zeros((0, 241, 6), np.float32))
if out:
    keys = []
    for o in out:
        for k in o:
            if k not in keys: keys.append(k)
    with open(W / f"x_buy_{a:02d}.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=keys); w.writeheader(); w.writerows(out)
