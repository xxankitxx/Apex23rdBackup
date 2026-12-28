"""counts the figures of document 194 sections 5.1 and 7 again from its own export index (318 rows)"""
import csv
R = list(csv.DictReader(open("D:/ApexOptions/docs/194_DAILY_EXPORT_INDEX_25DEC.csv", encoding="utf-8-sig")))
f = lambda r, k: float(r[k]) if r[k] not in ("", None) else None
old = [r for r in R if r["session"] <= "2026-12-22"]
win = [r for r in old if r["result_class"] == "win"]; loss = [r for r in old if r["result_class"] == "loss"]
print("rows", len(R), "through 22 Dec", len(old), "win", len(win), "loss", len(loss), "classes", {r["result_class"] for r in old})
print("sum gross through 22 Dec", round(sum(f(r, "recorded_result_rs") or 0 for r in old), 2))
adv = lambda rows: sum(1 for r in rows if (f(r, "futures_directional_pts") or 0) < 0)
print("losses with futures against", adv(loss), "winners against", adv(win))
for name, g in (("loss", loss), ("win", win)):
    pk = [f(r, "recorded_peak_pct_rule") for r in g]
    print(name, "peak known", sum(p is not None for p in pk), [sum(1 for p in pk if p is not None and p >= t - 1e-9) for t in (5, 10, 20)])
    w = [f(r, "recorded_worst_pct_rule") for r in g]; k = [x for x in w if x is not None]
    print(name, "minimum known", len(k), "missing", len(w) - len(k), "below 0:", sum(x < 0 for x in k), "at -5 or worse:", sum(x <= -5 + 1e-9 for x in k))
    pt = [(f(r, "worst_pts"), f(r, "entry")) for r in g]; q = [100 * a / b for a, b in pt if a is not None and b]
    print(name, "minimum in points known", len(q), "below 0:", sum(x < 0 for x in q), "at -5 or worse:", sum(x <= -5 for x in q))
step = [abs(f(r, "cash_step_error_rs")) for r in R if f(r, "cash_step_error_rs") is not None]
net = [abs(f(r, "net_check_error_rs")) for r in R if f(r, "net_check_error_rs") is not None]
print("capital step known", len(step), "largest", max(step) if step else None, "| net check known", len(net), "largest", max(net) if net else None)
print("rows with differing side fields:", sum(1 for r in R if r["variants"].strip()), [(r["session"], r["row"], r["variants"][:80]) for r in R if r["variants"].strip()][:8])
