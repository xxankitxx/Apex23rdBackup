import os, seqkit as kit
P = {}
BOOKS = ["L", "B", "P", "O"]
part = os.environ["PART"]
if part == "a":   # quick re-entries and gaps since the last close
    for g in (1, 2, 3, 5, 10):
        P["quick_lt%g" % g] = lambda f, g=g: f["gap"] is not None and f["gap"] < g
        P["quick_lt%g_sameside" % g] = lambda f, g=g: f["gap"] is not None and f["gap"] < g and not f["flip"]
        P["quick_lt%g_flip" % g] = lambda f, g=g: f["gap"] is not None and f["gap"] < g and f["flip"]
        P["quick_lt%g_afterloss" % g] = lambda f, g=g: f["gap"] is not None and f["gap"] < g and f["p_win"] is False
        P["quick_lt%g_afterwin" % g] = lambda f, g=g: f["gap"] is not None and f["gap"] < g and f["p_win"]
    for a, b in ((30, 60), (40, 60), (40, 75), (40, 90), (45, 90), (50, 90), (60, 90), (40, 120), (30, 90)):
        P["gap%g_%g_pwin" % (a, b)] = lambda f, a=a, b=b: f["p_win"] and a <= f["gap"] < b
        for bk in ("L", "B", "P"):
            P["%s_gap%g_%g_pwin" % (bk, a, b)] = lambda f, a=a, b=b, bk=bk: f["book"] == bk and f["p_win"] and a <= f["gap"] < b
if part == "b":   # book X after book Y's result
    for x in BOOKS:
        for y in BOOKS + ["F"]:
            for w in (True, False):
                P["%s_after_%s_%s" % (x, y, "win" if w else "loss")] = lambda f, x=x, y=y, w=w: f["book"] == x and f["p_book"] == y and f["p_win"] == w
                for fl in (True, False):
                    P["%s_after_%s_%s_%s" % (x, y, "win" if w else "loss", "flip" if fl else "same")] = lambda f, x=x, y=y, w=w, fl=fl: f["book"] == x and f["p_book"] == y and f["p_win"] == w and f["flip"] == fl
if part == "c":   # the day's money so far and trade numbers, per book
    for bk in BOOKS:
        for th in (5, 10, 20, 30, 50, 80):
            P["%s_dayup%g" % (bk, th)] = lambda f, bk=bk, th=th: f["book"] == bk and f["day_pct"] >= th
        for th in (-3, -5, -10, -15, -20):
            P["%s_daydown%g" % (bk, th)] = lambda f, bk=bk, th=th: f["book"] == bk and f["day_pct"] <= th
        for lo, hi in ((0.0001, 10), (5, 20), (10, 20), (10, 30), (10, 40), (20, 40), (-10, -5), (-10, -0.0001), (-5, -0.0001)):
            P["%s_day%g_%g" % (bk, lo, hi)] = lambda f, bk=bk, lo=lo, hi=hi: f["book"] == bk and lo <= f["day_pct"] < hi
        for n in (2, 3, 4, 5):
            P["%s_max%d_aday" % (bk, n - 1)] = lambda f, bk=bk, n=n: f["book"] == bk and f["n_book"] >= n
            P["%s_no_trade%d" % (bk, n)] = lambda f, bk=bk, n=n: f["book"] == bk and f["n_book"] == n
            P["%s_not_as_day_trade%d" % (bk, n)] = lambda f, bk=bk, n=n: f["book"] == bk and f["n_day"] == n
        P["%s_not_first_of_day" % bk] = lambda f, bk=bk: f["book"] == bk and f["n_day"] == 1
        for pk in (-5, -10, -20):
            P["%s_frompeak%g" % (bk, pk)] = lambda f, bk=bk, pk=pk: f["book"] == bk and f["from_peak"] <= pk
if part == "d":   # re-entry on the same contract; price against the last exit / own winner
    for bk in [None] + BOOKS:
        nm = bk or "any"; ok = lambda f, bk=bk: bk is None or f["book"] == bk
        for th in (0, 3, 5, 10, 20):
            P["%s_reentry_dearer%g" % (nm, th)] = lambda f, ok=ok, th=th: ok(f) and f["s_vs_exit"] is not None and f["s_vs_exit"] > th
            P["%s_reentry_dearer%g_afterwin" % (nm, th)] = lambda f, ok=ok, th=th: ok(f) and f["s_vs_exit"] is not None and f["s_vs_exit"] > th and f["s_win"]
            P["%s_reentry_dearer%g_afterloss" % (nm, th)] = lambda f, ok=ok, th=th: ok(f) and f["s_vs_exit"] is not None and f["s_vs_exit"] > th and not f["s_win"]
            P["%s_reentry_cheaper%g" % (nm, th)] = lambda f, ok=ok, th=th: ok(f) and f["s_vs_exit"] is not None and f["s_vs_exit"] < -th
            P["%s_reentry_cheaper%g_afterwin" % (nm, th)] = lambda f, ok=ok, th=th: ok(f) and f["s_vs_exit"] is not None and f["s_vs_exit"] < -th and f["s_win"]
        P["%s_own_winner_dearer" % nm] = lambda f, ok=ok: ok(f) and f["o_win"] and f["o_prem"] is not None and f["o_prem"] > 0
        P["%s_own_winner_cheaper" % nm] = lambda f, ok=ok: ok(f) and f["o_win"] and f["o_prem"] is not None and f["o_prem"] <= 0
        P["%s_prev_same_contract" % nm] = lambda f, ok=ok: ok(f) and f["p_same_strike"]
        for mv in (100, 150):
            P["%s_strike_chase%d" % (nm, mv)] = lambda f, ok=ok, mv=mv: ok(f) and f["s_strike_move"] is not None and f["s_strike_move"] >= mv
            P["%s_strike_back%d" % (nm, mv)] = lambda f, ok=ok, mv=mv: ok(f) and f["s_strike_move"] is not None and f["s_strike_move"] <= -mv
print(part, len(P), "variants")
kit.sweep2("3" + part, P, int(os.environ.get("LO", 0)), int(os.environ.get("HI", 10**9)))
