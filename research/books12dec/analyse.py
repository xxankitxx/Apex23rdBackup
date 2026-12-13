"""12 Dec 2026: rank every book on the 36 counted days, then search which pool of books makes the account the most.

The account in the search is a plain mirror: when it is flat it takes the next trade any pool book triggers (pool order
breaks a tie on the same second), holds it until that book sells, and its return on the trade is the book's own. All-in,
compounded trade to trade and day to day, no whole-lot rounding, no charges. The finalists are then walked again by the
engine's own account walk with today's live rules (research/winners/system_report.account).

    py -3.13 research/books12dec/analyse.py   -> out/analysis.json"""
import itertools
import json
import os
import pickle
import sys
import time

ROOT = r"D:\ApexOptions"
sys.path.insert(0, ROOT); sys.path.insert(0, os.path.join(ROOT, "research", "winners"))
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "out")
NOW4 = ("ts_c20_9y", "spot_orb45", "apex_edge", "noise_brk")
TOPN = 28
MAXK = 4


def trig(t):
    return float(t.get("trigger_t") or t["t_in"])


def book_day(tr):
    c, lose = 1.0, 0
    for t in tr:
        r = float(t["ret_pct"]) / 100.0
        c *= 1.0 + r
        lose += r <= 0
    return 100.0 * (c - 1.0), len(tr), lose


def summ(per, days):
    """per: {day: (day %, trades, losing)}; days: the days to count, in order"""
    v = [per.get(d, (0.0, 0, 0)) for d in days]
    comp, peak, dd = 1.0, 1.0, 0.0
    for x in v:
        comp *= 1.0 + x[0] / 100.0
        peak = max(peak, comp); dd = min(dd, comp / peak - 1.0)
    n = sum(x[1] for x in v)
    srt = sorted(x[0] for x in v)
    xb = comp
    for b in srt[-2:]:
        xb /= 1.0 + b / 100.0
    return dict(median=round(srt[len(srt) // 2], 1), mult_x2=round(xb, 3), sum_x2=round(sum(srt[:-2]), 1),
                sum=round(sum(x[0] for x in v), 1), mult=round(comp, 3), n=n, lose=sum(x[2] for x in v),
                up=sum(x[0] > 0 for x in v), down=sum(x[0] < 0 for x in v), flat=sum(x[0] == 0 for x in v),
                worst=round(min(x[0] for x in v), 1), best=round(max(x[0] for x in v), 1), dd=round(100 * dd, 1), days=len(v))


def mirror(ev_by_book, names):
    """one day: ev_by_book[name] = [(trigger, t_out, ret)], names in priority order -> (day %, trades, losing, by-book)"""
    ev = sorted((e[0], i, e[1], e[2]) for i, n in enumerate(names) for e in ev_by_book.get(n, ()))
    free, c, k, lose, by = 0.0, 1.0, 0, 0, {}
    for tg, i, tout, r in ev:
        if tg < free:
            continue
        c *= 1.0 + r; k += 1; lose += r <= 0; free = tout
        by[names[i]] = by.get(names[i], 0) + 1
    return 100.0 * (c - 1.0), k, lose, by


def main():
    D = pickle.load(open(os.path.join(OUT, "trades.pkl"), "rb"))
    days = sorted(D)
    replay = [d for d in days if D[d]["src"] == "replay"]
    live = [d for d in days if D[d]["src"] == "live"]
    half1, half2 = days[:len(days) // 2], days[len(days) // 2:]
    names = sorted({b for d in days for b in D[d]["books"]})
    per = {b: {d: book_day(D[d]["books"][b]) for d in days if b in D[d]["books"]} for b in names}
    present = {b: [d for d in days if b in D[d]["books"]] for b in names}
    rank = []
    for b in names:
        pd = present[b]
        r = dict(book=b, all=summ(per[b], pd), replay=summ(per[b], [d for d in pd if d in replay]) if any(d in replay for d in pd) else None,
                 live=summ(per[b], [d for d in pd if d in live]) if any(d in live for d in pd) else None,
                 h1=summ(per[b], [d for d in pd if d in half1]) if any(d in half1 for d in pd) else None,
                 h2=summ(per[b], [d for d in pd if d in half2]) if any(d in half2 for d in pd) else None,
                 first=pd[0], ndays=len(pd))
        tr = [t for d in pd for t in D[d]["books"][b]]
        w = [float(t["ret_pct"]) for t in tr if float(t["ret_pct"]) > 0]; l = [float(t["ret_pct"]) for t in tr if float(t["ret_pct"]) <= 0]
        r["avg_win"] = round(sum(w) / len(w), 2) if w else None
        r["avg_loss"] = round(sum(l) / len(l), 2) if l else None
        r["hold_min"] = round(sum(float(t["t_out"]) - float(t["t_in"]) for t in tr) / len(tr) / 60.0, 1) if tr else None
        rank.append(r)
    rank.sort(key=lambda r: -r["all"]["mult"])

    # events per day per book for the mirror
    EV = {d: {b: [(trig(t), float(t["t_out"]), float(t["ret_pct"]) / 100.0) for t in tr] for b, tr in D[d]["books"].items()} for d in days}

    # near-copies: share of a book's entries (second, side) that a better-ranked kept book also made
    ent = {b: {(d, int(float(t["t_in"])) // 5, t["rr"]) for d in present[b] for t in D[d]["books"][b]} for b in names}
    full = [r["book"] for r in rank if r["ndays"] == len(days) or r["book"] in NOW4]
    kept, copies = [], {}
    for b in full:
        if not ent[b]:
            continue
        twin = next((k for k in kept if len(ent[b] & ent[k]) >= 0.8 * len(ent[b]) and len(ent[b] & ent[k]) >= 0.8 * len(ent[k])), None)
        if twin and b not in NOW4:
            copies.setdefault(twin, []).append(b)
        else:
            kept.append(b)
    cand = kept[:TOPN] + [b for b in NOW4 + ("c20_9y",) if b not in kept[:TOPN] and b in kept]
    print("candidates", len(cand), cand)

    def walk(pool, dd):
        p = {}
        for d in dd:
            x = mirror(EV[d], pool)
            p[d] = x[:3]
        return p

    def by_book(pool, dd):
        tot = {}
        for d in dd:
            for k, v in mirror(EV[d], pool)[3].items():
                tot[k] = tot.get(k, 0) + v
        return tot

    t0 = time.time()
    res = []
    for k in range(1, MAXK + 1):
        for pool in itertools.combinations(cand, k):
            p = walk(pool, days)
            s = summ(p, days)
            res.append((pool, s, summ(p, half1), summ(p, half2), summ(p, replay), summ(p, live)))
    print("pools", len(res), round(time.time() - t0, 1), "s")
    key = lambda x: -x[1]["mult"]
    res.sort(key=key)

    def pack(x):
        return dict(pool=list(x[0]), all=x[1], h1=x[2], h2=x[3], replay=x[4], live=x[5], by=by_book(x[0], days))

    bench = {}
    for nm, pool in (("now4", NOW4), ("c20_9y", ("c20_9y",)), ("ts_c20_9y", ("ts_c20_9y",))):
        p = walk(pool, days)
        bench[nm] = dict(pool=list(pool), all=summ(p, days), h1=summ(p, half1), h2=summ(p, half2), replay=summ(p, replay),
                         live=summ(p, live), by=by_book(pool, days), per={d: [round(p[d][0], 2), p[d][1], p[d][2]] for d in days})
    now_mult = bench["now4"]["all"]["mult"]

    # held-back checks: choose on one part, read on the other
    def chosen(i_fit, i_test, label):
        best = sorted(res, key=lambda x: -x[i_fit]["mult"])
        top = best[0]
        t10 = best[:10]
        return dict(label=label, pick=pack(top), fit=top[i_fit], test=top[i_test],
                    top10_test=[x[i_test]["mult"] for x in t10], top10_pools=[list(x[0]) for x in t10],
                    test_rank=1 + sum(1 for x in res if x[i_test]["mult"] > top[i_test]["mult"]), n=len(res),
                    bench_test={k: v["h1" if i_test == 2 else "h2" if i_test == 3 else "replay" if i_test == 4 else "live"] for k, v in bench.items()},
                    median_test=sorted(x[i_test]["mult"] for x in res)[len(res) // 2])
    held = [chosen(2, 3, "chosen on the first 18 days, read on the last 18"),
            chosen(3, 2, "chosen on the last 18 days, read on the first 18"),
            chosen(4, 5, "chosen on the 26 replayed days, read on the 10 live days")]

    # the finalists again, by the engine's own account walk with today's live rules
    import copy
    import system_report as SR
    from apex.engine import conductor as cond
    cond.REGIME_V2_FROM = cond.REGIME_V3_FROM = cond.REGIME_V4_FROM = "2026-10-01"
    def engine_walk(pool):
        p = {}
        for d in days:
            bk = {n: {"trades": copy.deepcopy(D[d]["books"][n])} for n in pool if n in D[d]["books"]}
            try:
                r = SR.account(d, bk, [n for n in pool if n in bk])
                tk = r["trades"]
                c = 1.0
                for t in tk:
                    c *= 1.0 + float(t["ret_pct"]) / 100.0
                p[d] = (100.0 * (c - 1.0), len(tk), sum(1 for t in tk if float(t["ret_pct"]) <= 0))
            except Exception as e:                       # noqa: BLE001
                p[d] = None; print("engine walk failed", d, pool, repr(e)[:200])
        if any(v is None for v in p.values()):
            return None
        return dict(all=summ(p, days), h1=summ(p, half1), h2=summ(p, half2), replay=summ(p, replay), live=summ(p, live))
    eng = {}
    for nm, pool in (("now4", NOW4), ("c20_9y", ("c20_9y",)), ("top", res[0][0]), ("top_x2", sorted(res, key=lambda x: -x[1]["mult_x2"])[0][0]),
                     ("top_sum", sorted(res, key=lambda x: -x[1]["sum"])[0][0])):
        eng[nm] = dict(pool=list(pool), walk=engine_walk(pool))
        print("engine", nm, pool, eng[nm]["walk"] and eng[nm]["walk"]["all"])

    best_by_k = {}
    for x in res:
        best_by_k.setdefault(len(x[0]), x)
    top = res[0]
    ptop = walk(top[0], days)
    out = dict(days=days, replay=replay, live=live, half1=half1, half2=half2, nbooks=len(names),
               ntrades=sum(len(tr) for d in days for tr in D[d]["books"].values()),
               rank=rank, cand=cand, copies=copies, npools=len(res),
               top=[pack(x) for x in res[:25]], best_by_k={k: pack(v) for k, v in best_by_k.items()},
               bench=bench, beat_now=sum(1 for x in res if x[1]["mult"] > now_mult),
               top_per={d: [round(ptop[d][0], 2), ptop[d][1], ptop[d][2]] for d in days},
               held=held, eng=eng,
               top_x2=[pack(x) for x in sorted(res, key=lambda x: -x[1]["mult_x2"])[:15]],
               top_sum=[pack(x) for x in sorted(res, key=lambda x: -x[1]["sum"])[:15]],
               top_live=[pack(x) for x in sorted(res, key=lambda x: -x[5]["mult"])[:10]],
               book_in_top=sorted(((b, sum(1 for x in res[:100] if b in x[0])) for b in cand), key=lambda z: -z[1]),
               daysrc={d: D[d]["src"] for d in days})
    json.dump(out, open(os.path.join(OUT, "analysis.json"), "w"), indent=1)
    print("NOW4", bench["now4"]["all"]); print("c20_9y", bench["c20_9y"]["all"])
    for x in res[:8]:
        print(x[0], x[1]["mult"], x[1]["n"], "h1", x[2]["mult"], "h2", x[3]["mult"], "live", x[5]["mult"])
    for h in held:
        print(h["label"], h["pick"]["pool"], "fit", h["fit"]["mult"], "test", h["test"]["mult"], "rank", h["test_rank"], "/", h["n"], "median", h["median_test"], {k: v["mult"] for k, v in h["bench_test"].items()})
    for x in sorted(res, key=lambda x: -x[1]["mult_x2"])[:6]:
        print("x2", x[0], x[1]["mult_x2"], x[1]["mult"], x[1]["sum"], x[1]["median"], "live", x[5]["mult"])
    print("now4 x2", bench["now4"]["all"]["mult_x2"], bench["now4"]["all"]["median"], "c20_9y x2", bench["c20_9y"]["all"]["mult_x2"])
    bd = sorted(days, key=lambda d: -bench["now4"]["per"][d][0])[:4]; print("now4 best days", [(d, bench["now4"]["per"][d]) for d in bd])
    for r in rank[:15]:
        print(r["book"], r["all"]["mult"], r["all"]["sum"], r["all"]["n"], r["all"]["lose"], "replay", r["replay"] and r["replay"]["mult"], "live", r["live"] and r["live"]["mult"])


if __name__ == "__main__":
    main()
