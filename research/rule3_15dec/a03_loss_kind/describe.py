import lk, json, collections
R = lk.R
# 1) account level: in today's four (no rule), every trade that follows a same-family same-side loss within 60 min
by, _ = R.run(None)
rows = []
for d in R.K.DAYS:
    tr = by[d]
    for i, t in enumerate(tr):
        for x in reversed(tr[:i]):
            gap = (float(t["t_in"]) - float(x["t_out"])) / 60
            if gap >= 60: break
            if (x.get("pnl_rs") or 0) <= 0 and R.fam(x["src"]) == R.fam(t["src"]) and x["rr"] == t["rr"]:
                f = lk.feats(d, x); f.update(day=d, gap=gap, next=lk.ret(t), book=x["src"], reason=x.get("reason")); rows.append(f); break
print("account pairs", len(rows), "next lost", sum(r["next"] <= 0 for r in rows))
for r in sorted(rows, key=lambda r: r["ret"]):
    print(f"{r['day']} {r['book']:10s} loss {r['ret']:6.1f}% {r['kind']:10s} held {r['mins']:5.1f}m peak {r['peak'] if r['peak'] is None else round(r['peak'],1)!s:>6} gap {r['gap']:4.0f}m -> next {r['next']:6.1f}%")
json.dump(rows, open(lk.HERE + "/describe_account.json", "w"), indent=1, default=str)
