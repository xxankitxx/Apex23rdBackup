import pickle; from search import *
A, B2, C = (pickle.load(open(OUT + f + ".pkl", "rb")) for f in ("older1", "older2", "quotes")); d = np.array(A["days"]); H = d >= "2026-03-01"; O = ~H
def col(Z, S, k):
    if k[0] == "pair": p = Z["pair"][S][:, k[1], k[2], k[3]]; return np.where(p[:, 1] > 0, p[:, 0], np.nan)
    return np.where(Z["f"][S][:, k[1], k[2]], Z["x"][S][:, k[0], k[1], k[3]], np.nan)
al = np.ones(len(C["days"]), bool); top = pickle.load(open(OUT + "top.pkl", "rb")); ok = 0
print("HIDDEN sessions", H.sum(), "| QUOTES sessions", len(al))
for k in top:
    v = [col(A, O, k), col(A, H, k), col(C, al, k)]; s = [st(x) for x in v]; g = s[1]["rs"] > 0 and s[1]["lost"] / max(1, s[1]["n"]) < .56 and s[2]["rs"] > 0; ok += g
    print("PASS" if g else "    ", nm(k)); [print(f"        {t:7}", ln(x)) for t, x in zip(("open", "hidden", "quotes"), v)]; print("        double gap, open and hidden: Rs", *(f"{np.nansum(col(B2, S, k)):+,.0f}" for S in (O, H)))
print("passed", ok, "of", len(top))
print("\nTHE WHOLE FAMILY: expiry day, sell one side with wings 100 further, held to 15:20, no target, no stop (Rs: open, hidden, quotes)")
for o in (0, 50, 100):
    for g in SIG:
        n = NAMES.index(f"credit {o}/100, {g}"); print(f"{o:3} away, {g:15}", " | ".join(f"{en} " + " ".join(f"{np.nansum(col(Z, S, (n, j, 1, 0)))/1000:+6.1f}k" for Z, S in ((A, O), (A, H), (C, al))) for j, en in enumerate(ENT)))
print("\nEVERY STRUCTURE: share of its rules with money above zero (open, hidden, quotes), all days")
for n, m in enumerate(NAMES[:16]):
    print(f"{m:28}", *(f"{np.mean([np.nansum(col(Z, S, (n, j, 0, e))) > 0 for j in range(7) for e in range(len(EXITS))]):5.0%}" for Z, S in ((A, O), (A, H), (C, al))))
