"""stage 1: who rests. 60 minutes throughout. Writes s1_who.json."""
import itertools, time, who as W
FA = W.FAMS; S = W.SHORT
rows = []; t0 = time.time()
def go(name, rule, grp):
    row, by, ref, sc = W.score(name, rule); row["group"] = grp; rows.append(row); return row
go("today's four, no rule", None, "base")
for side in (True, False):
    sd = "side" if side else "either"
    # A. who rests
    go(f"A book that lost [{sd}]", W.make(lambda lf, cf, lb, cb: lb == cb, same_side=side), "who")
    go(f"A family that lost [{sd}]", W.make(lambda lf, cf, lb, cb: lf == cf, same_side=side), "who")
    go(f"A whole account [{sd}]", W.make(lambda lf, cf, lb, cb: True, same_side=side), "who")
    go(f"A every family EXCEPT the loser [{sd}]", W.make(lambda lf, cf, lb, cb: lf != cf, same_side=side), "who")
    # B. family rest, only for some families
    for n in (1, 2, 3):
        for sub in itertools.combinations(FA, n):
            nm = "+".join(S[f] for f in sub)
            go(f"B family rest only for {nm} [{sd}]", W.make(lambda lf, cf, lb, cb, sub=sub: lf == cf and lf in sub, same_side=side), "only")
            # D. whole account rests, but only a loss of these families sets it off
            go(f"D account rests after a loss of {nm} [{sd}]", W.make(lambda lf, cf, lb, cb, sub=sub: lf in sub, same_side=side), "acct_after")
            # D2. these families rest after ANY account loss
            go(f"D2 {nm} rest after any loss [{sd}]", W.make(lambda lf, cf, lb, cb, sub=sub: cf in sub, same_side=side), "rest_any")
            # D3 others rest (not the loser), only after a loss of these
            go(f"D3 others rest after a loss of {nm} [{sd}]", W.make(lambda lf, cf, lb, cb, sub=sub: lf in sub and lf != cf, same_side=side), "others_after")
    # C. groupings: every way of splitting the four into families (15 ways)
    def parts(xs):
        if not xs: yield []; return
        h, rest = xs[0], xs[1:]
        for p in parts(rest):
            for i in range(len(p)):
                yield p[:i] + [[h] + p[i]] + p[i + 1:]
            yield [[h]] + p
    for p in parts(FA):
        g = {f: i for i, blk in enumerate(p) for f in blk}
        nm = " | ".join("".join(S[f] for f in blk) for blk in p)
        go(f"C grouping {nm} [{sd}]", W.make(lambda lf, cf, lb, cb, g=g: g[lf] == g[cf], same_side=side), "grouping")
    # E. one cell alone (a loss of X rests Y), and the side-family rule plus one cross cell
    for a in FA:
        for b in FA:
            go(f"E only: loss of {S[a]} rests {S[b]} [{sd}]", W.make(lambda lf, cf, lb, cb, a=a, b=b: lf == a and cf == b, same_side=side), "cell")
# E2. rule 3 (side, family) + one cross cell (the cross cell either same side or either side)
base_side = W.make(lambda lf, cf, lb, cb: lf == cf)
for a in FA:
    for b in FA:
        if a == b: continue
        for side in (True, False):
            x = W.make(lambda lf, cf, lb, cb, a=a, b=b: lf == a and cf == b, same_side=side)
            go(f"E2 rule 3 side + loss of {S[a]} rests {S[b]} [{'side' if side else 'either'}]", lambda *z, x=x: base_side(*z) or x(*z), "plus_cell")
# G. each family its own way: off / side that lost / either side  (81 ways)
for modes in itertools.product("-se", repeat=4):
    md = dict(zip(FA, modes))
    s_rule = W.make(lambda lf, cf, lb, cb, md=md: lf == cf and md[lf] == "s", same_side=True)
    e_rule = W.make(lambda lf, cf, lb, cb, md=md: lf == cf and md[lf] == "e", same_side=False)
    go("G per family " + " ".join(S[f] + ":" + md[f] for f in FA), lambda *z, s=s_rule, e=e_rule: s(*z) or e(*z), "per_family_mode")
W.dump("s1_who.json", rows)
print(len(rows), "variants", round(time.time() - t0, 1), "s")
for grp in ("base", "who", "only", "grouping", "acct_after", "rest_any", "others_after", "cell", "plus_cell"):
    print("==", grp)
    for r in rows:
        if r["group"] == grp: print(W.show(r))
print("== per_family_mode top 12 by money, top 12 by first18, last18")
G = [r for r in rows if r["group"] == "per_family_mode"]
for key in ("all36", "first18", "last18", "no_big_days"):
    print("-- by", key)
    for r in sorted(G, key=lambda r: -r[key])[:8]: print(W.show(r))
