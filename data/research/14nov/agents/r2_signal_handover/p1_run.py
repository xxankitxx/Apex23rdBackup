"""p1: one pass over a split. Every family's signals, priced once per contract (arena's pricing), then every account
variant on the same signals. Saves all trades (one row per trade and variant) and the score table.

    py -3.13 p1_run.py found            # tuning split (all variants)
    py -3.13 p1_run.py judged,window F  # the finalists + baselines only, once
"""
import os, sys, time, json, pickle
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, pandas as pd
import hand as H
import arena

SETS = {
    "S2": ["champ", "calm"],
    "S4": ["champ", "calm", "orb", "xfade"],
    "S5": ["champ", "calm", "orb", "xfade", "f3tp"],
}
RULES = {
    "fcfs": {},
    "prio": {"B": "always", "B_same": True},
    "hA": {"A": "always"},
    "hAp": {"A": "profit", "A_th": 0.0},
    "hB": {"B": "flat", "B_th": 0.02},
    "hAB": {"A": "always", "B": "flat", "B_th": 0.02},
    "hApB": {"A": "profit", "A_th": 0.0, "B": "flat", "B_th": 0.02},
    "hABall": {"A": "always", "B": "always"},
    "hABC": {"A": "always", "B": "flat", "B_th": 0.02, "C": "flat", "C_th": 0.02},
    "hAxB": {"A": "exit", "B": "flat", "B_th": 0.02},
}
EXTRA = {   # plateau checks of the thresholds and the two-leg sets: name -> (families, rules)
    "S4_hAB_b0": (SETS["S4"], {"A": "always", "B": "flat", "B_th": 0.0}),
    "S4_hAB_b5": (SETS["S4"], {"A": "always", "B": "flat", "B_th": 0.05}),
    "S4_hApB_a5": (SETS["S4"], {"A": "profit", "A_th": 0.05, "B": "flat", "B_th": 0.02}),
    "S5_hAB_b0": (SETS["S5"], {"A": "always", "B": "flat", "B_th": 0.0}),
    "S5_hAB_b5": (SETS["S5"], {"A": "always", "B": "flat", "B_th": 0.05}),
    "S4tlxf300_fcfs": (["champ", "calm", "orb", "xfscalp300", "xfleg2300"], {}),
    "S4tlxf300_hAB": (["champ", "calm", "orb", "xfscalp300", "xfleg2300"], {"A": "always", "B": "flat", "B_th": 0.02}),
    "S4dl300_hAB": (["champ", "calm", "orb", "xfleg2300"], {"A": "always", "B": "flat", "B_th": 0.02}),
    "S4tldx300_hAB": (SETS["S4"] + ["dxscalp300", "dxleg2300"], {"A": "always", "B": "flat", "B_th": 0.02}),
    "tl_dx300": (["dxscalp300", "dxleg2300"], {}),
    "tl_xf300": (["xfscalp300", "xfleg2300"], {}),
    "tl_dx120": (["dxscalp120", "dxleg2120"], {}),
    "tl_xf120": (["xfscalp120", "xfleg2120"], {}),
}
ALONE = ["champ", "calm", "orb", "xfade", "f3tp", "dxfade0", "dxscalp300", "dxleg2300", "xfscalp300", "xfleg2300",
         "dxscalp120", "dxleg2120", "xfscalp120", "xfleg2120"]
FINAL = {}          # filled for the judged/window pass from finalists.json


def variants(final_only=False):
    V = {}
    if final_only:
        fz = json.load(open(os.path.join(H.HERE, "finalists.json")))
        for name, (fams, R) in fz.items():
            V[name] = ("acct", fams, R)
        for s, fams in SETS.items():
            if any(set(fams) == set(v[1]) for v in V.values()) or s == "S4":
                V[f"{s}_apool"] = ("apool", fams, None)
                V[f"{s}_fcfs"] = ("acct", fams, {})
                V[f"{s}_prio"] = ("acct", fams, RULES["prio"])
        for f in ("champ", "calm", "orb", "xfade", "f3tp"):
            V[f"alone_{f}"] = ("alone", [f], None)
        return V
    for f in ALONE:
        V[f"alone_{f}"] = ("alone", [f], None)
    for s, fams in SETS.items():
        V[f"{s}_apool"] = ("apool", fams, None)
        for r, R in RULES.items():
            V[f"{s}_{r}"] = ("acct", fams, R)
    for name, (fams, R) in EXTRA.items():
        V[name] = ("acct", fams, R)
    V["S4tlxf300_apool"] = ("apool", ["champ", "calm", "orb", "xfscalp300", "xfleg2300"], None)
    return V


def elig(sigs, iso):
    """a family's signals that it takes when trading alone (its own phantom trades block the rest, as in arena.pool)."""
    keep = {(int(t["i_sig"]), t["side"]) for t in iso}
    out = []; seen = set()
    for s in sorted(sigs, key=lambda x: x[0]):
        k = (int(s[0]), s[1])
        if k in keep and k not in seen:
            out.append(s); seen.add(k)
    return out


def run(splits, final_only=False, tag="", V=None):
    V = V or variants(final_only)
    need = sorted({f for v in V.values() for f in v[1]})
    rows = []; t0 = time.time()
    for sp in splits:
        DL = H.day_lists(sp)
        days = sorted(DL["normal"] + DL["expiry"])
        print(sp, len(DL["normal"]), "normal", len(DL["expiry"]), "expiry", flush=True)
        for n, d in enumerate(days):
            ctx = arena.context(d)
            if ctx is None:
                continue
            pr = H.Pricer(ctx)
            if pr.mode is None:
                continue
            S = H.family_signals(ctx)
            S = {k: v for k, v in S.items() if k in need}
            iso = {f: H.isolated(pr, S.get(f, [])) for f in need}
            for name, (kind, fams, R) in V.items():
                if kind == "alone":
                    T = [dict(t, fam=fams[0], via="flat") for t in iso[fams[0]]]
                elif kind == "apool":
                    a = pd.DataFrame([dict(t, fam=fams[0]) for t in iso[fams[0]]])
                    b = pd.DataFrame([dict(t, fam=f) for f in fams[1:] for t in iso[f]])
                    if len(a) and len(b):
                        T = arena.pool(a, b).drop(columns=["Index", "_p"], errors="ignore").to_dict("records")
                    elif len(b):            # no champion trade today: the other families still share ONE position
                        T = arena.pool(b, b.iloc[:0]).drop(columns=["Index", "_p"], errors="ignore").to_dict("records")
                    else:
                        T = a.to_dict("records")
                elif kind == "pacct":       # pool semantics: only the signals each family takes when alone
                    T = H.account(pr, {f: elig(S.get(f, []), iso[f]) for f in fams}, R)
                else:
                    T = H.account(pr, {f: S.get(f, []) for f in fams}, R)
                for t in T:
                    t["var"] = name; t["split"] = sp; t["typ"] = "expiry" if ctx["D"]["dte0"] else "normal"
                    rows.append(t)
            if n % 10 == 0:
                print(f"  {sp} {n + 1}/{len(days)} {d} contracts {len(pr.cc)} {time.time() - t0:.0f}s", flush=True)
    T = pd.DataFrame(rows)
    for c in ("tag", "fam", "via", "why", "side", "price"):
        if c in T:
            T[c] = T[c].astype(str)
    out = os.path.join(H.HERE, f"trades_{'_'.join(splits)}{tag}.parquet")
    T.to_parquet(out)
    print("saved", out, len(T), f"{time.time() - t0:.0f}s")
    return T, V


def score(T, V, splits):
    res = []
    for sp in splits:
        DL = H.day_lists(sp)
        for typ in ("normal", "expiry"):
            days = DL[typ]
            if not days:
                continue
            Tt = T[(T.split == sp) & (T.typ == typ)]
            ch = H.daily(Tt[Tt["var"] == "alone_champ"], days)
            for name, (kind, fams, R) in V.items():
                X = Tt[Tt["var"] == name]
                st = arena.stats(X, days)
                dd = H.daily(X, days)
                r = dict(var=name, split=sp, days=typ, **st)
                r["champ_day_sum"] = round(ch.sum(), 1)
                r["gain_vs_champ"] = round(dd.sum() - ch.sum(), 1)
                r["pt_vs_champ"] = H.paired_t(dd, ch)
                setname = name.split("_")[0]
                ap = f"{setname}_apool"
                if kind in ("acct", "pacct") and ap in V:
                    a = H.daily(Tt[Tt["var"] == ap], days)
                    r["apool_day_sum"] = round(a.sum(), 1); r["gain_vs_apool"] = round(dd.sum() - a.sum(), 1); r["pt_vs_apool"] = H.paired_t(dd, a)
                if len(X):
                    r["hand_exits"] = int(X.why.str.startswith("HAND").sum())
                    r["via_hand"] = int((X.via == "hand").sum())
                    r["why"] = json.dumps(X.why.value_counts().to_dict())
                    r["fams"] = json.dumps(X.fam.value_counts().to_dict())
                res.append(r)
    return pd.DataFrame(res)


if __name__ == "__main__":
    splits = sys.argv[1].split(",")
    final_only = len(sys.argv) > 2 and sys.argv[2] == "F"
    T, V = run(splits, final_only)
    S = score(T, V, splits)
    S.to_csv(os.path.join(H.HERE, f"score_{'_'.join(splits)}.csv"), index=False)
    cols = ["var", "split", "days", "trades", "per_day", "winners", "per_trade", "day_sum", "t", "days_up", "worst_day",
            "champ_day_sum", "gain_vs_champ", "pt_vs_champ", "apool_day_sum", "gain_vs_apool", "pt_vs_apool", "hand_exits", "via_hand"]
    with pd.option_context("display.width", 300, "display.max_columns", 40, "display.max_rows", 500):
        print(S[[c for c in cols if c in S]].to_string(index=False))
    # the multiple-testing log: every variant, every split it was scored on
    for name in V:
        R = S[S["var"] == name].rename(columns={"var": "idea"})
        arena.record(H.THEME, name, R, note=f"own handover account on arena pricing; splits {splits}; " + json.dumps(V[name][1:]))
