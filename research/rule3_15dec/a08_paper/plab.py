"""a08: PAPER LOSSES. Rest (rule 3) started from the books' paper trades instead of / as well as the account's own loss.
Only paper trades with t_out <= trig are ever read (closed at the signal's time). Nothing outside this folder is written."""
import os, sys, json, bisect
os.environ.setdefault("APEX_PORT", "8988")
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
import r3kit as R
K = R.K


def _lost(x, thr=0.0):
    return 100.0 * (float(x["exit"]) / float(x["entry"]) - 1.0) <= thr


def closed_paper(ctx, trig):
    """every paper trade of every book today that is already closed at trig. Cached per day as a list sorted by t_out."""
    st = ctx["state"]
    if "pp" not in st:
        rows = []
        for b, ts in ctx["all"].items():
            f = R.fam(b)
            for x in ts:
                if x.get("t_out") is None or x.get("exit") is None:
                    continue
                rows.append((float(x["t_out"]), float(x["t_in"]), b, f, x["rr"], 100.0 * (float(x["exit"]) / float(x["entry"]) - 1.0)))
        rows.sort()
        st["pp"] = rows; st["pk"] = [r[0] for r in rows]
    n = bisect.bisect_right(st["pk"], float(trig))          # t_out <= trig only
    return st["pp"], n


def window(ctx, trig, minutes, since=None):
    rows, n = closed_paper(ctx, trig)
    lo = float(trig) - 60.0 * minutes if since is None else float(since)
    i = bisect.bisect_right(st_keys(ctx), lo)
    return rows[i:n]


def st_keys(ctx):
    return ctx["state"]["pk"]


def acct_rest(closed, trig, book, side, minutes=60, same_side=True):
    """the 15 Dec rule 3; returns the losing account trade that causes the rest, or None"""
    f = R.fam(book)
    for x in reversed(closed):
        if trig >= float(x["t_out"]) + 60.0 * minutes:
            break
        if (x.get("pnl_rs") or 0) <= 0 and R.fam(x["src"]) == f and (not same_side or x["rr"] == side):
            return x
    return None


def paper_trigger(kind, minutes, k=1, share=None, minn=1, thr=0.0, side="same", exclude_fam=False):
    """does the paper record say rest? kind: own (the book itself), fam (its family's books), crowd (all books),
    others (all books outside the family). k = least number of losing trades; share = least share of losers among the closed
    trades in the window (with at least minn closed); books = count distinct books instead of trades when kind ends with _b."""
    distinct = kind.endswith("_b"); kd = kind[:-2] if distinct else kind

    def trg(trig, m, t, ctx):
        f = R.fam(m["book"]); want = t["rr"] if side == "same" else ("PE" if t["rr"] == "CE" else "CE")
        rows = [r for r in window(ctx, trig, minutes) if (side == "any" or r[4] == want)]
        if kd == "own":
            rows = [r for r in rows if r[2] == m["book"]]
        elif kd == "fam":
            rows = [r for r in rows if r[3] == f]
        elif kd == "sis":                                   # sisters only: the family without the book itself
            rows = [r for r in rows if r[3] == f and r[2] != m["book"]]
        elif kd == "others":
            rows = [r for r in rows if r[3] != f]
        if distinct:
            last = {}
            for r in rows:
                last[r[2]] = r                              # each book's latest closed trade in the window
            rows = list(last.values())
        nl = sum(r[5] <= thr for r in rows)
        if share is not None:
            return len(rows) >= minn and nl >= share * len(rows) and nl >= k
        return nl >= k
    return trg


def rule_paper(trg, with_acct=True, acct_minutes=60):
    """rest when the paper trigger fires; with_acct=True keeps the 15 Dec rule 3 (side that lost) as well."""
    def rule(day, trig, m, t, closed, ctx):
        closed_paper(ctx, trig)
        if with_acct and acct_rest(closed, trig, m["book"], t["rr"], acct_minutes):
            return "rest after a loss"
        if trg(trig, m, t, ctx):
            return "rest after paper losses"
        return None
    return rule


def rule_release(kind, k=1, share=None, minn=1, entered_after=False, acct_minutes=60, thr=0.0):
    """rule 3 (side that lost) but the rest is lifted when books are WINNING on that side on paper since the account's loss.
    kind: fam / crowd / others / sis. entered_after=True counts only paper trades that also went in after the loss closed."""
    def rule(day, trig, m, t, closed, ctx):
        closed_paper(ctx, trig)
        x = acct_rest(closed, trig, m["book"], t["rr"], acct_minutes)
        if not x:
            return None
        f = R.fam(m["book"]); t0 = float(x["t_out"])
        rows = [r for r in window(ctx, trig, 0, since=t0) if r[4] == t["rr"] and (not entered_after or r[1] >= t0)]
        if kind == "fam":
            rows = [r for r in rows if r[3] == f]
        elif kind == "sis":
            rows = [r for r in rows if r[3] == f and r[2] != m["book"]]
        elif kind == "others":
            rows = [r for r in rows if r[3] != f]
        nw = sum(r[5] > thr for r in rows)
        ok = (len(rows) >= minn and nw >= share * len(rows) and nw >= k) if share is not None else nw >= k
        return None if ok else "rest after a loss"
    return rule


def score(name, rule, policy=None):
    by, ref = R.run(rule, policy=policy)
    sc = K.evaluate(by)
    row = {"name": name}
    for key in ("all36", "live10", "first18", "last18", "no_big_days", "real_costs"):
        row[key] = {q: sc[key][q] for q in ("end_rs", "trades", "lost", "deepest_fall_pct")}
    row["better"] = sc["days_better_than_four"]; row["worse"] = sc["days_worse_than_four"]
    row["ref_losers"] = sum(r["ret_pct"] <= 0 for r in ref); row["ref_winners"] = sum(r["ret_pct"] > 0 for r in ref)
    row["ref_big_winners"] = sum(r["ret_pct"] >= 30 for r in ref)
    return row, by, ref, sc


def cr(x):
    return f"{x / 1e7:9.2f}cr"


def show(r):
    a = r["all36"]
    return (f"{r['name'][:46]:46s} L{a['lost']:4d}/{a['trades']:3d} {cr(a['end_rs'])} fall{a['deepest_fall_pct']:6.1f} live {r['live10']['end_rs']:9,.0f} "
            f"f18 {cr(r['first18']['end_rs'])} l18 {cr(r['last18']['end_rs'])} nobig {r['no_big_days']['end_rs']:11,.0f} cost {cr(r['real_costs']['end_rs'])} "
            f"+{r['better']} -{r['worse']} ref L{r['ref_losers']} W{r['ref_winners']} big{r['ref_big_winners']}")
