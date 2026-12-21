"""every variant tried, written to summary.json (appended batch by batch).  py -3.13 sweep.py <batch>"""
import json, os, sys, time, lib
from lib import R
OUT = os.path.join(lib.HERE, "summary.json")
ge = lambda k, v: (lambda o: o[k] is not None and o[k] >= v)
le = lambda k, v: (lambda o: o[k] is not None and o[k] <= v)
flag = lambda k: (lambda o: bool(o[k]))
OR = lambda *fs: (lambda o: any(f(o) for f in fs))
AND = lambda *fs: (lambda o: all(f(o) for f in fs))
V = {}   # name -> kwargs


def add(name, **kw): V[name] = kw


def batch_plain():
    for m in (15, 30, 45, 60, 75, 90, 120, 180, 400):
        add(f"plain rest {m} side", minutes=m)
    for m in (30, 60, 120):
        add(f"plain rest {m} either side", minutes=m, same_side=False)


def batch_release(Ms=(60, 120, 400)):
    for m in Ms:
        P = f"rest {m}, lifted if "
        for x in (0, 5, 10, 15, 20, 30, 50): add(P + f"index {x}+ pts past the loser's entry", minutes=m, rel=ge("mv_in", x))
        for x in (10, 20, 30, 40, 50): add(P + f"index {x}+ pts in favour since the loss", minutes=m, rel=ge("mv_out", x))
        for y in (-2, 0, 2, 5, 10): add(P + f"lost option's bid {y}%+ vs its entry", minutes=m, rel=ge("bid_rec", y))
        for s in (0.0001, 0.1, 0.2, 0.3): add(P + f"new signal stronger by {s:g}+", minutes=m, rel=ge("dS", s))
        add(P + "another family won that side in the account", minutes=m, rel=flag("acct_win"))
        add(P + "another of the four won that side on paper", minutes=m, rel=flag("four_win"))
        for e in (0, 2, 5, 8, 10, 12, 15, 20, 30): add(P + f"index within {e} pts of the day's high/low", minutes=m, rel=le("from_ext", e))


def batch_combo(Ms=(60, 120, 400)):
    for m in Ms:
        P = f"rest {m}, lifted if "
        for e in (5, 10):
            for x in (0, 10, 20):
                add(P + f"within {e} of high/low AND {x}+ past entry", minutes=m, rel=AND(le("from_ext", e), ge("mv_in", x)))
                add(P + f"within {e} of high/low OR {x + 20}+ past entry", minutes=m, rel=OR(le("from_ext", e), ge("mv_in", x + 20)))
            for w in (5, 10, 15): add(P + f"within {e} of high/low, after {w}+ min", minutes=m, rel=AND(le("from_ext", e), ge("mins", w)))
            add(P + f"within {e} of high/low AND bid back at entry", minutes=m, rel=AND(le("from_ext", e), ge("bid_rec", 0)))
            add(P + f"within {e} of high/low OR stronger by 0.2", minutes=m, rel=OR(le("from_ext", e), ge("dS", 0.2)))
            add(P + f"within {e} of high/low OR another family won", minutes=m, rel=OR(le("from_ext", e), flag("acct_win")))
            add(P + f"within {e} of high/low AND loss was small (>-8%)", minutes=m, rel=AND(le("from_ext", e), ge("loss_pct", -8)))
        for x in (10, 20, 30):
            add(P + f"{x}+ past entry AND bid back at entry", minutes=m, rel=AND(ge("mv_in", x), ge("bid_rec", 0)))
            add(P + f"{x}+ past entry AND stronger signal", minutes=m, rel=AND(ge("mv_in", x), ge("dS", 0.0001)))
            add(P + f"{x}+ past entry, after 10+ min", minutes=m, rel=AND(ge("mv_in", x), ge("mins", 10)))
            add(P + f"{x}+ past entry AND never 30+ against since", minutes=m, rel=AND(ge("mv_in", x), ge("worst_since", -30)))


def batch_extend():
    for m in (30, 60):
        for mx in (90, 120, 180, 400):
            if mx <= m: continue
            P = f"rest {m}, goes on to {mx} while "
            for y in (0, 20, 40, 60): add(P + f"index {y}+ pts against since the loss", minutes=m, ext=le("mv_out", -y), ext_max=mx)
            for y in (20, 40): add(P + f"index {y}+ pts short of the loser's entry", minutes=m, ext=le("mv_in", -y), ext_max=mx)
            for y in (-10, -25, -40): add(P + f"lost option's bid {y}% or worse vs entry", minutes=m, ext=le("bid_rec", y), ext_max=mx)
            for e in (50, 100): add(P + f"index {e}+ pts from the day's high/low", minutes=m, ext=ge("from_ext", e), ext_max=mx)
    # both: early release + extension
    for e in (5, 10):
        for mx in (120, 180):
            for y in (20, 40):
                add(f"rest 60, lifted within {e} of high/low; goes on to {mx} while {y}+ against", minutes=60, rel=le("from_ext", e), ext=le("mv_out", -y), ext_max=mx)


def batch_either():
    for m in (60, 120):
        P = f"rest {m} either side, same side lifted if "
        for e in (5, 10, 15): add(P + f"within {e} of high/low", minutes=m, same_side=False, rel=le("from_ext", e))
        for x in (10, 20, 30): add(P + f"{x}+ past entry", minutes=m, same_side=False, rel=ge("mv_in", x))
        add(P + "bid back at entry", minutes=m, same_side=False, rel=ge("bid_rec", 0))


def batch_fine():
    for m in (45, 60, 75, 90):
        P = f"rest {m}, lifted if "
        for x in (15, 20, 25, 30, 35):
            if m != 60 or x in (15, 25, 35): add(P + f"index {x}+ pts in favour since the loss", minutes=m, rel=ge("mv_out", x))
            for e in (5, 10, 15):
                add(P + f"{x}+ in favour since the loss OR within {e} of high/low", minutes=m, rel=OR(ge("mv_out", x), le("from_ext", e)))
            add(P + f"{x}+ in favour since the loss AND within 60 of high/low", minutes=m, rel=AND(ge("mv_out", x), le("from_ext", 60)))
            add(P + f"{x}+ in favour since the loss AND {x - 20}+ past entry", minutes=m, rel=AND(ge("mv_out", x), ge("mv_in", x - 20)))
            add(P + f"{x}+ in favour since the loss, after 10+ min", minutes=m, rel=AND(ge("mv_out", x), ge("mins", 10)))
        if m != 60:
            for e in (5, 10, 15): add(P + f"index within {e} pts of the day's high/low", minutes=m, rel=le("from_ext", e))


BATCH = {"fine": batch_fine, "plain": batch_plain, "rel60": lambda: batch_release((60,)), "rel120": lambda: batch_release((120,)), "rel400": lambda: batch_release((400,)),
         "rel30_90": lambda: batch_release((30, 90)), "combo60": lambda: batch_combo((60,)), "combo120": lambda: batch_combo((120,)), "combo400": lambda: batch_combo((400,)),
         "extend": batch_extend, "either": batch_either}


def build(names=None):
    V.clear()
    for k in (names or BATCH): BATCH[k]()
    return dict(V)


if __name__ == "__main__":
    t0 = time.time(); build(sys.argv[1:])
    done = json.load(open(OUT, encoding="utf-8")) if os.path.exists(OUT) else {"note": "every variant tried by a04_release; money in rupees; ref_ = signals the rule refused", "variants": {}}
    for name, kw in V.items():
        log = []; by, ref = R.run(lib.make_rule(log=log, **kw)); r = lib.figures(by, ref)
        r["released"] = sum(o["what"] == "released" for o in log); r["released_winners"] = sum(o["what"] == "released" and o["ret"] > 0 for o in log)
        r["extended"] = sum(o["what"] == "extended" for o in log)
        done["variants"][name] = r; print(f"{r['all36']/1e7:7.1f}cr L{r['lost']}/{r['trades']} live {r['live10']/1e5:5.2f}L h1 {r['first18']/1e5:6.1f}L h2 {r['last18']/1e5:6.1f}L nobig {r['no_big']/1e5:6.1f}L cost {r['costs']/1e5:6.1f}L ref L{r['ref_losers']} W{r['ref_winners']} big{r['ref_big_winners']} rel {r['released']}/{r['released_winners']}w | {name}", flush=True)
    done["count"] = len(done["variants"])
    json.dump(done, open(OUT, "w", encoding="utf-8"), indent=1)
    print("variants so far", done["count"], round(time.time() - t0), "s")
