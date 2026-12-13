"""13 Dec: counts the futures desk's card over the 257 trades and writes card.json beside this file.
   py -3.13 research/oiregime13dec/futures/card_count.py
Runs card.readings on the money map view of each trade's entry minute (out/mm_entry.pkl), counts each bin on the
DISCOVERY days (day <= 2026-11-20) and on the HELD-BACK days separately, and prints the same count by book.
The bins were fixed in card.py on discovery days before the held-back days were counted; the notes below were
written after that one count and change no bin."""
import json, os, pickle, sys

R = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, R)
import card  # noqa: E402

BOOKS = {"ts_c20_9y": "Leader", "apex_edge": "Pullback", "spot_orb45": "Opening range", "noise_brk": "Breakout"}
NOTES = {
    "move30": ("No steady difference. A buy after a long run lost 13 of 32 and made +163.0 on the discovery days, and lost 11 of 25 "
               "and gave back 46.5 on the held-back days: the usual share of losers both times, and the money disagrees "
               "(the held-back loss is the Opening range book, 8 trades, 5 lost). Buys against the last half hour lost 11 "
               "of 18 on the held-back days, all 11 in the Leader, against 15 of 30 before. The one large gap is in trades "
               "too early to have a reading: 1 lost of 15 (+230.4) on the held-back days, 15 lost of 31 before, so that "
               "is not steady either."),
    "move5": ("A buy into a push already under way has the best total in both sets (29 lost of 64, +344.1 | 18 lost of 50, "
              "+364.9), but on the discovery days its share of losers (45 %) is the account's own (46 %), so it is not "
              "shown as better. A buy in a pause disagrees between the sets: 17 lost of 39 (+264.7), then 12 lost of 20 "
              "(-98.5), of which 8 of 9 are the Leader. Breakout and Opening range trades are in the push row by their "
              "nature; Pullback trades are in the pullback row by theirs."),
    "oi15": ("No difference that holds. The row with the smallest share of losers on the discovery days (other side grew: "
             "22 lost of 53) has nearly the largest on the held-back days (15 lost of 28), and every row made money in "
             "both sets except a flat -0.5. It is here as a picture of where new positions are going on, which report "
             "131 found follows the index and does not lead it. No single book drives it."),
}
LAYOUT = ("One strip of three small arrows for the forward over the last 30, 15 and 5 minutes, each drawn as the points it "
          "moved and coloured only by whether that is with or against the trade; the eye should land first on the "
          "30-minute arrow and its words (against you / little moved / your way / your way already); "
          "under the strip, one line in plain words: the 30-minute sentence, then the 5-minute sentence. "
          "Beside it, two short bars for open call and open put contracts over the last 15 minutes, grown to the right "
          "and shrunk to the left, with the side bought marked. "
          "Each reading carries its counted record on one line, losers first, discovery then held-back, in grey and the "
          "same size for every row so that no row looks like advice. "
          "A fixed footnote: this block describes the move before the buy; on 257 past trades no row was steadily "
          "better or worse than the account's own record (115 lost of 257). "
          "While the trade is held, the strip keeps updating and a fourth arrow shows the forward since the entry.")
WOULD_NEED = [
    "The forward at 09:15 and the session's high and low so far, to say how far the forward has run TODAY and where "
    "in the day's range the buy sits. The live engine has the earlier minutes, but the study file holds only 5, 15 "
    "and 30 minutes back, so there is no counted record for it yet.",
    "The futures price beside the forward: the future dear or cheap to the forward against its own half hour was one "
    "of the two rules in report 131 with the same sign on both sets of days (section 10.2). The money map does not "
    "carry the futures price.",
    "How long the present futures state (longs being added, shorts being closed and so on) has lasted; it needs "
    "futures open interest and my phase-1 labels, neither of which is in the view.",
    "The forward of every minute of the last 30, for a small line under the arrows; live has it, the study file does not.",
]


def main():
    d = pickle.load(open(os.path.join(R, "..", "out", "mm_entry.pkl"), "rb"))
    T, mm = d["trades"], d["mm"]
    cnt, byb = {}, {}
    for r in T.itertuples():
        e = mm.get(r.tid) or {}
        rs = card.readings(e.get("view") or {}, e.get("prev") or {},
                           {"side": r.side, "strike": r.strike, "entry": r.entry, "book": r.book})
        part = "disc" if str(r.day)[:10] <= "2026-11-20" else "held"
        for x in rs:
            b = x["bin"] or "none"
            for store, key in ((cnt, (x["id"], b, part)), (byb, (x["id"], b, part, r.book))):
                c = store.setdefault(key, [0, 0, 0.0])
                c[0] += 1; c[1] += int(bool(r.lost)); c[2] += float(r.ret_pct)
    cell = lambda c: {"n": c[0], "lost": c[1], "sum": round(c[2], 1)}
    out = {"desk": card.DESK, "title": card.TITLE, "readings": []}
    for meta in card.META:
        bins = []
        print(f"\n{meta['title']}   (trades, LOST, won, sum of returns %)   discovery | held-back")
        for b, label in meta["bins"]:
            dd, hh = cnt.get((meta["id"], b, "disc"), [0, 0, 0.0]), cnt.get((meta["id"], b, "held"), [0, 0, 0.0])
            bins.append({"bin": b, "label": label, "disc": cell(dd), "held": cell(hh)})
            print(f"  {label[:58]:58s} {dd[0]:3d} {dd[1]:3d} {dd[0] - dd[1]:3d} {dd[2]:+8.1f} | {hh[0]:3d} {hh[1]:3d} {hh[0] - hh[1]:3d} {hh[2]:+8.1f}")
            for bk, nm in BOOKS.items():
                x, y = byb.get((meta["id"], b, "disc", bk)), byb.get((meta["id"], b, "held", bk))
                if x or y:
                    x, y = x or [0, 0, 0.0], y or [0, 0, 0.0]
                    print(f"      {nm:54s} {x[0]:3d} {x[1]:3d} {x[0] - x[1]:3d} {x[2]:+8.1f} | {y[0]:3d} {y[1]:3d} {y[0] - y[1]:3d} {y[2]:+8.1f}")
        tot = [sum(x[p]["n"] for x in bins) for p in ("disc", "held")]
        assert tot == [156, 101], tot
        out["readings"].append({"id": meta["id"], "title": meta["title"], "how": meta["how"], "bins": bins,
                                "note": NOTES[meta["id"]]})
    out["layout"] = LAYOUT
    out["would_need"] = WOULD_NEED
    with open(os.path.join(R, "card.json"), "w", encoding="utf-8") as f:
        json.dump(out, f, indent=1, ensure_ascii=False)
    print("\nwrote card.json")


if __name__ == "__main__":
    main()
