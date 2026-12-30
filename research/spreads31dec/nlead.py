"""the one rule that passed: sell the 50/100 spread behind the day's move, hold to expiry, stop 100 %. Looked at AFTER the pass, so description, not proof."""
import night; night.EG.clear(); night.EG.update({"09:30": 2, "09:45": 5, "10:00": 8, "10:10": 10, "10:20": 12, "10:30": 14, "10:45": 17, "11:00": 20, "11:30": 26, "12:00": 32})
import nsearch, quotes; from nsearch import *
def one(a): return expiry(a)[1:3]
def setup():  night.EG.clear(); night.EG.update({"09:30": 2, "09:45": 5, "10:00": 8, "10:10": 10, "10:20": 12, "10:30": 14, "10:45": 17, "11:00": 20, "11:30": 26, "12:00": 32})
def rows_of(J):
    E = chain(J)
    with Pool(10, initializer=setup) as p: return [r for z in p.map(one, [(e, sorted(S, key=lambda s: s["day"]), max(s["day"] for s in S), 1.) for e, S in sorted(E.items())], chunksize=2) for r in z[0]]
def play(rows, en, name, x, pick):
    out = []; free = 0; e0 = None
    for r in sorted((r for r in rows if r["en"] == en), key=lambda r: r["day"]):
        if r["e"] != e0: free = 0; e0 = r["e"]
        if r["t"] < free: continue
        u = pick(r)
        if u is None: continue
        i = UN.index(f"{name} {'up' if u else 'down'}"); v = r["res"][i, x]
        if np.isfinite(v): out.append((r["day"], r["e"], float(v), r["left"])); free = r["end"][i, x]
    return out
if __name__ == "__main__":
    T = pickle.load(open(R + "windays30dec/table.pkl", "rb")); ro = rows_of(older()); rq = rows_of([quotes.one(d, [], 0) for d in T["days"]]); S = {"open": [r for r in ro if r["day"] < "2026-03-01"], "hidden": [r for r in ro if r["day"] >= "2026-03-01"], "quotes": rq}
    wi = lambda r: None if not r["day_mv"] else r["day_mv"] > 0; ag = lambda r: None if not r["day_mv"] else r["day_mv"] < 0; x1, x0 = EX.index((5, 0, 1.)), EX.index((5, 0, 0)); f = lambda o: ln(np.array([v[2] for v in o]))
    print("ENTRY TIME, behind the day's move (Rs open | hidden | quotes), stop 100 %")
    for en in night.EG: print(en, " | ".join(f"lost {sum(v[2]<=0 for v in o):2}/{len(o):2} {sum(v[2] for v in o):+9,.0f}" for o in (play(S[s], en, "credit 50/100", x1, wi) for s in S)))
    print("\nAT 10:00, HOW THE SIDE IS CHOSEN"); rng = np.random.default_rng(3)
    for nme, p in (("behind the move", wi), ("against the move", ag), ("always sell puts", lambda r: True), ("always sell calls", lambda r: False)): print(f"{nme:18}", " | ".join(f"lost {sum(v[2]<=0 for v in o):2}/{len(o):2} {sum(v[2] for v in o):+9,.0f}" for o in (play(S[s], "10:00", "credit 50/100", x1, p) for s in S)))
    for s in S:
        me = sum(v[2] for v in play(S[s], "10:00", "credit 50/100", x1, wi)); c = np.array([sum(v[2] for v in play(S[s], "10:00", "credit 50/100", x1, lambda r: rng.random() < .5)) for _ in range(1000)]); print(f"{s}: a coin toss for the side makes {np.median(c):+,.0f} usually; as good as the rule in {np.mean(c>=me):.1%} of 1,000")
    al = [v + (s,) for s in S for v in play(S[s], "10:00", "credit 50/100", x1, wi)]; m = np.array([v[2] for v in al]); q = np.cumsum(m); print("\nALL", f(al), "| deepest fall from a peak", f"{(np.maximum.accumulate(np.maximum(q,0))-q).max():,.0f}", "| longest run of losses", max(len(x) for x in "".join("L" if v <= 0 else "W" for v in m).split("W")))
    h = np.array([v[2] for v in al if v[4] != "open"]); B = rng.choice(h - h.mean(), (20000, len(h))).mean(1); print(f"hidden and quotes together: {len(h)} trades, Rs {h.mean():+,.0f} a trade; a rule with no edge does this well {np.mean(B>=h.mean()):.0%} of the time")
    print("sessions left at entry", {k: sum(v[3] == k for v in al) for k in range(1, 6)}); H = {}
    for v in al: H.setdefault(v[0][:4] + (" H1" if v[0][5:7] < "07" else " H2"), []).append(v)
    for k, o in H.items(): print(k, f(o))
    print("quotes, each trade:", [(v[0], round(v[2])) for v in al if v[4] == "quotes"])
