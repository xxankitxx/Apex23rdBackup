from nsearch import *
if __name__ == "__main__":
    r1, d1 = load("older1"); r2, _ = load("older2"); rq, dq = load("quotes"); o = lambda r: r["day"] < "2026-03-01"
    SETS = {"open": table([r for r in r1 if o(r)], d1), "hidden": table([r for r in r1 if not o(r)], d1), "quotes": table(rq, dq, d1), "o2": table([r for r in r2 if o(r)], d1), "h2": table([r for r in r2 if not o(r)], d1)}
    print({k: (len(W["15:15"]), "nights", len({e for _, e in W["15:15"]}), "expiries") for k, (_, W) in SETS.items()}); T = {k: v[0] for k, v in SETS.items()}; ok = 0
    for k in pickle.load(open(OUT + "ntop.pkl", "rb")):
        v = {s: col(T[s], k) for s in T}; h, q = st(v["hidden"]), st(v["quotes"]); g = h["rs"] > 0 and h["lost"] / max(1, h["n"]) < .56 and q["rs"] > 0; ok += g
        print("PASS" if g else "    ", nm(k)); [print(f"        {s:7}", ln(v[s])) for s in ("open", "hidden", "quotes")]; print(f"        double gap: open {np.nansum(v['o2']):+,.0f} hidden {np.nansum(v['h2']):+,.0f}")
    print("passed", ok, "of 20")
    print("\nSHARE OF RULES ABOVE ZERO and middle Rs (any day, all entries and exits): open | hidden | quotes")
    for n, name in enumerate(NN): print(f"{name:30}", " | ".join(f"{np.mean(z>0):4.0%} {np.median(z):+8,.0f}" for z in (np.concatenate([np.nansum(T[s][en][:, n, :, 0, 0], 0) for en in EG]) for s in ("open", "hidden", "quotes"))))
    print("\nCREDIT/DEBIT WITH THE DAY, held to expiry, no target, no stop: open | hidden | quotes")
    for name in ("credit 0/100, day with", "credit 50/100, day with", "credit 100/100, day with", "debit 0/150, day with", "iron fly 150", "condor 50/150"):
        for en in EG: k = (en, NN.index(name), 45, 0, 0); assert EX[45] == (5, 0, 0); print(f"{name:26} {en}", " | ".join(ln(col(T[s], k)) for s in ("open", "hidden", "quotes")))
