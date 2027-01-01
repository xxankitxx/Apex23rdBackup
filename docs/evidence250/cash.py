"""Doc 250: Doc 249's trade table, matches, concentration, cost split and the three handovers, recomputed from data/paper journals."""
import json, sys
sys.path[:0] = ["D:/ApexOptions/research/loss30", "D:/ApexOptions"]
D = ("2026-12-24", "2026-12-28", "2026-12-29", "2026-12-30", "2026-12-31", "2027-01-01")
def tr(a, d):
    o, r = None, []
    for l in open(f"D:/ApexOptions/data/paper/{a}_{d}.jsonl", encoding="utf-8"):
        z = json.loads(l)
        if z.get("event") == "entry": o = z
        elif z.get("event") == "exit": r.append((d, o, z))
    return r
if __name__ == "__main__":
    T = {a: [x for d in D for x in tr(a, d)] for a in ("conductor", "conductor_pp", "conductor_pf", "conductor_fd")}; L = T["conductor"]
    for b in ("conductor_pp", "conductor_pf"):
        print(b, "same time, contract and source:", sum(x[1]["t"] == y[1]["t"] and x[1]["key"] == y[1]["key"] and x[1]["book"] == y[1]["book"] for x, y in zip(L, T[b])), "of", len(L), len(T[b]))
    s = {"orb": [0, 0, 0], "other": [0, 0, 0]}
    for (d, e, x), (_, f, y) in zip(L, T["conductor_pp"]):
        k = "orb" if e["book"] == "spot_orb45" else "other"; s[k][0] += x["net_rs"]; s[k][1] += y["net_rs"]; s[k][2] += 1
        if k == "orb": print(d, e["time"], x["time"], y["time"], x["net_rs"], y["net_rs"], round(y["net_rs"] - x["net_rs"], 2), "lots", e["lots"], f["lots"])
    print({k: [round(v[0], 2), round(v[1], 2), v[2]] for k, v in s.items()})
    n = sorted((x["net_rs"] for _, _, x in L), reverse=True); print("lead net", round(sum(n), 2), "without best three", round(sum(n[3:]), 2)); print("touch involved", sum("touch" in (x.get("fill_in"), x.get("fill_out")) for _, _, x in L), "of", len(L))
    print("31 Dec lead:", [(e["book"], x["reason"][:10], x["net_rs"]) for d, e, x in L if d == "2026-12-31"])
    from count_checks import prices
    F = T["conductor_fd"]
    for i, (d, e, x) in enumerate(F):
        if "orbfade" not in e["book"]: continue
        nx = F[i + 1] if i + 1 < len(F) and F[i + 1][0] == d else None; row = [d, e["time"], e["key"][-8:], x["time"], x["net_rs"], x["reason"][:28], x.get("fill_in"), x.get("fill_out")]
        if nx and nx[1]["t"] == x["t"]:
            k = nx[1]["key"]; A, K, base = prices(d, {k}); q = A[K.index(k)]; j = int(x["t"]) - base
            row += ["next", k[-8:], "paid", nx[2].get("fill_entry"), "ask each second from the sale to +5 s", [round(float(v), 2) for v in q[j:j + 6, 3]], "next net", nx[2]["net_rs"], nx[1]["lots"]]
        print(*row)
    print("rule-price result", round(sum(x["pnl_rs"] for _, _, x in L), 2), "fees", round(sum(x["fees_rs"] for _, _, x in L), 2), "net", round(sum(x["net_rs"] for _, _, x in L), 2))
    print("fade60 in FD:", [(d, e["time"], e["key"][-8:], x["net_rs"]) for d, e, x in F if "fade60" in e["book"]], "| FD lost", sum(x["net_rs"] <= 0 for _, _, x in F), "of", len(F))
    for a in ("conductor_y23", "conductor_pl", "conductor_cp"):
        v = {}
        for d in D:
            try: v[d] = round(sum(x["net_rs"] for _, _, x in tr(a, d)), 2)
            except FileNotFoundError: pass
        print(a, v, round(sum(v.values()), 2))
