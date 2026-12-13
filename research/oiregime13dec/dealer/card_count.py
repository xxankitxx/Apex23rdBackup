"""Counts the dealer desk's readings (card.py) over the Conductor's 257 trades and writes card.json.

Run from anywhere:  py -3.13 research/oiregime13dec/dealer/card_count.py
Reads research/oiregime13dec/out/mm_entry.pkl only. Discovery = day <= 2026-11-20, held-back = later.
The notes and the layout text below were written after ONE count of the held-back trades; no cut point in card.py
was changed afterwards.
"""
import json
import os
import pickle
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import card  # noqa: E402

SPLIT = "2026-11-20"
BOOKS = {"ts_c20_9y": "Leader", "apex_edge": "Pullback", "spot_orb45": "Opening range", "noise_brk": "Breakout"}

NOTES = {
    "settle_level": "No steady difference. Share of losers by bin was 56 %, 43 %, 44 %, 44 % on the discovery days and 37 %, 60 %, 31 %, 45 % on the held-back days: the order changes. Trades entered with the index sitting on the settle level did best on discovery and had the most losers on held-back (21 of 35, the Leader 17 of 24); 'far past' is mostly the Breakout book (22 of 34, then 8 of 11), which buys a stretched index by design.",
    "cost_100": "Trades whose direction saves the writers money made the most per trade in both sets (+7.9 % and +8.2 %), but with more losers than winners on discovery (26 of 49), and the Leader drives it; trades with the largest bill made the least in both (+1.6 % and +1.2 %), on only 8 held-back trades and with the Breakout book behind the discovery losers (11 of 16). This is the same picture as the reading above seen in rupees (the bill is nil at the settle level), it was not tested against chance, and it is not a reason to take or skip a trade.",
    "wall_ahead": "A big strike close ahead was not a reason to stay out: those trades made money in both sets (13 of 25 lost, +168.6 %; then 5 of 15 lost, +178.8 %). Share of losers does not line up with distance (52 %, 51 %, 41 % on discovery; 33 %, 46 %, 45 % on held-back), so the record is no better than the books' own; the Leader holds most of the near and middle bins.",
    "levels_30m": "Trades entered after the levels had already moved their way made the least per trade in both sets (+2.7 % and +0.2 %) and had the most losers on held-back (20 of 33, the Leader 13 of 18); that fits the study's finding that losers were mostly bought after the move, and it is a fact about price, not about the money. Trades entered against the shift did no worse (nearly all the Leader, which buys pullbacks). 'No reading yet' is the first half hour, where the held-back days made most of their profit (15 trades, 1 lost, +230.4 %): this reading is blind there.",
}
LAYOUT = "One horizontal ruler across the block, in index points: a mark for the index now, a mark for the settle level, the big put strike on the left and the big call strike on the right, and an arrow from the index in the trade's direction, so the eye lands first on what the arrow points at and how far away it is. Under the ruler, four short rows, one per reading: its title, the number, then the one sentence. Beside each row a small two-part count for the bin the trade is in, losers first: 'discovery 13 lost of 25, +169 %' and 'held-back 5 lost of 15, +179 %', in grey when the two sets disagree or either has fewer than 10 trades. If a level moved in the last 30 minutes, draw its old place on the ruler as a faint mark. Keep one fixed footnote: 'These levels follow the index; on 37 recorded days they did not hold it or pull it.' No green or red on the readings themselves, only on the trade's own gain."
WOULD_NEED = [
    "The settle level and the two big strikes as they stood at the session's first reading, saved with each trade: the engine has them live, but the entry file holds only 5, 15 and 30 minutes back, so 'moved since the morning' could not be counted.",
    "The whole settlement curve in the live view (what holders are paid at each level), to say in rupees what settling at the big strike ahead would cost the writers; the view carries only the cost of the next 100 points.",
    "Who holds each side (dealers or customers): no feed has it, so nothing about hedging pressure is shown.",
    "More expiry days: 8 are too few to count expiry days apart, and the settle level matters most there if it matters at all."
]


def cell(rows):
    return {"n": len(rows), "lost": int(sum(1 for r in rows if r["lost"])),
            "sum": round(float(sum(r["ret"] for r in rows)), 1)}


def main():
    with open(os.path.join(HERE, "..", "out", "mm_entry.pkl"), "rb") as f:
        d = pickle.load(f)
    trades, mm = d["trades"], d["mm"]
    got = {rid: {} for rid in card.BINS}
    for r in trades.itertuples():
        e = mm.get(r.tid) or {}
        out = card.readings(e.get("view") or {}, e.get("prev") or {},
                            {"side": r.side, "strike": r.strike, "entry": r.entry, "book": r.book})
        for o in out:
            got[o["id"]].setdefault(o["bin"], []).append(
                {"disc": str(r.day) <= SPLIT, "lost": bool(r.lost), "ret": float(r.ret_pct), "book": r.book})
    readings, by_book = [], {}
    for rid, bins in card.BINS.items():
        rows = []
        for b, label in list(bins) + [(None, "no reading yet")]:
            tr = got[rid].get(b, [])
            if b is None and not tr:
                continue
            rows.append({"bin": b, "label": label, "disc": cell([t for t in tr if t["disc"]]),
                         "held": cell([t for t in tr if not t["disc"]])})
            by_book[f"{rid}:{b}"] = {BOOKS.get(k, k): [cell([t for t in tr if t["disc"] and t["book"] == k]),
                                                       cell([t for t in tr if not t["disc"] and t["book"] == k])]
                                     for k in BOOKS}
        assert sum(x["disc"]["n"] + x["held"]["n"] for x in rows) == len(trades), rid
        readings.append({"id": rid, "title": card.TITLES[rid], "how": card.HOW[rid], "bins": rows, "note": NOTES[rid]})
    doc = {"desk": card.DESK, "title": card.TITLE, "readings": readings, "layout": LAYOUT, "would_need": WOULD_NEED}
    with open(os.path.join(HERE, "card.json"), "w", encoding="utf-8") as f:
        json.dump(doc, f, ensure_ascii=False, indent=1)
    for rd in readings:
        print(f"\n{rd['id']}   (discovery n/lost/sum | held-back n/lost/sum)")
        for b in rd["bins"]:
            a, h = b["disc"], b["held"]
            print(f"  {str(b['bin']):12s} {a['n']:4d} {a['lost']:4d} {a['sum']:+8.1f} | {h['n']:4d} {h['lost']:4d} {h['sum']:+8.1f}")
            if "-v" in sys.argv:
                for k, (x, y) in by_book[f"{rd['id']}:{b['bin']}"].items():
                    print(f"      {k:14s} {x['n']:4d} {x['lost']:4d} {x['sum']:+8.1f} | {y['n']:4d} {y['lost']:4d} {y['sum']:+8.1f}")


if __name__ == "__main__":
    main()
