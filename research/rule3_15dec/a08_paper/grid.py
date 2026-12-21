import sys, json, os, time
import plab as P
R = P.R
V = []
def add(name, rule): V.append((name, rule))
add("four", None); add("rule3_side", R.rest_rule())
# A. the book's own paper trade lost (same side), paper only and with rule 3
for mins in (30, 60, 90, 120):
    for kind in ("own", "fam", "sis"):
        for wa in (False, True):
            add(f"{kind}_k1_{mins}m_{'r3+' if wa else 'only'}", P.rule_paper(P.paper_trigger(kind, mins), wa))
# B. family: several sister books lost
for mins in (30, 60, 90):
    for k in (2, 3, 5):
        add(f"fam_b_k{k}_{mins}m_r3+", P.rule_paper(P.paper_trigger("fam_b", mins, k=k), True))
    for sh in (0.5, 0.75, 1.0):
        add(f"fam_sh{sh}_{mins}m_r3+", P.rule_paper(P.paper_trigger("fam", mins, share=sh, minn=1), True))
# C. the crowd: count / share of losers on that side in the last N minutes
for mins in (15, 30, 60):
    for k in (3, 5, 10, 20, 40):
        add(f"crowd_k{k}_{mins}m_r3+", P.rule_paper(P.paper_trigger("crowd", mins, k=k), True))
    for sh in (0.5, 0.6, 0.7, 0.8, 0.9):
        for mn in (5, 10):
            add(f"crowd_sh{sh}_n{mn}_{mins}m_r3+", P.rule_paper(P.paper_trigger("crowd", mins, share=sh, minn=mn), True))
    for sh in (0.6, 0.8):
        add(f"crowd_sh{sh}_n5_{mins}m_only", P.rule_paper(P.paper_trigger("crowd", mins, share=sh, minn=5), False))
        add(f"crowdb_sh{sh}_n5_{mins}m_r3+", P.rule_paper(P.paper_trigger("crowd_b", mins, share=sh, minn=5), True))
        add(f"others_sh{sh}_n5_{mins}m_r3+", P.rule_paper(P.paper_trigger("others", mins, share=sh, minn=5), True))
# D. release: rule 3 lifted when books are winning on that side since the loss
for kind in ("fam", "sis", "crowd", "others"):
    for k in (1, 2, 3, 5):
        for ea in (False, True):
            add(f"rel_{kind}_k{k}{'_after' if ea else ''}", P.rule_release(kind, k=k, entered_after=ea))
for kind in ("crowd", "fam"):
    for sh in (0.5, 0.6, 0.7, 0.8):
        for mn in (1, 3, 5):
            add(f"rel_{kind}_sh{sh}_n{mn}", P.rule_release(kind, share=sh, minn=mn))
            add(f"rel_{kind}_sh{sh}_n{mn}_after", P.rule_release(kind, share=sh, minn=mn, entered_after=True))

if __name__ == "__main__":
    out = os.path.join(P.HERE, "grid_results.json")
    res = json.load(open(out)) if os.path.exists(out) else {}
    t0 = time.time(); todo = [(n, r) for n, r in V if n not in res]
    print(len(V), "variants,", len(todo), "to do")
    for n, r in todo:
        if time.time() - t0 > 95: break
        row, by, ref, sc = P.score(n, r); res[n] = row; print(P.show(row), flush=True)
    json.dump(res, open(out, "w"), indent=0)
    print("done", len(res), "of", len(V))
