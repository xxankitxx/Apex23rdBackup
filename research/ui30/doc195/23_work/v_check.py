# separate plain check of part E: 90 random purchases, outcome worked out second by second without any array tricks; and of the days helper
from lib23 import *
import random
random.seed(7)
R = [r for a in ("00", "12", "30") for r in read(W / f"x_buy_{a}.csv")]
days = random.sample(sorted({r["session"] for r in R}), 6); bad = n = 0
def fee(v, q, buy, day):
    slices = -(-q // (3510 if day < "2026-11-02" else 1755)); return (20 * slices + 0.0003563 * v) * 1.18 + v * (0.00003 if buy else 0.0015)
for d in days:
    with np.load(PX / f"{d}.npz", allow_pickle=False) as z: A = z["a"]; age = z["age"]; names = list(map(str, z["keys"])); base = int(z["base"])
    for r in random.sample([r for r in R if r["session"] == d], 15):
        a, g = A[names.index(r["key"])], age[names.index(r["key"])]; i = int(float(r["t_in"])) - base; q = int(r["qty"]); buy = None; got = {}
        for name, lim, hz in (("m10", .10, 1800), ("m5", .05, 600)):
            res = None; buy = None; seen = None; t = i
            while True:
                t += 1
                if buy is None and t > i + 5: res = "none"; break
                if buy is not None and t > buy[0] + hz: res = "hole" if t - 1 - seen > 60 else "neither"; break
                if t >= a.shape[0]: res = "end"; break
                bid, bu, ask, au = (round(float(x), 2) for x in a[t][1:5])
                if g[t] != 0 or not (bid > 0 and ask >= bid and bu > 0 and au > 0 and ask <= bid * 1.05): continue
                if buy is None:
                    buy = (t, ask); seen = t
                    if base + t + hz > base + 23340: res = "late"; break
                    continue
                if t - seen > 60: res = "hole"; break
                seen = t; val = buy[1] * q; net = (bid - buy[1]) * q - fee(val, q, True, d) - fee(bid * q, q, False, d)
                if net >= lim * val: res = "up"; break
                if net <= -lim * val: res = "down"; break
            got[name] = res; n += 1
            if res != r[name]: bad += 1; print("differs", d, r["key"], r["t_in"], name, r[name], res)
print(n, "outcomes checked,", bad, "differ")
