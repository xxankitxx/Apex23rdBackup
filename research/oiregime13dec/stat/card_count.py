"""Counts the statistician's base readings over the 257 trades and writes card.json (13 Dec 2026).

    set PYTHONIOENCODING=utf-8
    py -3.13 research/oiregime13dec/stat/card_count.py

Reads research/oiregime13dec/out/mm_entry.pkl only. Bins and cut points live in card.py (chosen on discovery days).
"""
import json
import os
import pickle
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import card  # noqa: E402

SPLIT = "2026-11-20"
MIN_N = 8          # a bin with fewer trades than this in either set is called thin
GAP = 10.0         # losers' share must differ from the base by this many in 100, in both sets, to be called different

LABELS = {
    "book": {"ts_c20_9y": "Leader", "apex_edge": "Pullback", "spot_orb45": "Opening range", "noise_brk": "Breakout"},
    "week": {"first_day": "first day of the option's week", "mid_week": "a middle day of the week", "expiry": "expiry day"},
    "clock": {"first_half_hour": "first half hour (to 09:45)", "morning": "09:45 to 11:15", "after_1115": "after 11:15"},
    "price": {"cheap": "cheap, up to ₹120", "middle": "₹120 to ₹180", "dear": "dear, above ₹180"},
}
HOW = {
    "book": "The name of the book that gave the trade; nothing is measured.",
    "week": "From the calendar: expiry day if the option expires today, first day if the record of what writers "
            "were paid started today, otherwise a middle day.",
    "clock": "The clock time of the last closed minute before the entry.",
    "price": "The rupees paid for one option at entry.",
}
TITLES = {"book": "Which book gave it", "week": "Where in the expiry week", "clock": "Time of day", "price": "Price paid"}
NOTES = {
    "book": "This is the base, and no book stands apart from the account's ordinary record on both sets of days. "
            "The Leader loses about half its trades on both (34 of 74 | 29 of 55) and earns through the size of its "
            "winners. The Breakout lost 20 of 33 on the discovery days and 5 of 18 on the held-back days: even a "
            "book's own record moves this much between two stretches of days.",
    "week": "The first day of the option's week had more losers on the discovery days (23 of 38) but not on the "
            "held-back days (9 of 22), so it is not a warning. Expiry day gave large sums on both sets with an "
            "ordinary share of losers, and nearly all of those trades are the Leader's.",
    "clock": "Only the first half hour looks different, and only on the held-back days (15 trades, 1 lost, +230; on "
             "the discovery days 15 of 31 lost). That is where the other desks' pictures are still blind. The rest "
             "of the day matches the base on both sets.",
    "price": "Price paid is mostly the expiry week again: cheap options are expiry-day trades, dear ones come early "
             "in the week. Dear options made the least per trade on both sets (61 trades +29 | 44 trades +60) with a "
             "share of losers close to the base, so it reads as smaller winners, not more losers. Not checked "
             "against chance.",
}


def _cell(rows):
    return {"n": len(rows), "lost": int(sum(1 for r in rows if r["lost"])),
            "sum": round(float(sum(r["ret"] for r in rows)), 1)}


def _share(c):
    return 100.0 * c["lost"] / c["n"] if c["n"] else None


def _against(cd, ch, bd, bh):
    if cd["n"] < MIN_N or ch["n"] < MIN_N:
        return "too few trades to say"
    a, b = _share(cd) - _share(bd), _share(ch) - _share(bh)
    if a >= GAP and b >= GAP:
        return "more losers than the base on both sets"
    if a <= -GAP and b <= -GAP:
        return "fewer losers than the base on both sets"
    if (a >= GAP and b <= -GAP) or (a <= -GAP and b >= GAP):
        return "the two sets disagree"
    if abs(a) >= GAP or abs(b) >= GAP:
        return "differs on one set only"
    return "no different from the base"


def _three(rows):
    lost = sum(1 for r in rows if r["lost"])
    ran = sum(1 for r in rows if not r["lost"] and r["ret"] >= card.RUN_PCT)
    return {"n": len(rows), "lost": int(lost), "small_win": int(len(rows) - lost - ran), "ran": int(ran)}


def main():
    with open(os.path.join(HERE, "..", "out", "mm_entry.pkl"), "rb") as f:
        d = pickle.load(f)
    tr, mm = d["trades"], d["mm"]
    rows = []
    for t in tr.to_dict("records"):
        e = mm.get(t["tid"]) or {}
        rd = card.readings(e.get("view") or {}, e.get("prev") or {},
                           {"side": t["side"], "strike": t["strike"], "entry": t["entry"], "book": t["book"]})
        rows.append({"disc": str(t["day"]) <= SPLIT, "lost": bool(t["lost"]), "ret": float(t["ret_pct"]),
                     "book": t["book"], "bins": {r["id"]: r["bin"] for r in rd}})
    D = [r for r in rows if r["disc"]]
    H = [r for r in rows if not r["disc"]]
    bd, bh = _cell(D), _cell(H)
    out_r = []
    for rid in ("book", "week", "clock", "price"):
        bins = []
        for b, lab in LABELS[rid].items():
            cd, ch = _cell([r for r in D if r["bins"][rid] == b]), _cell([r for r in H if r["bins"][rid] == b])
            bins.append({"bin": b, "label": lab, "disc": cd, "held": ch, "against_base": _against(cd, ch, bd, bh)})
        nd = [r for r in D if r["bins"][rid] is None]
        nh = [r for r in H if r["bins"][rid] is None]
        if nd or nh:
            bins.append({"bin": None, "label": "no reading yet", "disc": _cell(nd), "held": _cell(nh),
                         "against_base": "too few trades to say"})
        out_r.append({"id": rid, "title": TITLES[rid], "how": HOW[rid], "bins": bins, "note": NOTES[rid]})

    run = {"all": {"disc": _three(D), "held": _three(H)}}
    for b in LABELS["book"]:
        run[b] = {"disc": _three([r for r in D if r["book"] == b]), "held": _three([r for r in H if r["book"] == b])}

    headline = {
        "at_entry": [
            "{book_name} trade. Of its last {book_n} counted trades, {book_lost} lost and {book_won} ended in profit.",
            "That is about {lost_in_10} in 10 lost. Nothing known at the moment of entry has told the winners from "
            "the losers better than this one count (checked on {days} taped days).",
            "When it did win, about {ran_of_won} in 10 of the winners closed at +10 % or more; the rest were small.",
            "The number below starts to mean something once the trade is a few minutes old.",
        ],
        "while_held": [
            "Now {gain_pct} % after {held_min} minutes. Of past {book_name} trades standing at about this gain "
            "after about this long, about {k_in_10} in 10 ended in profit: {band_words}.",
            "Counted on days the table had not seen: when it said {band_lo} to {band_hi} in 100, {band_happened} in "
            "100 ended in profit ({band_n} readings).",
            "This is a count, not an instruction. Selling because the number was low lost money when it was tested "
            "(report 130): about 1 trade in 4 that fell to 25 in 100 or lower still ended in profit.",
        ],
        "bands": card.BANDS,
        "desk_summary": "Of the {n_read} desk records that could be read for this trade: {n_more} had more losers "
                        "than the account's ordinary record on both sets of days, {n_fewer} had fewer on both, and "
                        "{n_rest} were no different, disagreed between the two sets, or were too thin to say. "
                        "No desk's record picked winners at entry (report 131).",
        "run_definition": "\"Ran\" = the trade closed at +10 % or more on the price paid (10 % is also what a full "
                          "stop costs). \"Small win\" = closed in profit below +10 %. \"Lost\" = closed below what "
                          "was paid. This is counted from the closing return only: the trades table has no record "
                          "of the highest gain reached on the way, so 'touched +10 % before the exit' cannot be "
                          "counted from it. The in-trade number speaks only of 'ended in profit'.",
        "run_counts": run,
        "base": {"disc": bd, "held": bh},
        "placeholders": {
            "book_name": "Leader / Pullback / Opening range / Breakout (card.BOOKS)",
            "book_n, book_won": "winchance.chance(...)['book_n'], ['book_won'] (the nightly table, every entry of "
                                "the book); book_lost = book_n - book_won; before the table loads use run_counts",
            "lost_in_10": "round(10 * book_lost / book_n)",
            "ran_of_won": "from run_counts[book]: round(10 * ran / (small_win + ran)), discovery and held-back added",
            "days": "winchance table 'days'",
            "gain_pct, held_min": "the gain on the bid now and the minutes held, as passed to winchance.chance",
            "k_in_10, band_words": "card.chance_words(chance['p'], chance['band']['happened'])",
            "band_lo, band_hi, band_happened, band_n": "chance['band']; leave the sentence out when band is None",
            "n_read, n_more, n_fewer, n_rest": "over every desk reading whose bin is not None for this trade, from "
                                               "each bin's disc and held counts with the rule in notes",
        },
        "notes": "Order on the screen: losers first, always. At entry show sentence 1 large and the rest small. While "
                 "held, sentence 1 of while_held replaces it as the large line and the book record moves to the small "
                 "line. Say 'about N in 10', never a percentage with a decimal: the table is right to within about 5 "
                 "in 100, and below 40 in 100 it has read 6 to 10 in 100 too low, so the N comes from the counted "
                 "'happened' figure of the band, not from the formula. Show no in-trade number before the first full "
                 "minute. Desk summary rule: a desk record is 'more losers' (or 'fewer') only when its bin holds at "
                 f"least {MIN_N} trades in each set and its losers' share is at least {GAP:.0f} in 100 above (below) "
                 "the base in BOTH sets; the base is all 257 trades (71 of 156 lost | 44 of 101 lost), because every "
                 "desk counted its bins over all four books together. Every bin in this desk's readings carries that "
                 "verdict as 'against_base'. If n_more and n_fewer are both 0, say instead: 'None of the {n_read} "
                 "desk records for this state differs from the account's ordinary record on both sets of days.' "
                 "The book record in the nightly table (406 entries of the four books) is larger than the account's "
                 "257 trades used for the desk records; name whichever is shown.",
    }
    out = {
        "desk": card.DESK, "title": card.TITLE, "readings": out_r,
        "layout": "One line at the top in large type: the book's name and its own count, losers first "
                  "(for example 'Leader: 63 lost, 66 won of 129'). Under it three small chips in a row, each a plain "
                  "label and its own count, losers first, discovery | held-back: the place in the expiry week, the "
                  "time of day, the price paid. A chip is grey unless its record differs from the base on both sets "
                  "of days; today none does, so all are grey. The eye should land on the book line first, because "
                  "every other desk's record is read against it. At the foot, one small grey line from "
                  "card.freshness(view): how old the open-interest reading is and how far back the writers' cost "
                  "record goes.",
        "would_need": [
            "The highest gain each trade reached before its exit, to count 'reached +10 % on the way' (it is in "
            "data/learning/win_chance_rows.json as t10/t20, not in the trades table of mm_entry.pkl).",
            "Calendar days to expiry is in the view (day, expiry); the exact hours left are not, so 'time left' "
            "is shown in days only.",
        ],
        "headline": headline,
    }
    with open(os.path.join(HERE, "card.json"), "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=1)
    for r in out_r:
        print(r["id"])
        for b in r["bins"]:
            c, h = b["disc"], b["held"]
            print(f"  {str(b['label']):32s} {c['n']:3d} / {c['lost']:3d} lost / {c['sum']:+7.1f}  |  "
                  f"{h['n']:3d} / {h['lost']:3d} lost / {h['sum']:+7.1f}   {b['against_base']}")
    print("run", json.dumps(run))


if __name__ == "__main__":
    main()
