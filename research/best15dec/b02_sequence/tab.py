import json, facts as F
R = F.table()
print(len(R), {c: sum(r["cls"] == c for r in R) for c in "LWG"}, "unclosed-prior", sum(r["open_closed_gap"] for r in R))
def show(name, key, rows=R, minn=3):
    d = {}
    for r in rows:
        k = key(r)
        if k is None: k = "na"
        d.setdefault(k, [0, 0, 0, 0.0]); d[k]["LWG".index(r["cls"])] += 1; d[k][3] += r["ret"]
    print("==", name)
    for k in sorted(d, key=str):
        l, w, g, s = d[k]
        if l + w + g >= minn: print(f"   {str(k):28s} L{l:3d} W{w:3d} G{g:3d}  lost {100*l/(l+w+g):3.0f}%  sum {s:7.1f}")
def cut(v, edges):
    if v is None: return None
    for e in edges:
        if v < e: return "<%g" % e
    return ">=%g" % edges[-1]
show("book", lambda r: r["book"])
show("book x side", lambda r: r["book"] + r["side"])
show("n_day", lambda r: min(r["n_day"], 9))
show("book x n_book", lambda r: r["book"] + str(min(r["n_book"], 5)))
show("book x n_book_side", lambda r: r["book"] + str(min(r["n_book_side"], 4)))
show("n_side", lambda r: min(r["n_side"], 6))
show("hour", lambda r: int(r["hr"] * 2) / 2)
show("book x hour", lambda r: r["book"] + " %02d" % int(r["hr"]))
show("book x side x hour", lambda r: r["book"] + r["side"] + " %02d" % int(r["hr"]))
show("flip", lambda r: r["flip"])
show("book x flip", lambda r: r["book"] + str(r["flip"]))
show("flip x p_win", lambda r: (str(r["flip"]), str(r["p_win"])))
show("book x flip x p_win", lambda r: (r["book"], str(r["flip"]), str(r["p_win"])))
show("gap", lambda r: cut(r["gap"], [1, 3, 5, 10, 20, 40, 90]))
show("gap x p_win", lambda r: (cut(r["gap"], [2, 5, 10, 20, 40, 90]), str(r["p_win"])))
show("gap x flip", lambda r: (cut(r["gap"], [2, 5, 10, 20, 40, 90]), str(r["flip"])))
show("day_pct", lambda r: cut(r["day_pct"], [-20, -10, -5, 0, 0.0001, 5, 10, 20, 40, 80]))
show("book x day_pct", lambda r: (r["book"], cut(r["day_pct"], [-10, 0, 0.0001, 10, 30])))
show("from_peak", lambda r: cut(r["from_peak"], [-20, -10, -5, -0.0001]))
show("streak", lambda r: max(-4, min(4, r["streak"])))
show("wins so far", lambda r: min(r["wins"], 5)); show("losses so far", lambda r: min(r["losses"], 5))
show("book after book", lambda r: r["book"] + "<" + r["p_book"])
show("book after book result", lambda r: r["book"] + "<" + r["p_book"] + ("w" if r["p_win"] else "l" if r["p_win"] is not None else ""))
show("p_same_strike", lambda r: r["p_same_strike"])
show("ever_same_strike", lambda r: r["ever_same_strike"])
show("ever_same_strike x book", lambda r: (r["book"], r["ever_same_strike"]))
show("s_vs_exit (same strike, same side)", lambda r: cut(r["s_vs_exit"], [-20, -10, -3, 0, 3, 10, 20]))
show("s_vs_entry", lambda r: cut(r["s_vs_entry"], [-20, -10, 0, 10, 20, 40]))
show("s_win x s_vs_exit>0", lambda r: None if r["s_vs_exit"] is None else (str(r["s_win"]), r["s_vs_exit"] > 0))
show("s_strike_move", lambda r: None if r["s_strike_move"] is None else max(-150, min(150, r["s_strike_move"])))
show("s_win", lambda r: r["s_win"]); show("s_gap x s_win", lambda r: (cut(r["s_gap"], [5, 15, 30, 60, 120]), str(r["s_win"])))
show("o_win", lambda r: r["o_win"]); show("book x o_win", lambda r: (r["book"], str(r["o_win"])))
show("book x o_win x o_flip", lambda r: (r["book"], str(r["o_win"]), str(r["o_flip"])))
show("o_prem (own last same contract)", lambda r: cut(r["o_prem"], [-20, 0, 20, 50]))
show("o_gap", lambda r: cut(r["o_gap"], [5, 15, 30, 60, 120]))
show("p_ret", lambda r: cut(r["p_ret"], [-10, -5, 0, 5, 10, 20, 40]))
show("p_hold", lambda r: cut(r["p_hold"], [2, 5, 10, 20, 30]))
show("p_hold x p_win", lambda r: (cut(r["p_hold"], [3, 10, 25]), str(r["p_win"])))
json.dump(R, open("facts_table.json", "w"), indent=0, default=str)
