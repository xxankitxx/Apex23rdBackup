"""s14: robustness of the three candidate admissions.
 1. the early sale's price: a 1 % worse price, the bid 3 s later (yielding guests).
 2. the filler's idle gate: thresholds 5 .. 60 min, yielding and holding (is 15 min a lucky number?).
 3. a random-gate test: keep the same NUMBER of guest trades per day at random; how often is the sum of their
    returns at least the gate's? (2,000 draws, yielding account, statistic = sum of guest trade %).
 4. the guest trades' own mean: bootstrap by DAY (resample days), share of resamples with a sum <= 0.
"""
import random
import sys
sys.path.insert(0, r"D:\ApexOptions\data\research\16nov\agents\a12_t28")
from common import lab, gate_for, row, is_expiry, sod
import ysim
import pandas as pd

pd.set_option("display.width", 320); pd.set_option("display.max_columns", 60); pd.set_option("display.max_rows", 500)
base = lab.account()
COLS = ["variant", "sum", "diff", "diff_xbest", "better", "worse", "p", "worst", "g_n", "g_days", "g_win", "g_sum", "g_mean", "g_cut", "g_days+", "g_days-", "d_last5"]


def idle_min(trig, taken):
    return (float(trig) - float(taken[-1]["t_out"])) / 60.0 if taken else (sod(trig) - 33300) / 60.0


PBN = lambda trig, t, w, taken, g: t.get("ep_type") == "SPOT-PULLBACK"                                   # noqa: E731
ALL = lambda trig, t, w, taken, g: True                                                                   # noqa: E731
FIL = lambda trig, t, w, taken, g: t.get("ep_type") == "SPOT-RETEST-FILL"                                # noqa: E731


def fil_idle(th):
    return lambda trig, t, w, taken, g: t.get("ep_type") == "SPOT-RETEST-FILL" and idle_min(trig, taken) >= th


print("=== 1. sensitivity of the early sale ===")
rows = []
for book, cond, nm in (("lvl_trail_re", ALL, "whole book"), ("t28_dur20", ALL, "whole book"), ("lvl_trail_re", PBN, "pullback"), ("t28_dur20", PBN, "pullback"),
                       ("t28_tt8", PBN, "pullback"), ("t28_fill", fil_idle(15), "filler idle>=15")):
    for hc, lag in ((0.0, 0), (1.0, 0), (0.0, 3), (2.0, 3)):
        res, info = ysim.run([book], cond=cond, base=base, haircut_pct=hc, lag_s=lag)
        r, _ = ysim.line(f"{book} | {nm} | sale -{hc:.0f} %, +{lag}s", res, base, info, n_perm=2000)
        rows.append(r)
print(pd.DataFrame(rows)[COLS].to_string(index=False))

print("\n=== 2. the filler's idle gate, by threshold ===")
rows = []
for th in (0, 5, 10, 15, 20, 30, 45, 60):
    res, info = ysim.run(["t28_fill"], cond=fil_idle(th), base=base)
    r, _ = ysim.line(f"yield | filler idle >= {th} min", res, base, info, n_perm=2000)
    rows.append({k: r[k] for k in COLS})
    ch = (lambda trig, t, w, taken, th=th: t.get("ep_type") == "SPOT-RETEST-FILL" and idle_min(trig, taken) >= th)
    resh = lab.account(members=lab.LIVE_POOL + ["t28_fill"], admit=gate_for(["t28_fill"], ch))
    rh, _ = row(f"hold  | filler idle >= {th} min", resh, base, ["t28_fill"], n_perm=2000)
    rows.append({"variant": rh["variant"], "sum": rh["sum"], "diff": rh["diff"], "diff_xbest": rh["diff_xbest"], "better": rh["better"], "worse": rh["worse"], "p": rh["p"],
                 "worst": rh["worst"], "g_n": rh["x_n"], "g_days": rh["x_days"], "g_win": rh["x_win"], "g_sum": rh["x_ret"], "d_last5": rh["d_last5"]})
print(pd.DataFrame(rows).to_string(index=False))

print("\n=== 3. random-gate test (same number of guest trades a day, chosen at random) ===")
B = lab.books_by_day()


def eligible(book, kind):
    """guest candidates that trigger while no c20 trade of today's account is open, by day."""
    out = {}
    for d in lab.DISCOVERY:
        c20 = [(float(t["trigger_t"]), float(t["t_out"])) for t in base[d]["trades"]]
        ev = []
        for t in (B[d].get(book) or {}).get("trades") or []:
            trig = float(t.get("trigger_t") if t.get("trigger_t") is not None else t["t_in"])
            if kind(t) and not any(a <= trig < b for a, b in c20):
                ev.append(t)
        out[d] = ev
    return out


def random_gate(book, kind, gate, n_draw=2000, seed=11):
    res, info = ysim.run([book], cond=lambda trig, t, w, taken, g: kind(t) and gate(trig, t, w, taken), base=base)
    r = pd.DataFrame(info["rows"])
    obs = float(r.ret.sum()) if len(r) else 0.0
    k = r.groupby("day").size().to_dict() if len(r) else {}
    el = eligible(book, kind)
    rnd = random.Random(seed)
    hits, sums = 0, []
    for _ in range(n_draw):
        keep = set()
        for d, ev in el.items():
            for t in rnd.sample(ev, min(k.get(d, 0), len(ev))):
                keep.add((d, round(float(t["t_in"]))))
        res2, info2 = ysim_light(book, keep)
        sums.append(info2)
        hits += info2 >= obs - 1e-9
    return obs, len(r), hits / n_draw, sum(sums) / len(sums)


def ysim_light(book, keep):
    """the yielding walk without the account simulator: the sum of guest trade % for a fixed set of allowed trades."""
    tot = 0.0
    for d in lab.DISCOVERY:
        c20 = sorted((float(t["trigger_t"]), float(t["t_out"])) for t in base[d]["trades"])
        held = -1.0
        for t in sorted((B[d].get(book) or {}).get("trades") or [], key=lambda x: float(x.get("trigger_t") or x["t_in"])):
            if (d, round(float(t["t_in"]))) not in keep:
                continue
            trig = float(t.get("trigger_t") if t.get("trigger_t") is not None else t["t_in"])
            if trig < held or any(a <= trig < b for a, b in c20) or any(trig < a <= float(t["t_in"]) for a, b in c20):
                continue
            nxt = [a for a, b in c20 if float(t["t_in"]) < a < float(t["t_out"])]
            if nxt:
                px, _how = ysim.bid_at(d, t, min(nxt))
                ret = 100.0 * ((px if px is not None else float(t["entry"])) / float(t["entry"]) - 1.0)
                held = min(nxt)
            else:
                ret = float(t["ret_pct"]); held = float(t["t_out"])
            tot += ret
    return None, tot


H11, H1330 = 11 * 3600, 13.5 * 3600
TESTS = [
    ("t28_fill filler | account idle >= 15 min", "t28_fill", lambda t: t.get("ep_type") == "SPOT-RETEST-FILL", lambda trig, t, w, taken: idle_min(trig, taken) >= 15),
    ("t28_fill filler | straddle not DECAYING", "t28_fill", lambda t: t.get("ep_type") == "SPOT-RETEST-FILL", lambda trig, t, w, taken: w["strad_state"] != "DECAYING"),
    ("t28_fill filler | er_day < 0.10", "t28_fill", lambda t: t.get("ep_type") == "SPOT-RETEST-FILL", lambda trig, t, w, taken: w["er_day"] < 0.10),
    ("lvl_trail_re pullback | 11:00-13:30", "lvl_trail_re", lambda t: t.get("ep_type") == "SPOT-PULLBACK", lambda trig, t, w, taken: H11 <= sod(trig) < H1330),
    ("lvl_trail_re pullback | not DIRECTIONAL", "lvl_trail_re", lambda t: t.get("ep_type") == "SPOT-PULLBACK", lambda trig, t, w, taken: w["regime"] != "DIRECTIONAL"),
    ("lvl_trail_re pullback | account idle >= 15 min", "lvl_trail_re", lambda t: t.get("ep_type") == "SPOT-PULLBACK", lambda trig, t, w, taken: idle_min(trig, taken) >= 15),
    ("lvl_trail_re expiry retest | 11:00-13:30", "lvl_trail_re", lambda t: is_expiry(t), lambda trig, t, w, taken: H11 <= sod(trig) < H1330),
    ("lvl_trail_re expiry retest | rv_ratio < 1", "lvl_trail_re", lambda t: is_expiry(t), lambda trig, t, w, taken: w["rv_ratio"] < 1.0),
]
for name, book, kind, gate in TESTS:
    obs, n, p, mean_rand = random_gate(book, kind, gate)
    print(f"{name:48s} gate: {n} guest trades, sum {obs:+.1f} %; random same-size gate: mean sum {mean_rand:+.1f} %, share >= the gate's {p:.3f}")

print("\n=== 4. the guest trades' own sum: bootstrap by day ===")
for book, cond, nm in (("lvl_trail_re", PBN, "pullback (normal days)"), ("t28_dur20", PBN, "pullback (normal days)"), ("t28_tt8", PBN, "pullback (normal days)"),
                       ("lvl_trail_re", lambda trig, t, w, taken, g: is_expiry(t), "expiry retest"), ("t28_fill", FIL, "filler, all"),
                       ("t28_fill", fil_idle(15), "filler, idle >= 15"), ("random_entry", lambda trig, t, w, taken, g: not is_expiry(t), "CONTROL random entry (normal days)")):
    res, info = ysim.run([book], cond=cond, base=base)
    r = pd.DataFrame(info["rows"])
    alld = [d for d in lab.DISCOVERY if (d in lab.EXPIRY) == ("expiry" in nm)] if "all" not in nm and "idle" not in nm and "CONTROL" not in nm else [d for d in lab.DISCOVERY if d not in lab.EXPIRY]
    byday = {d: float(r[r.day == d].ret.sum()) for d in alld}
    rnd = random.Random(5)
    vals = list(byday.values())
    neg = sum(1 for _ in range(10000) if sum(rnd.choice(vals) for _ in vals) <= 0)
    print(f"{book:14s} {nm:36s} {len(r):3d} guest trades, sum {r.ret.sum():+7.1f} %, days {len(vals)}: up {sum(v > 0 for v in vals)}, down {sum(v < 0 for v in vals)}, "
          f"flat {sum(v == 0 for v in vals)}; bootstrap share of sum <= 0: {neg / 10000:.3f}")
