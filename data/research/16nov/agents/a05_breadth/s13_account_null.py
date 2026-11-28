"""s13: is the best ACCOUNT gain of the scan (ep_n_cross < 8, +192 %) more than the best of a scan on noise?
1. fastsim is checked against lab.account (baseline and two vetoes).
2. Family-wise test at the account level: inside each day the photographs are dealt out again at random among the
   trigger seconds (every pool book that fired in a second keeps sharing one photograph; the joint structure of the
   555 conditions is kept; what is destroyed is only the link between a photograph and what happened next). The whole
   555-condition scan is repeated on each deal; the statistic is the largest account gain of any condition that
   refuses at least 8 baseline trades... (here: at least 8 trigger seconds) on at least 4 days.
3. Leave-one-day-out: the best condition is chosen on 12 days and applied to the 13th.

    py -3.13 -B s13_account_null.py check | null <seed> <n> | lodo | report"""
import json
import os
import sys
import time
sys.path.insert(0, r"D:\ApexOptions\data\research\16nov\agents\a05_breadth")
from common import book, lab
import conds as C
import fastsim as F
import numpy as np
import pandas as pd

HERE = r"D:\ApexOptions\data\research\16nov\agents\a05_breadth"
mode = sys.argv[1]
DAYS = lab.DISCOVERY

if mode == "report":
    best, cnt = [], []
    for f in sorted(os.listdir(HERE)):
        if f.startswith("s13_null_") and f.endswith(".json"):
            j = json.load(open(os.path.join(HERE, f), encoding="utf-8"))
            best += j["best"]
            cnt += j["n_pos"]
            obs = j["obs"]
    best, cnt = np.array(best), np.array(cnt)
    print(f"{len(best)} random deals of the photographs")
    print(f"real scan: best account gain {obs['best']:+.1f} ({obs['best_cond']}); conditions with account sum up and better on more days "
          f"than worse: {obs['n_pos']} of {obs['n_conds']}")
    print(f"random deals: best account gain median {np.median(best):+.1f}, 5 % / 95 % {np.quantile(best, .05):+.1f} / {np.quantile(best, .95):+.1f}; "
          f"share of deals whose best is at least the real best: {(best >= obs['best']).mean():.3f}")
    print(f"random deals: number of 'account up and better on more days' conditions: median {np.median(cnt):.0f}, "
          f"5 % / 95 % {np.quantile(cnt, .05):.0f} / {np.quantile(cnt, .95):.0f}; share of deals with at least as many as real: "
          f"{(cnt >= obs['n_pos']).mean():.3f}")
    sys.exit(0)

rows_by_day = F.build()
pool = C.pool_trades()
c = book("c20_9y")
key_to_pool = {k: i for i, k in enumerate(pool.akey)}
day_rows_idx = {d: np.array([key_to_pool[k] for k in F.keys(rows_by_day[d])]) for d in DAYS}      # day rows -> pool row index
base = {d: F.day_pct(rows_by_day[d], np.zeros(len(rows_by_day[d]), bool)) for d in DAYS}
base_pct = np.array([base[d][0] for d in DAYS])

all_conds = C.quantile_conds(c) + C.natural_conds(C.NATURAL) + [(a,) for a in C.NATURAL2]
PM = np.array([C.mask(pool, cond) for cond in all_conds], bool)       # conditions x pool rows
names = [C.name(cond) for cond in all_conds]


def acct(pm_row):
    """per-day account % with pool rows flagged in pm_row refused."""
    return np.array([F.day_pct(rows_by_day[d], pm_row[day_rows_idx[d]])[0] for d in DAYS])


if mode == "check":
    ref = lab.account()
    print("fastsim baseline == lab.account:", all(abs(base[d][0] - ref[d]["ret_day_pct"]) < 1e-6 for d in DAYS), round(base_pct.sum(), 1))
    for cond in ((("ep_n_cross", "<", 8),), (("breadth900_dir", "<", 0.5), ("hw_at_ext30", "<", 0.05)), (("fn300", "<", 0.0),)):
        m = C.mask(pool, cond)
        a = acct(m)
        r = C.account_with(pool, m)
        print(C.name(cond), "| fastsim", round(a.sum(), 1), "| lab.account", round(sum(r[d]["ret_day_pct"] for d in DAYS), 1),
              "| equal every day:", all(abs(a[i] - r[d]["ret_day_pct"]) < 1e-6 for i, d in enumerate(DAYS)))
    sys.exit(0)

# trigger-second groups inside each day: all pool rows of one trigger second share one photograph
pool["trig100"] = [k[1] for k in pool.akey]
grp_of_row = np.empty(len(pool), int)
groups_by_day, first_row = {}, []
g = 0
for d in DAYS:
    sub = pool[pool.day == d]
    gs = []
    for _trig, ix in sub.groupby("trig100").groups.items():
        ix = list(ix)
        grp_of_row[ix] = g
        # the photograph of the group = that of its first pool book in pool order
        first_row.append(min(ix, key=lambda i: lab.LIVE_POOL.index(pool.book[i])))
        gs.append(g)
        g += 1
    groups_by_day[d] = np.array(gs)
first_row = np.array(first_row)
G = g
GM = PM[:, first_row]                                                 # conditions x groups
grp_day = np.empty(G, object)
for d, gs in groups_by_day.items():
    grp_day[gs] = d


def scan(gm):
    """for a conditions x groups matrix: account gain, days better, days worse, groups refused, days with a refusal."""
    out = np.zeros((gm.shape[0], 3))
    for i in range(gm.shape[0]):
        a = acct(gm[i][grp_of_row])
        diff = a - base_pct
        out[i] = (diff.sum(), (diff > 1e-9).sum(), (diff < -1e-9).sum())
    return out


size_ok = (GM.sum(1) >= 8) & np.array([len(set(grp_day[m])) >= 4 for m in GM])

if mode == "null":
    seed, n = int(sys.argv[2]), int(sys.argv[3])
    t0 = time.time()
    o = scan(GM)
    pos = size_ok & (o[:, 0] > 0) & (o[:, 1] > o[:, 2])
    ib = int(np.where(size_ok, o[:, 0], -1e9).argmax())
    obs = {"best": float(o[ib, 0]), "best_cond": names[ib], "n_pos": int(pos.sum()), "n_conds": int(size_ok.sum())}
    print("real scan (photograph of the trigger second, group level):", obs, "| one scan takes", round(time.time() - t0, 1), "s", flush=True)
    rng = np.random.default_rng(seed)
    best, n_pos = [], []
    for k in range(n):
        perm = np.arange(G)
        for d, gs in groups_by_day.items():
            perm[gs] = rng.permutation(gs)
        gm = GM[:, perm]
        o = scan(gm)
        ok = (gm.sum(1) >= 8)                                           # the count per day is unchanged by the deal
        best.append(float(np.where(size_ok, o[:, 0], -1e9).max()))
        n_pos.append(int((size_ok & (o[:, 0] > 0) & (o[:, 1] > o[:, 2])).sum()))
        if time.time() - t0 > 150:
            break
    with open(os.path.join(HERE, f"s13_null_{seed:03d}.json"), "w", encoding="utf-8") as fh:
        json.dump({"obs": obs, "best": best, "n_pos": n_pos}, fh)
    print(f"{len(best)} deals in {round(time.time() - t0, 1)} s; best gains: {np.round(best, 0).tolist()}")
    sys.exit(0)

if mode == "lodo":
    # per-day account effect of every condition (row-level masks, the real photographs)
    D = np.zeros((len(all_conds), len(DAYS)))
    for i in range(len(all_conds)):
        D[i] = acct(PM[i]) - base_pct
    # refused baseline-account trades per condition and day are approximated by refused trigger seconds
    rows = []
    for j, d in enumerate(DAYS):
        others = [x for x in range(len(DAYS)) if x != j]
        gain = D[:, others].sum(1)
        better = (D[:, others] > 1e-9).sum(1)
        worse = (D[:, others] < -1e-9).sum(1)
        gm_o = GM[:, grp_day != d]
        n_o = gm_o.sum(1)
        days_o = np.array([len(set(grp_day[grp_day != d][m])) for m in gm_o])
        ok = (n_o >= 8) & (days_o >= 4) & (gain > 0) & (better > worse)
        if not ok.any():
            rows.append({"held_out": d, "eligible": 0, "pick": None, "gain_on_12": None, "effect_on_held_out": 0.0})
            continue
        i = int(np.where(ok, gain, -1e9).argmax())
        rows.append({"held_out": d, "eligible": int(ok.sum()), "pick": names[i], "gain_on_12": round(float(gain[i]), 1),
                     "effect_on_held_out": round(float(D[i, j]), 1), "all_eligible_mean_effect": round(float(D[ok, j].mean()), 1)})
    out = pd.DataFrame(rows)
    pd.set_option("display.width", 250)
    pd.set_option("display.max_colwidth", 60)
    print(out.to_string())
    v = out.effect_on_held_out
    print(f"\nleave-one-day-out: the best-on-12-days veto, applied to the held-out day: sum {v.sum():+.1f} % over 13 days; "
          f"better on {(v > 1e-9).sum()}, worse on {(v < -1e-9).sum()}, unchanged on {(v.abs() <= 1e-9).sum()}")
    print(f"mean effect of ALL eligible vetoes on the held-out day, summed over days: {out.all_eligible_mean_effect.fillna(0).sum():+.1f}")
    out.to_csv(os.path.join(HERE, "s13_lodo.csv"), index=False)
