import dk, json, numpy as np
from dk import AK
A = AK.alpha(); led = A["sc"]["ledger"]; print(A["sc"]["day_by_day"][0])
rows = []
for r in led:
    s = dk.at(r["day"], r["t_in"] - 1); s.update(day=r["day"], book=r["book"], side=r["side"], ret=r["ret_pct"], tod=AK.tod(r["t_in"]), fam=AK.fam(r["book"]))
    rows.append(s)
json.dump(rows, open("alpha_trades_readings.json", "w"), indent=0, default=str)
import collections
c = collections.Counter((r["book"]) for r in rows); print(c)
for b in c:
    x = [r for r in rows if r["book"] == b]; print(b, AK.fam(b), len(x), "lost", sum(r["ret"] <= 0 for r in x), "big", sum(r["ret"] >= 20 for r in x), "sumlog %.2f" % sum(np.log1p(r["ret"] / 100) for r in x))
# day table
print("day        dow dte gap   m15   m30   m45   m60  rng5  ydir | trades lost daypct")
Y = dk.shadow()
for d in dk.ALLD:
    s = dk.at(d, dk.F(d)[1] + 3601); y = Y.get(d, {})
    print(d, s["dow"], s["dte"], "%5.2f %5.2f %5.2f %5.2f %5.2f %5.2f %5.2f" % (s["gap"], s["m15"], s["m30"], s["m45"], s["m60"], s["rng5"], s["ydir"]), "| cross60", s["cross"], "rng60 %.2f" % s["rng"], "|", y.get("trades"), y.get("lost"), y.get("day_pct"))
