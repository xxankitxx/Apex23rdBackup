"""13 Dec: counts the writers' desk card over the Conductor's 257 trades and writes card.json beside it.

    set PYTHONIOENCODING=utf-8
    py -3.13 research/oiregime13dec/writer/card_count.py

Reads research/oiregime13dec/out/mm_entry.pkl only. Every bin comes from card.readings() on the money map view as it
stood at the last closed minute before each entry. Discovery = days to 2026-11-20, held-back = later days. The cut
points live in card.py and were chosen on discovery days only; the notes below were written after the single
held-back count and change no bin.
"""
import json
import os
import pickle
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import card as C  # noqa: E402

SPLIT = "2026-11-20"
BOOKS = {"ts_c20_9y": "Leader", "apex_edge": "Pullback", "spot_orb45": "Opening range", "noise_brk": "Breakout"}
NONE = "none"

HOW = {
    "strike_sellers": "The price of your exact option now, against the average price its open positions were sold at since this expiry week began on our feed.",
    "side_sellers": "The running gain or loss of all call sellers and of all put sellers within 400 points of the index, each against what they were paid; the side losing more is named.",
    "breakeven": "Your strike plus (call) or minus (put) the average price its sellers were paid, measured in points from where the index's forward level is now.",
    "adding_closing": "The change over the last 15 minutes in open positions on your side (calls if you bought a call) within 400 points of the index; open interest counts buyer and seller together, so the feed cannot say which of them acted.",
}
NOTES = {
    "strike_sellers": "The two sets disagree. On discovery days trades bought while the sellers were in profit did best (20 of 46 lost, +537) and trades bought with the sellers deep under water did worst (23 of 42 lost, -3); on held-back days the in-profit group lost more often than the account as a whole (18 of 35 against 44 of 101) and the deep group, only 16 trades, still made +45. The in-profit group is mostly the Leader (33 of 46, then 25 of 35), so it is largely the Leader's own record.",
    "side_sellers": "No difference that held. 'Neither side losing' looked best on discovery days (15 of 44 lost, +559) and was the worst for losers on held-back days (25 of 47 lost, +95), again mostly the Leader; buying from the side already under water lost about as often as the account as a whole in both sets. Show it as the picture of which way the index has already gone, nothing more.",
    "breakeven": "No difference in how often trades lost: 19 of 40, 19 of 46, 33 of 70 on discovery days and 13 of 29, 11 of 22, 20 of 50 on held-back days. A close break-even mostly means little time is left to expiry (Leader trades, 25 of 40 and 23 of 29), not that the sellers are in trouble. Worth showing only because it puts the sellers' level and the owner's own break-even side by side.",
    "adding_closing": "No difference between sellers adding and positions closing in either set (closing 23 of 51 lost then 11 of 27; adding 35 of 70 then 25 of 53). 'Steady' is thin and flipped (5 of 17 lost, then 8 of 12). The trades entered before 15 minutes of data exist have no reading and were the account's best on held-back days (0 of 9 lost, +175.5): this block is blind exactly there.",
}
LAYOUT = ("One line across the top is what the eye should land on first: the price your option's sellers were paid on average, an arrow, the price now, "
          "and the words IN PROFIT or UNDER WATER with the per cent, in a calm colour (grey or amber, never green or red, because it is not a go or stop light). "
          "Under it a single horizontal strip of the index with three marks on it: the index now, the sellers' break-even level, and your own break-even if held to expiry, with the points between them written out. "
          "Then two small bars side by side, call sellers and put sellers, each showing crore in profit or under water against what they were paid, with your side outlined. "
          "Last a small up, flat or down arrow for whether positions on your side were added or closed in the last 15 minutes. "
          "Beside each of the four, in small type, the counted record for the state it is in now, losers first, as 'earlier days: 20 of 46 lost, +537 | later days: 18 of 35 lost, +86', and under the block one fixed line: 'This shows what the index has already done to the sellers. It has not told winners from losers.' "
          "While the trade is held the same four keep updating each minute; a reading that has no data yet shows 'no reading yet' in grey and no record.")
WOULD_NEED = [
    "The sellers' true lifetime average price: the count restarts each expiry week, so on the first day of a week 'what they were paid' is only that day's prices.",
    "Who is acting when open interest changes (the seller or the buyer), and whether a seller is hedged or part of a spread: no feed carries this, so 'sellers closing' is really 'positions closing'.",
    "The change in open interest at the trade's own strike over the last 15 minutes: the live engine has it from its earlier minutes' views, but the entry file's 'prev' holds only side totals, so it could not be counted here.",
    "A counted record for the readings while a trade is held (for example sellers going from profit to under water after entry): needs the money map at every held minute of the 257 trades, the entry file has only the entry minute.",
    "A reading for the first 15 minutes of the session, where 27 of the 257 trades were entered and none can be read for adding or closing.",
]


def count():
    with open(os.path.join(HERE, "..", "out", "mm_entry.pkl"), "rb") as f:
        d = pickle.load(f)
    T, mm = d["trades"], d["mm"]
    tally, by_book = {}, {}
    for r in T.itertuples():
        e = mm.get(r.tid) or {}
        rs = C.readings(e.get("view"), e.get("prev") or {}, {"side": r.side, "strike": r.strike, "entry": r.entry, "book": r.book})
        s = "disc" if str(r.day) <= SPLIT else "held"
        for x in rs:
            b = x["bin"] if x["bin"] is not None else NONE
            for box, key in ((tally, (x["id"], b, s)), (by_book, (x["id"], b, s, r.book))):
                c = box.setdefault(key, {"n": 0, "lost": 0, "sum": 0.0})
                c["n"] += 1
                c["lost"] += int(bool(r.lost))
                c["sum"] += float(r.ret_pct)
    return tally, by_book


def cell(c):
    c = c or {"n": 0, "lost": 0, "sum": 0.0}
    return {"n": c["n"], "lost": c["lost"], "sum": round(c["sum"] + 0.0, 1)}


def main():
    tally, by_book = count()
    out = {"desk": C.DESK, "title": C.TITLE, "readings": [], "layout": LAYOUT, "would_need": WOULD_NEED}
    for rid in C.ORDER:
        bins = []
        for b, label in list(C.LABELS[rid].items()) + [(NONE, "no reading yet")]:
            dc, hc = tally.get((rid, b, "disc")), tally.get((rid, b, "held"))
            if b == NONE and not dc and not hc:
                continue
            bins.append({"bin": b, "label": label, "disc": cell(dc), "held": cell(hc)})
        out["readings"].append({"id": rid, "title": C.TITLES[rid], "how": HOW[rid], "bins": bins, "note": NOTES.get(rid, "")})
    with open(os.path.join(HERE, "card.json"), "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=1)
    for r in out["readings"]:
        print("\n" + r["id"], "(trades, LOST, sum of returns %)   discovery | held-back")
        for b in r["bins"]:
            print("  {:8s} {:3d} {:3d} {:+8.1f} | {:3d} {:3d} {:+8.1f}".format(b["bin"], b["disc"]["n"], b["disc"]["lost"], b["disc"]["sum"],
                                                                          b["held"]["n"], b["held"]["lost"], b["held"]["sum"]))
            for bk, nm in BOOKS.items():
                x, y = cell(by_book.get((r["id"], b["bin"], "disc", bk))), cell(by_book.get((r["id"], b["bin"], "held", bk)))
                print("      {:14s} {:3d} {:3d} {:+8.1f} | {:3d} {:3d} {:+8.1f}".format(nm, x["n"], x["lost"], x["sum"], y["n"], y["lost"], y["sum"]))
        tot = [sum(b[s][k] for b in r["bins"]) for s in ("disc", "held") for k in ("n", "lost", "sum")]
        print("  total    {:3d} {:3d} {:+8.1f} | {:3d} {:3d} {:+8.1f}".format(*tot))


if __name__ == "__main__":
    main()
