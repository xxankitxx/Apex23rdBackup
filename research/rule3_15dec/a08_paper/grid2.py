import sys, json, os, time, random
import plab as P
R = P.R
V = []
def add(name, rule): V.append((name, rule))
def only_fam(trg, fams, neg=False):
    def g(trig, m, t, ctx):
        inn = R.fam(m["book"]) in fams
        return (inn != neg) and trg(trig, m, t, ctx)
    return g
def last_lost(minutes, kind="fam", thr=0.0):
    """the family's most recently closed paper trade on that side, if it closed in the last N minutes, was a loser"""
    def g(trig, m, t, ctx):
        f = R.fam(m["book"])
        rows = [r for r in P.window(ctx, trig, minutes) if r[4] == t["rr"] and (r[3] == f if kind == "fam" else r[2] == m["book"])]
        return bool(rows) and rows[-1][5] <= thr
    return g
# 1. family share of losers: minutes x share x least count
for mins in (45, 60, 75, 90, 105, 120, 150):
    for sh in (0.5, 0.67, 0.75, 0.9, 1.0):
        for mn in (1, 2, 3):
            add(f"fam_sh{sh}_n{mn}_{mins}m_r3+", P.rule_paper(P.paper_trigger("fam", mins, share=sh, minn=mn), True))
# 2. depth of the paper loss
for mins in (60, 90):
    for thr in (-3.0, -5.0, -10.0):
        add(f"fam_sh1.0_thr{thr}_{mins}m_r3+", P.rule_paper(P.paper_trigger("fam", mins, share=1.0, thr=thr), True))
        add(f"own_k1_thr{thr}_{mins}m_r3+", P.rule_paper(P.paper_trigger("own", mins, thr=thr), True))
# 3. own book: minutes
for mins in (45, 75):
    add(f"own_k1_{mins}m_r3+", P.rule_paper(P.paper_trigger("own", mins), True))
# 4. the latest closed family / own paper trade on that side lost
for mins in (30, 45, 60, 75, 90, 120):
    add(f"famlast_{mins}m_r3+", P.rule_paper(last_lost(mins, "fam"), True))
    add(f"ownlast_{mins}m_r3+", P.rule_paper(last_lost(mins, "own"), True))
# 5. which family carries it
for mins in (60, 90):
    for sh in (0.75, 1.0):
        base = P.paper_trigger("fam", mins, share=sh)
        add(f"fam_sh{sh}_{mins}m_LeaderOnly", P.rule_paper(only_fam(base, ("Leader",)), True))
        add(f"fam_sh{sh}_{mins}m_notLeader", P.rule_paper(only_fam(base, ("Leader",), True), True))
        for f in ("Pullback", "Opening range", "noise_brk"):
            add(f"fam_sh{sh}_{mins}m_{f.replace(' ', '')}Only", P.rule_paper(only_fam(base, (f,)), True))
# 6. distinct sister books, share
for mins in (60, 90):
    for sh in (0.5, 0.75, 1.0):
        add(f"famb_sh{sh}_{mins}m_r3+", P.rule_paper(P.paper_trigger("fam_b", mins, share=sh), True))
# 7. placebos: the family's paper losses on the OTHER side; the family's paper WINS on that side (thr trick not possible -> own fn)
def wins_trigger(mins, sh):
    def g(trig, m, t, ctx):
        f = R.fam(m["book"]); rows = [r for r in P.window(ctx, trig, mins) if r[4] == t["rr"] and r[3] == f]
        return bool(rows) and sum(r[5] > 0 for r in rows) >= sh * len(rows)
    return g
for mins in (60, 90):
    for sh in (0.75, 1.0):
        add(f"PLACEBO_otherside_fam_sh{sh}_{mins}m_r3+", P.rule_paper(P.paper_trigger("fam", mins, share=sh, side="opp"), True))
        add(f"PLACEBO_famwins_sh{sh}_{mins}m_r3+", P.rule_paper(wins_trigger(mins, sh), True))
# 8. other side is winning on paper (crowd) -> rest this side
def opp_wins(mins, k, sh, kind):
    def g(trig, m, t, ctx):
        f = R.fam(m["book"]); o = "PE" if t["rr"] == "CE" else "CE"
        rows = [r for r in P.window(ctx, trig, mins) if r[4] == o and (kind == "crowd" or r[3] == f)]
        return len(rows) >= k and sum(r[5] > 0 for r in rows) >= sh * len(rows)
    return g
for mins in (30, 60):
    for kind in ("crowd", "fam"):
        for k, sh in ((1, 1.0), (3, 0.8), (5, 0.8), (10, 0.8)):
            add(f"oppwins_{kind}_k{k}_sh{sh}_{mins}m_r3+", P.rule_paper(opp_wins(mins, k, sh, kind), True))
# 9. best paper rest + release
for mins, sh in ((60, 0.75), (60, 1.0), (90, 1.0)):
    def mk(mins=mins, sh=sh):
        a = P.rule_paper(P.paper_trigger("fam", mins, share=sh), False); b = P.rule_release("fam", k=2)
        return lambda day, trig, m, t, closed, ctx: b(day, trig, m, t, closed, ctx) or a(day, trig, m, t, closed, ctx)
    add(f"fam_sh{sh}_{mins}m+rel_fam_k2", mk())

if __name__ == "__main__":
    out = os.path.join(P.HERE, "grid2_results.json")
    res = json.load(open(out)) if os.path.exists(out) else {}
    t0 = time.time(); todo = [(n, r) for n, r in V if n not in res]
    print(len(V), "variants,", len(todo), "to do")
    for n, r in todo:
        if time.time() - t0 > 95: break
        row, by, ref, sc = P.score(n, r); res[n] = row
    json.dump(res, open(out, "w"), indent=0)
    print("done", len(res), "of", len(V))
