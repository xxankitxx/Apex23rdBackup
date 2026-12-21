"""coin toss: refuse the same number of trades at random among the same book's alpha trades; how often does chance do as well?"""
from h import *
import random, sys
def coin(name, books, n_ref, target_x, target_lost, draws=40, seed=7, side=None):
    A = AK.alpha(); pool = [(r["day"], round(float(r["t_in"]))) for r in A["sc"]["ledger"] if (books is None or r["book"] in books or AK.fam(r["book"]) in books) and (side is None or r["side"] == side)]
    rnd = random.Random(seed); res = []
    for i in range(draws):
        pick = set(rnd.sample(pool, n_ref))
        def rule(day, trig, m, t, closed, ctx):
            b = m["book"]
            if books is not None and b not in books and AK.fam(b) not in books: return None
            if side and t["rr"] != side: return None
            return "coin" if (day, round(float(t["t_in"]))) in pick else None
        by, ref = AK.run(extra=rule); o = AK.score(by, ref); res.append((o["x"], o["all36"]["lost"], o["passes"], o["passes_strict"]))
    xs = sorted(x for x, _, _, _ in res)
    out = {"rule": name, "seed": seed, "pool": len(pool), "refused_each": n_ref, "draws": draws, "pass": sum(p for _, _, p, _ in res), "strict": sum(s for _, _, _, s in res),
           "as_good_money": sum(x >= target_x for x, _, _, _ in res), "as_good_both": sum(x >= target_x and l <= target_lost for x, l, _, _ in res),
           "median_x": xs[len(xs) // 2], "best_x": xs[-1], "worst_x": xs[0], "median_lost": sorted(l for _, l, _, _ in res)[len(res) // 2]}
    print(json.dumps(out)); open(os.path.join(HERE, "coin.jsonl"), "a").write(json.dumps(out) + "\n"); return out


if __name__ == "__main__":
    J = {"q": ("b05_quiet_start", ["noise_brk"], 19, 2.234, 73, None), "qp": ("b05_quiet_start_no_puts", ["noise_brk"], 30, 3.086, 68, None), "np": ("b05_breakout_no_puts", ["noise_brk"], 16, 2.072, 72, None),
         "f": ("b05_flat30_no_puts", None, 21, 2.456, 71, "PE"), "y": ("b05_breakout_not_against_yesterday", ["noise_brk"], 25, 1.778, 70, None), "qm": ("b05_quiet_start_with_m45", ["noise_brk"], 23, 2.649, 71, None)}
    n, b, k, x, l, sd = J[os.environ["JOB"]]; coin(n, b, k, x, l, draws=int(os.environ.get("DRAWS", "20")), seed=int(os.environ.get("SEED", "7")), side=sd)
