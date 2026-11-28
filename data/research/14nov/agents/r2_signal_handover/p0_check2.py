"""check: the finalist generators through arena.run_day == the engine's pool-semantics account (6 found sessions)."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import hand as H
import arena, genlib, p1_run as P1
days = arena.sessions("found")
bad = 0
for d in [days[i] for i in (2, 9, 30, 51, 77, 106)]:
    ctx = arena.context(d); pr = H.Pricer(ctx)
    if pr.mode is None:
        continue
    S = H.family_signals(ctx, H1s=())
    for R in ({"A": "profit", "A_th": 0.0}, {"A": "profit", "A_th": 0.0, "B": "flat", "B_th": 0.02}):
        fams = P1.SETS["S4"]
        SS = {f: P1.elig(S[f], H.isolated(pr, S[f])) for f in fams}
        acc = H.account(pr, SS, R)
        rep = arena.run_day(ctx, genlib.make(fams, R)(ctx))
        a = [(r["i_in"], r["i_out"], round(r["ret"], 6)) for r in acc]; b = [(r["i_in"], r["i_out"], round(r["ret"], 6)) for r in rep]
        bad += a != b
        print(d, R, len(a), sum(str(r["why"]).startswith("HAND") for r in acc), "OK" if a == b else f"MISMATCH {a} {b}", flush=True)
print("BAD", bad)
