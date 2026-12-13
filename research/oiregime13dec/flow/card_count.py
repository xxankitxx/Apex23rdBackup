"""13 Dec: counts the money-flow desk's readings (card.py) over the 257 trades of out/mm_entry.pkl and writes
card.json. Discovery = day <= 2026-11-20, held-back = later. Rerun: py -3.13 research/oiregime13dec/flow/card_count.py
The bins and cut points live in card.py and were fixed on discovery days; this script only counts."""
import json, os, pickle, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import card  # noqa: E402

SPLIT = "2026-11-20"
NONE = "none"
BOOKS = {"ts_c20_9y": "Leader", "apex_edge": "Pullback", "spot_orb45": "Opening range", "noise_brk": "Breakout"}

META = {
    "new_at_strike": {
        "how": "Open contracts added today at the trade's own strike and the strike each side of it, on the trade's "
               "side against the other side, read once 15 minutes of the session have passed.",
        "bins": [("other_side", "far more new contracts on the other side"),
                 ("leaning_other", "somewhat more on the other side (the ordinary picture)"),
                 ("own_side", "as many or more on your own side"),
                 (NONE, "no reading yet (first 15 minutes)")],
        "note": "The two sets of days do not agree: on discovery days trades with new contracts on their own side did best (16 of 46 lost, +470), on held-back days the best group was the opposite one (13 of 34 lost, +211) and the own-side group made little (15 of 34 lost, +63). The middle group lost most in both sets, which has no sensible reason behind it, and the Leader book drives every row; this is a picture of where today's positions sit, with no lean to take from the count."},
    "half_hour": {
        "how": "The 30-minute percentage change in open contracts within 400 points of the index on the trade's side, "
               "minus the same on the other side, read once the session is 30 minutes old.",
        "bins": [("other_faster", "the other side grew faster (usual after the index went your way)"),
                 ("level", "both sides about level"),
                 ("own_faster", "your side grew faster (usual after the index went against you)"),
                 (NONE, "no reading yet (first 30 minutes)")],
        "note": "The record reversed: trades taken while their own side was growing faster were the best group on discovery days (14 of 37 lost, +338) and the worst on held-back days (20 of 39 lost, -69), and the Leader book alone makes both figures. Worth showing because it tells at a glance whether the money has already been rebuilt behind the index's last move; the trades with no reading yet (first half hour) lost 1 of 15 on held-back days and made +230, so the block is blank exactly where the account earned most."},
    "crowd": {
        "how": "Open contracts in the trade's own option as a percentage of all open contracts on its side within 400 "
               "points of the index.",
        "bins": [("thin", "thinly held (6 % or less)"),
                 ("ordinary", "ordinary (6 to 9.5 %)"),
                 ("crowded", "crowded (more than 9.5 %)"),
                 (NONE, "no reading")],
        "note": "No difference: about half the trades lost in every group on discovery days and about four in ten on held-back days, whether the option was thinly held or crowded. Thinly held options made the most on held-back days (+235 against +23 for crowded) but not on discovery days, and the Breakout book supplies most of the crowded held-back trades (14 of 40)."},
    "in_money": {
        "how": "Rupees of open contracts already in the money on the trade's side as a share of the in-the-money "
               "rupees of calls and puts together.",
        "bins": [("other_side", "mostly on the other side (45 % or less yours)"),
                 ("shared", "shared (45 to 80 % yours)"),
                 ("own_side", "nearly all on your side (more than 80 %)"),
                 (NONE, "no reading")],
        "note": "On discovery days trades taken with nearly all the in-the-money rupees already on their own side were the poorest group (33 of 61 lost, +74), mostly the Breakout book (27 trades, 18 lost); on held-back days that state came up only 8 times (2 lost, +118), too few to count and pointing the other way. The discovery days were one long rise, which put most call purchases in that state, so the two sets are not alike and the record is no better than the books' own."},
}

LAYOUT = (
    "Head the block with one line in the trade's own words, for example 'Your 23,050 call: 8.2 % of the open calls "
    "near the index, 42 lakh new calls against 80 lakh new puts at your strikes today', because the eye should land "
    "first on the trade's own option and not on a market total. "
    "Under it, four short rows, one per reading: the title, the number, a three-step strip with the present step lit, "
    "and the sentence. "
    "Beside each row put the counted record of the lit step as two small pairs, discovery then held-back, written "
    "'22 lost, 27 won, +234' with the losers first, and print the note under the pair whenever the two sets disagree. "
    "Use one neutral colour for the lit step, never green or red, because no step here is good or bad. "
    "While the trade is held the numbers and sentences keep updating each minute, but the counted record stays the "
    "one for the state at entry and is labelled 'at entry'. "
    "Close the block with the fixed line 'This money follows the index, it does not lead it (37 days studied)'.")

WOULD_NEED = [
    "Whether today's new contracts at the strike were opened by buyers or by writers: the feed gives only the net "
    "change in open contracts, so 'new money' here is new positions, not who is behind them.",
    "The traded quantity at the trade's own strike over the last few minutes, to say how much of the trading was new "
    "positions and how much was positions changing hands (in the study only about 11 % of volume was a net change).",
    "A strike-by-strike 30-minute change in open contracts: the live view keeps the 30-minute change for the whole "
    "side only, and the per-strike figure only as change since the first chain of the day.",
    "Open contracts carried in from the previous session per strike, so that 'today' on the first day of an expiry "
    "week can be told apart from the book simply being built.",
]


def main():
    d = pickle.load(open(os.path.join(HERE, "..", "out", "mm_entry.pkl"), "rb"))
    T, mm = d["trades"], d["mm"]
    cnt, by_book, titles = {}, {}, {}
    for r in T.itertuples():
        e = mm.get(r.tid) or {}
        trade = {"side": r.side, "strike": int(r.strike), "entry": float(r.entry), "book": r.book}
        out = card.readings(e.get("view") or {}, e.get("prev") or {}, trade)
        s = "disc" if str(r.day) <= SPLIT else "held"
        for x in out:
            b = x["bin"] if x["bin"] is not None else NONE
            titles[x["id"]] = x["title"] if x["bin"] is not None else titles.get(x["id"], x["title"])
            for store, key in ((cnt, (x["id"], b, s)), (by_book, (x["id"], b, s, r.book))):
                c = store.setdefault(key, [0, 0, 0.0])
                c[0] += 1; c[1] += int(bool(r.lost)); c[2] += float(r.ret_pct)
    cell = lambda c: {"n": c[0], "lost": c[1], "sum": round(c[2], 1)}
    rd = []
    for rid, meta in META.items():
        bins = []
        for b, label in meta["bins"]:
            if b == NONE and not any((rid, b, q) in cnt for q in ("disc", "held")):
                continue
            bins.append({"bin": b, "label": label, "disc": cell(cnt.get((rid, b, "disc"), [0, 0, 0.0])),
                         "held": cell(cnt.get((rid, b, "held"), [0, 0, 0.0]))})
        rd.append({"id": rid, "title": titles.get(rid, rid), "how": meta["how"], "bins": bins, "note": meta["note"]})
    js = {"desk": card.DESK, "title": card.TITLE, "readings": rd, "layout": LAYOUT, "would_need": WOULD_NEED}
    with open(os.path.join(HERE, "card.json"), "w", encoding="utf-8") as f:
        json.dump(js, f, ensure_ascii=False, indent=1)
    for x in rd:
        print(f"\n{x['id']}: {x['title']}")
        for b in x["bins"]:
            dd, hh = b["disc"], b["held"]
            print(f"  {b['bin']:14s} disc {dd['n']:3d} trades, {dd['lost']:3d} lost, {dd['n'] - dd['lost']:3d} won, {dd['sum']:+8.1f}"
                  f" | held {hh['n']:3d} trades, {hh['lost']:3d} lost, {hh['n'] - hh['lost']:3d} won, {hh['sum']:+8.1f}")
            for bk, nm in BOOKS.items():
                a = by_book.get((x["id"], b["bin"], "disc", bk), [0, 0, 0.0]); h = by_book.get((x["id"], b["bin"], "held", bk), [0, 0, 0.0])
                print(f"      {nm:14s} disc {a[0]:3d} / {a[1]:3d} lost / {a[2]:+7.1f} | held {h[0]:3d} / {h[1]:3d} lost / {h[2]:+7.1f}")
        tot = [sum(b[s][k] for b in x["bins"]) for s in ("disc", "held") for k in ("n", "lost")]
        print("  totals", tot)


if __name__ == "__main__":
    main()
