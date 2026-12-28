"""The sceptic's corrections to the panel list, written into panels_work/rows_*.txt (one source line a row).
Each change names the key of the row, the field and the text it expects to find; anything else stops the run and nothing
is written. Run once:  py -3.13 -X utf8 fix_panels.py   then   py -3.13 -X utf8 ../panels_work/build_panels_all.py"""
import pathlib, sys
WORK = pathlib.Path("D:/ApexOptions/research/ui30/check/panels_work")
F = {"builder": 2, "owner": 5, "check": 7, "note": 8, "verdict": 13}
S = "[sceptic 25 Dec] "
AUDIT = "docs/167_LIVE_UI_PROMPT_AUDIT"
# key -> list of (field, expected start of the old text, new text). "+..." adds to the note that stands there.
FIX = {
 "13.4": [("builder", "B6", "B3+B6"), ("note", "-", S + "app.js writes the words, place and style are B6's.")],
 "13.11": [("builder", "B6", "B3+B6"), ("note", "LOST: style.css line 2388", "+" + S + "app.js writes the line (B3), only the rule that hides it is B6's.")],
 "13.16": [("builder", "B6", "B1+B3+B6"), ("note", "Since 14:04", "+" + S + "app.js (jumpLinks) and insights.js (jumpScores) handle the clicks.")],
 "U1": [("owner", "-", "22 Dec 19:36 (preserve previous UI)"),
        ("check", "Pick it, then press F5", 'Pick it: the six rows and the anchors go, the live card and its total stay; pick "Show market evidence": the six rows are back'),
        ("note", "It hides the whole evidence block", S + "Not to be taken out without the owner's word: on 22 Dec he asked to preserve the previous page (" + AUDIT + " line 161; docs/157 line 9). It only hides the six rows and the anchors and remembers that in this browser. Ask him whether he still wants it."),
        ("verdict", "REMOVE FROM SIGHT", "KEEP; the owner decides")],
 "14.6": [("owner", "24 Dec (one total, one call)", "23 Dec 10:05 (one total, one call); 25 Dec (a total that moves)"),
          ("note", "Judge 14 wanted", "+" + S + "The date stood as 24 Dec; docs/187 line 13 says 23 Dec.")],
 "18.15": [("owner", "25 Dec", "-"), ("note", "Seen at 13:47", "+" + S + "Not the owner's own request: judge 18's idea (agents/18.md, Extra task), taken into BUILD.md.")],
 "14.24": [("check", '"If sold now, after charges', '"If sold now, after charges" = (average price of the bids that take the whole quantity − PAID) × units − the two charges. Under it "Break-even 154.49 · charges ₹356": sold at that price the whole quantity gives back what was paid, both charges included. The table of order events stands closed in the fold Market evidence'),
           ("note", "PROFIT NOW uses the last price", "+" + S + 'Until 17:47 the second line said "Cost in and out" and held only the two charges; the price gap is in the break-even price now (tests/even_price_195.cjs).')],
 "13.24": [("note", "-", S + "Since 17:47 it is green only when a sale now would leave money.")],
 "13.25": [("note", "-", S + "New at 17:47: a thin green mark on the bar at the break-even price; the filled part is green only when a sale now would leave money.")],
 "13.29": [("note", "-", S + 'New at 17:47: behind "best" stand ▼ and what this trade has given back, ALL when nothing is left (tests/giveback_195.cjs).')],
 "13.47": [("note", "After a sale the same", "+" + S + 'New at 17:47: "best … ▼ …" stays after the sale, and "Day best … ▼ …" shows what the day gave back.')],
 "U10": [("note", "Nothing writes to it any more", "Nothing writes to it any more. " + S + "It can leave only together with the line of folds.js that names it and the tests that name it: test_page_25dec.py, doc194_call_order_25dec.cjs, live_view_25dec.cjs.")],
 "15.22": [("note", "Three different subjects", "+" + S + "Won stands before lost (live-card.js, won(), B4); a remark in app.js calls lost first the owner's rule for every count. Since 17:47 the title reads \"TODAY · BEST +₹34,149 ▼ ₹13,464\" once the day has given something back.")],
 "U11": [("note", "A trade record the engine", "+" + S + "Won stands before lost here too.")],
 "18.2": [("owner", "-", "21 Dec 02:56 (improve probability presentation)"), ("note", "Judge 18: remove", "+" + S + "Not to go without the owner's word (" + AUDIT + " line 135).")],
 "13.31": [("note", "Judge 13: remove", "+" + S + "Part of the forecast block of 21 Dec; no request of the owner for this line itself was found. It stays in the fold.")],
 "13.33": [("note", "Judge 13: remove", "+" + S + "Part of the forecast block of 21 Dec; no request of the owner for this line itself was found. It stays in the fold.")],
 "13.36": [("note", "Judge 13: remove", "+" + S + "Part of the forecast block of 21 Dec; no request of the owner for these chips was found. They stay in the fold.")],
 "14.2": [("builder", "B1", "B3"), ("owner", "yes, date not traced", "22 Dec 19:36 (show live Conductor alignment)"),
          ("note", "Judge 14: one line", "+" + S + "app.js draws it (ApexPeers), so B3, not B1; the request stands in " + AUDIT + " line 161.")],
 "14.4": [("note", "Judge 14: remove", "+" + S + "No request of the owner for this line was found. It stays in the fold.")],
 "U18 | #insCall": [("note", "Nothing is written to it", "Nothing is written to it any more. " + S + "It can leave only together with the tests that name it: test_page_25dec.py, doc194_call_order_25dec.cjs, live_view_25dec.cjs.")],
 "14.17": [("owner", "-", "22 Dec 19:36 (clearly mark unavailable readings)"), ("note", "Judge 14: remove", "+" + S + "It says what is missing for a grade, so it stays (" + AUDIT + " line 161).")],
 "14.19": [("owner", "-", "docs/181 line 320"), ("note", "Judge 14: remove", "+" + S + 'It must stay: dashboard-health.js compares this text with the observer. It also holds the three badges (direction, evidence, exit), the line "Pre-trigger … Change" and the exit-plan badges, which no row named.')],
 "14.22": [("check", "Closed; opened: both sides", "Closed; opened: for each instrument the last price, and support and resistance with level, strength out of 100 and number of reactions"),
           ("note", "Judge 14: remove", "+" + S + "It prints no distance; the old check asked for one.")],
 "14.23": [("check", "Closed; opened: fifty rows", "Closed; opened: one table, heaviest stock first, with its price, its average price since the start and the gap in per cent"),
           ("note", "Judges 14 and 18", "+" + S + "It does not sort the stocks into helping and dragging; the old check asked for that.")],
 "N15": [("builder", "B5", "B1"), ("note", "-", S + "session-panel.js went from B5 to B1 (build/B1.md line 3).")],
 "14.28": [("owner", "-", "yes, date not traced"), ("note", "Judge 14: only in the documents", "+" + S + "Judge 14 says himself that the method text was asked for and needs the owner's yes before it leaves the page (agents/14.md line 79).")],
 "18.11": [("note", "Judge 18: remove", "+" + S + "No request of the owner for it was found. It stays in the fold.")],
 "15.28": [("note", "-", S + "Hidden since 13 Nov (docs/56). The wish behind it is the owner's of 20 Oct (docs/11: was it a stupidity, did I enter costly); today only the closed Entry review answers it.")],
 "17.8": [("note", "Judge 17: keep", "+" + S + "Not a fault: app.js draws a chart only when it is within 200 px of the view (IntersectionObserver).")],
 "17.3": [("check", '"Market: range / trend up', '"Market: directional ↑ (efficiency …, breadth …) — a clean move the basket confirms" stands only here; the engine\'s words are directional, breakout, exhaustion, range, compression, uncertain, warming'),
          ("note", "Judge 17: a chip", "+" + S + "The words trend up and trend down do not exist; the old check asked for them.")],
 "16.5": [("check", '"live" or an age; over 30 s', '"live" or an age; over 10 s old the fold\'s title says so too'), ("note", "Judge 16: as a dot", "+" + S + "The limit is 10 s (LAB_FRESH_S in app.js); 30 s is only how often the page asks again.")],
 "16.20": [("note", "Judge 16: remove", "+" + S + "No request of the owner for it was found. It stays in the fold.")],
 "16.24": [("note", "Judge 16: remove", "+" + S + "No request of the owner for it was found. It stays in the fold.")],
 "U29": [("note", "-", S + "No request of the owner for it was found. It stays in the fold.")],
 "18.5": [("note", "Judge 18: keep", "+" + S + "The blank picture is not a fault: app.js draws the bars only when they are within 200 px of the view (IntersectionObserver).")],
 "18.8": [("note", "Judge 18: remove", "+" + S + "No request of the owner for it was found. It stays in the fold.")],
 "18.9": [("note", "Judge 18: remove", "+" + S + "No request of the owner for it was found. It stays in the fold.")],
 "18.3": [("owner", "council D-130, not the owner", "D-093 (19 Oct: its place on the page)"), ("note", "-", S + "The council built it (D-130), the owner gave it its place (D-093; agents/18.md line 15).")],
 "18.4": [("note", "Judge 18: remove", "+" + S + "No request of the owner for it was found. It stays in the fold.")],
 "17.16": [("note", "Chart BLANK", "+" + S + "Not a fault: app.js draws the chart only when it is within 200 px of the view (IntersectionObserver).")],
 "U35": [("note", "-", S + "No request of the owner for it was found. It stays in the fold.")],
 "18.13": [("note", "Judge 18: remove", "+" + S + "No request of the owner for it was found. It stays in the fold.")],
 "13.12": [("builder", "B6", "B3+B6"), ("note", "Judge 13 wanted", "+" + S + "app.js writes it.")],
}
left, out = dict(FIX), {}
for f in sorted(WORK.glob("rows_*.txt")):
    lines = f.read_text(encoding="utf-8").split("\n")          # the files have Windows line ends: read as \n, written back as they were
    for n, ln in enumerate(lines):
        if not ln.strip() or ln.startswith("#"): continue
        c = ln.split(" | ")
        k = c[0].strip()
        if k == "U18" and c[1].strip() == "#insCall": k, c[0] = "U18 | #insCall", "U18b"       # the key U18 stood twice
        if k not in left: continue
        for field, old, new in left.pop(k):
            i = F[field]
            was = c[i].strip()
            if not (was == old if old == "-" else was.startswith(old)):
                sys.exit(f"{k} {field}: found {was[:80]!r}, expected {old!r}; nothing written")
            if " | " in new or "\n" in new: sys.exit(f"{k}: a separator in the text")
            c[i] = was + " " + new[1:] if new.startswith("+") else new
        lines[n] = " | ".join(x.strip() if j else x for j, x in enumerate(c))
    out[f] = "\n".join(lines)
if left: sys.exit(f"not found: {list(left)}; nothing written")
for f, t in out.items():
    if f.read_text(encoding="utf-8") != t: f.write_text(t, encoding="utf-8", newline="\r\n"); print("written", f.name)
print(len(FIX), "rows changed,", sum(len(v) for v in FIX.values()), "cells")
