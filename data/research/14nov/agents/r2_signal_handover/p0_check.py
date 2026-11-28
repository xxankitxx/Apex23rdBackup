"""checks on a few found sessions: (1) Pricer+isolated == arena.run_day per family; (2) an account of one family
with no rules == isolated; (3) a handover account replayed through arena.run_day (as_signals) gives the same trades."""
import os, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, pandas as pd
import hand as H
import arena

days = arena.sessions("found")
pick = [days[3], days[17], days[44], days[80], days[101]]
bad = 0
for d in pick:
    t = time.time()
    ctx = arena.context(d); pr = H.Pricer(ctx)
    if pr.mode is None:
        print(d, "skip"); continue
    S = H.family_signals(ctx)
    for f in ("champ", "calm", "orb", "xfade", "f3tp", "xfscalp300", "xfleg2300"):
        if f not in S:
            continue
        a = [(r["i_in"], r["i_out"], round(r["ret"], 6)) for r in arena.run_day(ctx, S[f])]
        b = [(r["i_in"], r["i_out"], round(r["ret"], 6)) for r in H.isolated(pr, S[f])]
        c = [(r["i_in"], r["i_out"], round(r["ret"], 6)) for r in H.account(pr, {f: S[f]}, {})]
        ok = a == b == c
        bad += not ok
        print(d, f, len(S[f]), "sig", len(a), "trades", "OK" if ok else f"MISMATCH {a[:3]} {b[:3]} {c[:3]}")
    for R in ({"A": "always", "B": "flat", "B_th": 0.02}, {"B": "always", "B_same": True}):
        fams = ["champ", "calm", "orb", "xfade", "f3tp"] if not ctx["D"]["dte0"] else ["champ", "calm", "f3tp"]
        SS = {f: S[f] for f in fams if f in S}
        acc = H.account(pr, SS, R)
        sig = H.as_signals(acc, SS)
        rep = arena.run_day(ctx, sig)
        a = [(r["i_in"], r["i_out"], round(r["ret"], 6)) for r in acc]
        b = [(r["i_in"], r["i_out"], round(r["ret"], 6)) for r in rep]
        ok = a == b
        bad += not ok
        print(d, "acct", R, len(a), "trades", sum(str(r["why"]).startswith("HAND") for r in acc), "hand", "OK" if ok else f"MISMATCH\n{a}\n{b}")
    print(d, f"{time.time() - t:.1f}s", "contracts", len(pr.cc))
print("BAD", bad)
