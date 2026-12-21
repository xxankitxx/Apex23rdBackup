"""Static look: the trades the rule-3 account actually took, split by what the paper record said at the signal (no refusals made,
so the same 239 trades are judged by every flag). Then a placebo: rule 3 plus the same number of refusals made at random."""
import json, random, math, sys
import plab as P
R = P.R; K = R.K
FLAGS = {
 "family: every closed paper trade on that side lost, 90 m": P.paper_trigger("fam", 90, share=1.0),
 "family: every closed paper trade on that side lost, 60 m": P.paper_trigger("fam", 60, share=1.0),
 "family: 75 % lost, 60 m": P.paper_trigger("fam", 60, share=0.75),
 "own book's paper trade lost on that side, 60 m": P.paper_trigger("own", 60),
 "sister books (not the book itself) lost, 60 m": P.paper_trigger("sis", 60),
 "all books: 80 % of closed trades on that side lost, 30 m (5+)": P.paper_trigger("crowd", 30, share=0.8, minn=5),
 "all books: 60 % lost, 30 m (5+)": P.paper_trigger("crowd", 30, share=0.6, minn=5),
 "all books: 20+ losers on that side, 15 m": P.paper_trigger("crowd", 15, k=20),
}
out = {}
for base_name, base in (("rule 3 account", True), ("today's four", False)):
    rec = {}
    def rule(day, trig, m, t, closed, ctx):
        P.closed_paper(ctx, trig)
        if base and P.acct_rest(closed, trig, m["book"], t["rr"], 60):
            return "rest after a loss"
        rec[(day, m["book"], float(t["t_in"]))] = {n: bool(f(trig, m, t, ctx)) for n, f in FLAGS.items()}
        return None
    by, _ = R.run(rule)
    rows = []
    for d, ts in by.items():
        for x in ts:
            fl = rec.get((d, x["src"], float(x["t_in"])))
            if fl is None: continue
            rows.append((d, x["src"], 100.0 * (float(x["exit"]) / float(x["entry"]) - 1.0), fl))
    n = len(rows); print(f"\n{base_name}: {n} trades matched of {sum(len(v) for v in by.values())}; losers {sum(r[2] <= 0 for r in rows)}")
    out[base_name] = {}
    for name in FLAGS:
        a = [r for r in rows if r[3][name]]; b = [r for r in rows if not r[3][name]]
        def st(v):
            if not v: return (0, 0, 0.0, 0, 0.0)
            return (len(v), sum(r[2] <= 0 for r in v), sum(r[2] for r in v) / len(v), sum(r[2] >= 30 for r in v), sum(math.log(1 + r[2] / 100) for r in v))
        sa, sb = st(a), st(b)
        out[base_name][name] = {"flagged": sa, "not_flagged": sb, "flagged_by_book": {bk: [sum(1 for r in a if r[1] == bk), sum(1 for r in a if r[1] == bk and r[2] <= 0)] for bk in sorted({r[1] for r in a})}}
        print(f"  {name[:62]:62s} flagged {sa[0]:3d} lost {sa[1]:3d} ({100*sa[1]/max(1,sa[0]):3.0f}%) avg {sa[2]:+6.1f}% big(30%+) {sa[3]:2d} growth x{math.exp(sa[4]):6.2f} | rest {sb[0]:3d} lost {sb[1]:3d} ({100*sb[1]/max(1,sb[0]):3.0f}%) avg {sb[2]:+6.1f}%  by book {out[base_name][name]['flagged_by_book']}")
json.dump(out, open("static_results.json", "w"), indent=1)
