"""Coin toss for finalist 1: the same exit (from minute 5, sold at 3 %+) on 20 alpha trades drawn at random from those entered BEFORE 14:00
(the rule itself touches the 20 entered from 14:00), 40 draws; and the same exit hour by hour."""
from lib import *
import random
A = AK.alpha(); pool = [(d, x["src"], round(float(x["t_in"]))) for d in AK.K.DAYS for x in A["by"][d] if hr(x) < 14]
n_late = sum(1 for d in AK.K.DAYS for x in A["by"][d] if hr(x) >= 14); print("trades from 14:00:", n_late, "pool", len(pool))
rnd = random.Random(1504); res = []
for i in range(40):
    S = set(rnd.sample(pool, n_late)); c = lambda d, b, t, S=S: (d, b, round(float(t["t_in"]))) in S
    by, ref = AK.run(xform=exit_x(c, "tpd", 3, M=5)); o = AK.score(by, ref); res.append((o["lost_change"], o["x"], o["passes"], o["passes_strict"]))
hours = []
for h in (9, 10, 11, 12, 13, 14):
    c = lambda d, b, t, h=h: int(hr(t)) == h
    by, ref = AK.run(xform=exit_x(c, "tpd", 3, M=5)); o = AK.score(by, ref); hours.append(brief(f"hour{h}", o)); print(AK.line(f"same exit, entries in hour {h}", o))
out = dict(draws=res, n_pass=sum(r[2] for r in res), n_strict=sum(r[3] for r in res), n_as_good=sum(1 for r in res if r[0] <= -4 and r[1] >= 1.742),
           median_x=sorted(r[1] for r in res)[20], median_lost_change=sorted(r[0] for r in res)[20], hours=hours)
print({k: v for k, v in out.items() if k not in ("draws", "hours")}); print(sorted(res)[:12])
json.dump(out, open(os.path.join(HERE, "f1_coin.json"), "w"), indent=1)
