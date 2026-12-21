"""a07 run 1: half-hour measurement of every book and family; schedules built by 'paper' rules (no search)."""
import sys, json, os, csv, time
MODE = sys.argv[1]
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from sched import *
t0 = time.time()
SETS = {"first18": K.H1, "last18": K.H2, "live10": K.LIVE, "all36": K.DAYS}
base = K.evaluate(K.four_days()); print(K.line("today's four", base), flush=True)

# ---------- part 1: half-hour table ----------
def stat(xs):
    n = len(xs)
    return {"n": n, "lost": sum(x <= 0 for x in xs), "avg": round(sum(xs) / n, 2) if n else None, "sum": round(sum(xs), 1)}

cell = {}   # (set, book, halfhour) -> [ret]
for sn, dl in SETS.items():
    for d in dl:
        for t in K.trades(d):
            cell.setdefault((sn, t["book"], widx(HALF, tod(t["_tr"]))), []).append(float(t["ret_pct"]))
HL = wlabels(HALF)
with open(os.path.join(HERE, "halfhour_books.csv"), "w", newline="") as f:
    w = csv.writer(f); w.writerow(["book", "family", "half_hour"] + [f"{s}_{k}" for s in ("first18", "last18", "live10") for k in ("trades", "lost", "avg_pct")])
    for b in K.BOOKS:
        for i, h in enumerate(HL):
            r = [b, fam(b), h]
            for s in ("first18", "last18", "live10"):
                st = stat(cell.get((s, b, i), [])); r += [st["n"], st["lost"], st["avg"]]
            w.writerow(r)
FAMS = sorted({fam(b) for b in K.BOOKS})
famcell = {}
for (s, b, i), xs in cell.items():
    famcell.setdefault((s, fam(b), i), []).extend(xs)
famtab = {}
with open(os.path.join(HERE, "halfhour_families.csv"), "w", newline="") as f:
    w = csv.writer(f); w.writerow(["family", "books", "half_hour"] + [f"{s}_{k}" for s in ("first18", "last18", "live10") for k in ("trades", "lost", "avg_pct")])
    for fm in FAMS:
        nb = sum(fam(b) == fm for b in K.BOOKS)
        for i, h in enumerate(HL):
            r = [fm, nb, h]
            for s in ("first18", "last18", "live10"):
                st = stat(famcell.get((s, fm, i), [])); r += [st["n"], st["lost"], st["avg"]]; famtab[f"{fm}|{h}|{s}"] = st
            w.writerow(r)
print("\nFAMILIES by half-hour: avg trade % (trades/lost) first18 | last18 | live10")
for fm in FAMS:
    print(fm, sum(fam(b) == fm for b in K.BOOKS), "books")
    for i, h in enumerate(HL):
        ss = [stat(famcell.get((s, fm, i), [])) for s in ("first18", "last18", "live10")]
        print("   ", h, " | ".join(f"{str(x['avg']):>7s} ({x['n']:4d}/{x['lost']:4d})" for x in ss))
print("\nTODAY'S FOUR, each alone on paper, by half-hour: avg % (trades/lost) first18 | last18 | live10")
fourtab = {}
for b in FOUR:
    print(b)
    for i, h in enumerate(HL):
        ss = [stat(cell.get((s, b, i), [])) for s in ("first18", "last18", "live10")]
        fourtab[f"{b}|{h}"] = dict(zip(("first18", "last18", "live10"), ss))
        print("   ", h, " | ".join(f"{str(x['avg']):>7s} ({x['n']:3d}/{x['lost']:3d})" for x in ss))
# the four INSIDE the account
print("\nTODAY'S FOUR inside the account (the trades the account took), 4 windows: avg % (trades/lost) first18 | last18 | live10")
E4 = WINSETS["4w"]; acct4 = {}
for b in FOUR + ["ALL"]:
    for i, h in enumerate(wlabels(E4)):
        ss = []
        for s in ("first18", "last18", "live10"):
            xs = [float(t["ret_pct"]) for d in SETS[s] for t in K.four_days()[d] if (b == "ALL" or t["src"] == b) and widx(E4, tod(t["trigger_t"])) == i]
            ss.append(stat(xs))
        acct4[f"{b}|{h}"] = dict(zip(("first18", "last18", "live10"), ss))
        print(f"  {b:11s} {h}", " | ".join(f"{str(x['avg']):>7s} ({x['n']:3d}/{x['lost']:3d})" for x in ss))

# does it repeat?  cells (book, half-hour) with >= 5 trades in both halves
def rank(v):
    o = sorted(range(len(v)), key=lambda i: v[i]); r = [0] * len(v)
    for k, i in enumerate(o): r[i] = k
    return r
def corr(a, b):
    n = len(a); ma, mb = sum(a) / n, sum(b) / n
    sa = sum((x - ma) ** 2 for x in a) ** .5; sb = sum((x - mb) ** 2 for x in b) ** .5
    return sum((x - ma) * (y - mb) for x, y in zip(a, b)) / (sa * sb) if sa and sb else 0.0
rep = {}
for nm, edges in (("half-hours", HALF), ("4 windows", E4)):
    cc = {}
    for s in ("first18", "last18"):
        for d in SETS[s]:
            for t in K.trades(d):
                cc.setdefault((t["book"], widx(edges, tod(t["_tr"]))), {}).setdefault(s, []).append(float(t["ret_pct"]))
    pr = [(k, sum(v["first18"]) / len(v["first18"]), sum(v["last18"]) / len(v["last18"])) for k, v in cc.items()
          if len(v.get("first18", [])) >= 5 and len(v.get("last18", [])) >= 5]
    a = [p[1] for p in pr]; b = [p[2] for p in pr]
    pos = [p for p in pr if p[1] > 0]; neg = [p for p in pr if p[1] <= 0]
    top = sorted(pr, key=lambda p: -p[1])[:max(1, len(pr) // 10)]; bot = sorted(pr, key=lambda p: p[1])[:max(1, len(pr) // 10)]
    # within-book: does a book's BEST window of the first half stay its best?
    byb = {}
    for (bk_, w_), x, y in pr: byb.setdefault(bk_, []).append((w_, x, y))
    same = [max(v, key=lambda r: r[1])[0] == max(v, key=lambda r: r[2])[0] for v in byb.values() if len(v) >= 3]
    wc = [corr(rank([r[1] for r in v]), rank([r[2] for r in v])) for v in byb.values() if len(v) >= 4]
    rep[nm] = {"cells": len(pr), "rank_correlation_first18_vs_last18": round(corr(rank(a), rank(b)), 3),
               "earning_in_first18": len(pos), "of_those_earning_in_last18": sum(p[2] > 0 for p in pos),
               "losing_in_first18": len(neg), "of_those_earning_in_last18_": sum(p[2] > 0 for p in neg),
               "top_tenth_first18_avg_then": [round(sum(p[1] for p in top) / len(top), 2), round(sum(p[2] for p in top) / len(top), 2)],
               "bottom_tenth_first18_avg_then": [round(sum(p[1] for p in bot) / len(bot), 2), round(sum(p[2] for p in bot) / len(bot), 2)],
               "all_cells_avg_last18": round(sum(b) / len(b), 2),
               "books_whose_best_window_repeats": [sum(same), len(same)], "mean_within_book_rank_corr": round(sum(wc) / len(wc), 3) if wc else None}
    print("\nREPEAT", nm, rep[nm])
json.dump({"families": famtab, "four_alone": fourtab, "four_in_account_4w": acct4, "repeat": rep}, open(os.path.join(HERE, "halfhour_summary.json"), "w"), indent=1)
print("part 1", round(time.time() - t0), "s", flush=True)

# ---------- part 2: paper-rule schedules ----------
def wstats(train, edges):
    g = {}
    for d in train:
        for t in K.trades(d):
            g.setdefault((t["book"], widx(edges, tod(t["_tr"]))), []).append(float(t["ret_pct"]))
    return g
def astats(train, edges):      # the four inside the account
    g = {}
    for d in train:
        for t in K.four_days()[d]:
            g.setdefault((t["src"], widx(edges, tod(t["trigger_t"]))), []).append(float(t["ret_pct"]))
    return g

rows = []; keep = {}
def add(name, kind, wset, train, edges, lists, plain=False):
    if any(not l for l in lists):
        lists = [l or list(FOUR) for l in lists]        # never an empty window: the account trades all day
    r, by, sc = card(name, kind, wset, train, edges, lists, plain)
    rows.append(r); keep[name] = (by, r); print(short(r), flush=True)

r0, by0, _ = card("today's four (no clock)", "baseline", "-", "-", WINSETS["4w"], [list(FOUR)] * 4); rows.append(r0); print(short(r0))
TR = {"first18": K.H1, "all36": K.DAYS, "last18(reverse)": K.H2}; TR = {MODE: TR[MODE]}
for tn, train in TR.items():
    for wn, edges in WINSETS.items():
        nW = len(edges) - 1; g = wstats(train, edges); ga = astats(train, edges)
        avg = lambda b, w, G=g: (sum(G[(b, w)]) / len(G[(b, w)])) if G.get((b, w)) else None
        n_ = lambda b, w, G=g: len(G.get((b, w), []))
        # A: today's four only, a member in or out per window
        for cn, G, thr, mn in (("alone>0", g, 0.0, 3), ("alone>0,n>=8", g, 0.0, 8), ("acct>0", ga, 0.0, 3), ("acct>0,n>=6", ga, 0.0, 6)):
            L = [[b for b in FOUR if not (n_(b, w, G) >= mn and avg(b, w, G) <= thr)] for w in range(nW)]
            add(f"A four in/out [{cn}] {wn} built {tn}", "A four in/out, paper rule", wn, tn, edges, L)
        L = [sorted([b for b in FOUR if not (n_(b, w) >= 3 and avg(b, w) <= 0)], key=lambda b: -(avg(b, w) or 0)) for w in range(nW)]
        add(f"A four in/out+order by avg {wn} built {tn}", "A four in/out + order, paper rule", wn, tn, edges, L)
        L = [sorted(FOUR, key=lambda b: -(avg(b, w) if avg(b, w) is not None else -99)) for w in range(nW)]
        add(f"A four order-only by avg {wn} built {tn}", "A four, order only", wn, tn, edges, L)
        if wn in ("13w", "2w@11:00", "2w@13:30"):
            continue
        # B: the four + one outside book per window
        out = [b for b in K.BOOKS if b not in V4]
        for cn, f_ in (("sum", lambda b, w: sum(g.get((b, w), [0])) if n_(b, w) >= 8 else -1e9),
                       ("avg,n>=8", lambda b, w: avg(b, w) if n_(b, w) >= 8 else -1e9),
                       ("avg,n>=15", lambda b, w: avg(b, w) if n_(b, w) >= 15 else -1e9),
                       ("winrate,n>=8", lambda b, w: (sum(x > 0 for x in g[(b, w)]) / n_(b, w), avg(b, w)) if n_(b, w) >= 8 else (-1, -1))):
            pick = [max(out, key=lambda b: f_(b, w)) for w in range(nW)]
            add(f"B four+1 last [{cn}] {wn} built {tn}", "B four + one outside book per window (after the four)", wn, tn, edges, [FOUR + [p] for p in pick])
            if cn == "avg,n>=8":
                add(f"B four+1 first [{cn}] {wn} built {tn}", "B one outside book per window ahead of the four", wn, tn, edges, [[p] + FOUR for p in pick])
            if cn == "avg,n>=8":       # outside book from a family the four do not hold
                o2 = [b for b in out if fam(b) not in ("Leader family", "Pullback family", "Opening-range family", "Breakout book")]
                pick2 = [max(o2, key=lambda b: f_(b, w)) for w in range(nW)]
                add(f"B four+1 last other-family [{cn}] {wn} built {tn}", "B four + one outside book of another family", wn, tn, edges, [FOUR + [p] for p in pick2])
        # C: the best three books per window
        for cn, f_ in (("sum", lambda b, w: sum(g.get((b, w), [0])) if n_(b, w) >= 8 else -1e9),
                       ("avg,n>=8", lambda b, w: avg(b, w) if n_(b, w) >= 8 else -1e9),
                       ("avg,n>=15", lambda b, w: avg(b, w) if n_(b, w) >= 15 else -1e9),
                       ("winrate,n>=8", lambda b, w: (sum(x > 0 for x in g[(b, w)]) / n_(b, w)) if n_(b, w) >= 8 else -1)):
            L = [sorted(K.BOOKS, key=lambda b: f_(b, w), reverse=True)[:3] for w in range(nW)]
            add(f"C best3 [{cn}] {wn} built {tn}", "C best three books per window", wn, tn, edges, L)
            if cn == "avg,n>=8":
                add(f"C best3 plain [{cn}] {wn} built {tn}", "C best three per window, no live rule", wn, tn, edges, L, plain=True)
                L2 = []
                for w in range(nW):
                    l = []
                    for b in sorted(K.BOOKS, key=lambda b: f_(b, w), reverse=True):
                        if fam(b) == "other shadow book" or fam(b) not in [fam(x) for x in l]:
                            l.append(b)
                        if len(l) == 3: break
                    L2.append(l)
                add(f"C best3 one-per-family [{cn}] {wn} built {tn}", "C best three per window, different families", wn, tn, edges, L2)
    print("built", tn, round(time.time() - t0), "s", flush=True)
json.dump(rows, open(os.path.join(HERE, f"summary_run1_{MODE[:6]}.json"), "w"), indent=1, default=str)
print("done", round(time.time() - t0), "s", len(rows), "variants")
