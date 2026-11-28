"""make(fams, rules, pool_sem=True): an arena generator for a handover account. It runs hand.account on the families'
own signals (priced by arena's own functions) and returns the account's trades as arena signals: a handed-over trade
carries a clock that ends at the handover second, and every trade a cooldown of -1 so the next trade may start the
second the previous one is sold. arena.run_day then reproduces the account exactly (checked in p0_check.py).
pool_sem=True: each family offers only the signals it takes when trading alone (arena.pool's semantics; with no rules
the account IS arena.pool). Each decision reads rows <= its own second only (the families' causal signals, each
family's own trades so far, and the open trade's bid at that second)."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import hand as H


def elig(sigs, iso):
    keep = {(int(t["i_sig"]), t["side"]) for t in iso}
    out = []; seen = set()
    for s in sorted(sigs, key=lambda x: x[0]):
        k = (int(s[0]), s[1])
        if k in keep and k not in seen:
            out.append(s); seen.add(k)
    return out


def make(fams, rules, pool_sem=True):
    def signals(ctx):
        pr = H.Pricer(ctx)
        if pr.mode is None:
            return []
        S = H.family_signals(ctx, H1s=())
        SS = {f: S.get(f, []) for f in fams}
        if pool_sem:
            SS = {f: elig(L, H.isolated(pr, L)) for f, L in SS.items()}
        return H.as_signals(H.account(pr, SS, rules), SS)
    return signals
