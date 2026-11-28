"""skeptic tests of F3 (gen_hmm_switch60) on one split, the frozen current snapshot, both day types, one pass:
  idea         the generator as is (must equal the arena.evaluate trades)
  delay30/120  every signal 30 s / 120 s later
  flip         same seconds, opposite side
  null_<s>     the idea's EXECUTED trade count and sides per day, entry seconds uniform in the idea's active hours
               (its signals can fire at 60m+59, m = 20..344 -> seconds 1259..20699, capped at the day type's t1),
               5 fixed seeds, rejection sampling (up to 80 draws) so the count matches
  tnull_<s>    as null, but the seconds drawn from the idea's own pooled entry seconds for the split and day type plus a
               uniform +-300 s jitter (takes away any time-of-day edge the uniform null hands the idea)
  fade_all / follow_all   the same three stretch rules with the HMM gate removed (always fade / always follow)
usage: py -3.13 s60_tests.py <split>"""
import os, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import s60_common as S
sp = sys.argv[1]
cut, ok = S.freeze("cur")
sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\agents\regime")
import numpy as np, pandas as pd
import arena
import regime_lib as RL
gen = arena.load_gen(S.GEN)
PARTS = [(10, 0.2, 0.3, 9.0, ("normal",)), (10, 0.2, 0.3, 0.7, ("expiry",)), (60, 0.5, 0.3, 0.7, ("normal", "expiry"))]
fade_all = RL.make([(W, z, 1.01, 9.0, ty) for W, z, lo, hi, ty in PARTS])
follow_all = RL.make([(W, z, -1.0, -0.5, ty) for W, z, lo, hi, ty in PARTS])
SEEDS = [11, 23, 37, 41, 53]
LO, HI = 60 * 20 + 59, 60 * 344 + 59
EV = pd.read_parquet(os.path.join(S.V, "s60_ev_cur_found_judged_window.parquet"))
EV["typ"] = np.where(EV.dte == 0, "expiry", "normal")
POOL = {(a, b): g.i_in.to_numpy() - 1 for (a, b), g in EV.groupby(["split", "typ"])}

out = {}
def add(v, ts):
    for t in ts:
        t["split"] = sp
    out.setdefault(v, []).extend(ts)


def matched(ctx, sides, rng, draw, tries=80):
    n = len(sides); best = []
    for _ in range(tries):
        ts = draw(n)
        sd = rng.permutation(np.array(sides))
        got = arena.run_day(ctx, [(int(a), str(b), "null") for a, b in sorted(zip(ts, sd))])
        if len(got) > len(best):
            best = got
        if len(got) == n:
            break
    return best


t0 = time.time(); need = 0; miss = {}
nsig = 0
for d in arena.sessions(sp):
    typ = "expiry" if arena.is_expiry(d) else "normal"
    if typ == "expiry" and not arena.has_wx(d):
        continue
    ctx = arena.context(d)
    if ctx is None:
        continue
    sig = gen(ctx) or []
    nsig += len(sig)
    assert all(int(s[0]) % 60 == 59 for s in sig)
    idea = arena.run_day(ctx, sig)
    add("idea", idea)
    for dl in (30, 120):
        add(f"delay{dl}", arena.run_day(ctx, [(int(s[0]) + dl, s[1], s[2]) for s in sig]))
    add("flip", arena.run_day(ctx, [(int(s[0]), "PE" if s[1] == "CE" else "CE", s[2]) for s in sig]))
    add("fade_all", arena.run_day(ctx, fade_all(ctx) or []))
    add("follow_all", arena.run_day(ctx, follow_all(ctx) or []))
    if idea:
        sides = [t["side"] for t in idea]
        hi = min(HI, arena.EXP["t1"] if ctx["D"]["dte0"] else arena.NORM["t1"])
        need += len(idea)
        pool = POOL.get((sp, typ))
        for s in SEEDS:
            rng = np.random.default_rng(s * 100003 + int(d.replace("-", "")))
            got = matched(ctx, sides, rng, lambda n: rng.integers(LO, hi + 1, size=n))
            miss[f"null_{s}"] = miss.get(f"null_{s}", 0) + len(idea) - len(got)
            add(f"null_{s}", got)
            if pool is not None and len(pool):
                rng2 = np.random.default_rng(s * 7919 + int(d.replace("-", "")))
                got = matched(ctx, sides, rng2, lambda n: np.clip(rng2.choice(pool, size=n) + rng2.integers(-300, 301, size=n), LO, hi))
                miss[f"tnull_{s}"] = miss.get(f"tnull_{s}", 0) + len(idea) - len(got)
                add(f"tnull_{s}", got)
print(sp, "signals", nsig, "idea trades", need, "missed per null", miss, f"{time.time() - t0:.0f}s", flush=True)
for v, ts in out.items():
    pd.DataFrame(ts).to_parquet(os.path.join(S.V, f"s60_t_{sp}_{v}.parquet"))
print("saved", len(out), "variants", f"{time.time() - t0:.0f}s")
