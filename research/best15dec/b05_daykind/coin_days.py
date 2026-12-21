"""day-level coin toss for the quiet-start rule: Breakout barred after 09:45 on 23 days picked at random (the rule bars it on its 23 quiet-start days)."""
from h import *
import random
seed = int(os.environ.get("SEED", "1")); draws = int(os.environ.get("DRAWS", "22")); rnd = random.Random(seed); res = []
for i in range(draws):
    pick = set(rnd.sample(list(AK.K.DAYS), 23))
    def rule(day, trig, m, t, closed, ctx):
        if m["book"] != "noise_brk" or day not in pick: return None
        return "coin day" if trig - dk.F(day)[1] >= 1800 else None
    by, ref = AK.run(extra=rule); o = AK.score(by, ref); res.append((o["x"], o["all36"]["lost"], o["passes"], o["passes_strict"]))
xs = sorted(x for x, _, _, _ in res)
out = {"rule": "b05_quiet_start, random 23 days", "seed": seed, "draws": draws, "pass": sum(p for _, _, p, _ in res), "strict": sum(s for _, _, _, s in res), "as_good_money": sum(x >= 2.234 for x in xs),
       "as_good_both": sum(x >= 2.234 and l <= 73 for x, l, _, _ in res), "median_x": xs[len(xs) // 2], "best_x": xs[-1], "worst_x": xs[0], "median_lost": sorted(l for _, l, _, _ in res)[len(res) // 2]}
print(json.dumps(out)); open(os.path.join(HERE, "coin.jsonl"), "a").write(json.dumps(out) + "\n")
