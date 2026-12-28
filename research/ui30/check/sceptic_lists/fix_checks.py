"""The sceptic's corrections to the tick list of document 194: changes doc194_checks_src.txt, adds rows 177 on and writes their
statements to ../doc194_more_findings.csv. Every change names the text it expects; anything else stops the run, nothing written.
Run once:  py -3.13 -X utf8 fix_checks.py   then   ../build_doc194_checks.py   and   ../check_doc194_proofs.py"""
import csv, pathlib, sys
HERE = pathlib.Path("D:/ApexOptions/research/ui30/check"); SRC = HERE / "doc194_checks_src.txt"
F = {"verdict": 1, "code": 2, "why": 3, "builder": 4, "proof": 5}
S = "[sceptic 25 Dec] "
MISS = "research/ui30/check/doc194_missing_cases_25dec.cjs"
# no -> list of (field, expected start of the old text, new text). "+..." adds to what stands there.
FIX = {
 "1": [("why", "one total and one word", "+. " + S + 'A green word can still stand while the six rows have no grade: that is the old arithmetic, kept by "Keep the score" (rows 48 and 49)')],
 "5": [("why", "the health line compares", S + "the document names six steps, not five: received, available, graded, computed, painted, in view. The health line compares word, number, option and side on the card with the score's own, and each part must be visible")],
 "9": [("verdict", "TRUE (14; cause in 07)", "TRUE (14; the cause given before was wrong)"),
       ("why", "the cause is finding 7", S + 'the cause is not finding 7. Counted again: all 146 samples read "Insufficient evidence"; 144 had under 75 covered points (40.6 to 75.1, middle 72.2), the other two failed the size and flow test. The rows that saw least were the levels and the stocks. Finding 7 only turns a graded row into Mixed'),
       ("proof", "research/ui30/doc194/07.md", "research/ui30/check/sceptic_lists/r9b.py counts data/evidence/2026-12-23.jsonl from 14:16:50 to 14:21:40. The table in research/ui30/doc194/07.md counts graded records only")],
 "13": [("why", "the first tile says", 'the first tile says "ready in 8 s" while its history fills after a page load or a gap (drawn since 13:32). ' + S + 'HOLE IN PART, small: after a change of the strike the tile says only "waiting" and the fold "Need 10s history", without the seconds left')],
 "18": [("why", "the old box is gone", "+. " + S + "The test named first only checks that the old boxes are out of the code; the case 21 is the proof"),
        ("proof", "tests/live_view_25dec.cjs", "+; " + MISS + ' "21 original view: the total follows the position, the next purchase and the sale; the old option stands nowhere"')],
 "19": [("why", "same; a dead leftover", "same; a dead leftover: the empty hidden button #posCall (index.html) and the line of folds.js that names it. " + S + "Nothing writes to it, but no test keeps it hidden; the test named before looks at links only"),
        ("proof", "tests/test_page_25dec.py", 'tests/live_view_25dec.cjs "the two old boxes are gone from the code; the page may drop them"; after its removal no #posCall in apex/static/index.html')],
 "25": [("why", "", S + 'the test "no owned file hides on a pause" only reads the text of three files; the cases named now play the pause'),
        ("proof", "tests/live_card_25dec.cjs", MISS + ' "25 26 35 the comparison books of the same trade stay through a pause, dated; a sale takes them away"; tests/panels_25dec.cjs "a pause keeps the picture of the same trade, hands nothing to the score, and does not count as a new fill" and "session folds: a short pause changes nothing, a long one dates them by itself"; tests/live_card_25dec.cjs "a pause keeps the word and the total and says how old they are"')],
 "26": [("proof", "tests/test_page_25dec.py", MISS + ' "25 26 35 no style rule hides a panel because the data is old" (all seven style files); tests/test_page_25dec.py test_nothing_is_greyed_faded_or_hidden_when_the_data_is_old (style.css only)')],
 "29": [("why", "the page's own limits got no longer", S + "not so for every limit. The observer's snapshot counts as fresh for 4.5 s (2.2 s before: session-panel.js, and \"Observer stale\" in dashboard-health.js), and a total without a successor stays up to 60 s with its age, its colour off after 5 s (5 s in all before). Each one is dated on the screen and docs/188 tells the owner of the 60 s. After a reload the observer's reading, up to 4.5 s old, stands in for the first row and counts in the total, named and dated")],
 "34": [("why", "the held option is not moved", "+. " + S + "That the choice made before the purchase comes back after the sale is tested nowhere")],
 "35": [("proof", "tests/panels_25dec.cjs", MISS + ' "25 26 35 the comparison books of the same trade stay through a pause, dated; a sale takes them away"; tests/panels_25dec.cjs "held strip: the same fill keeps its figures, another fill does not, flat says so"; after the fix, flat, fold "Market evidence": the strip says one line instead of nothing')],
 "36": [("proof", 'fold "This trade"', 'fold "About this trade", heading of "Who agrees": "last change 10:14:08"')],
 "38": [("why", "the review stays until", "+. " + S + "The case named tests the pace of the remarks; that the review stays is read in commentary.js (renderCommentary), no test holds it")],
 "40": [("why", "the score says AGAINST", "the score says AGAINST while a trade is held; the voice gives no order of its own. " + S + 'HOLE IN PART: in the closed fold Forecast the forecaster still prints its own verdict in large letters while a trade is held (HOLD, WATCH, PROTECT GAINS, UNDER PRESSURE; app.js, "Forecaster\'s read", twice), and WAIT while flat. Judge 16 counted HOLD on 298 of 428 readings of a put that was sold at −9.9 %; the old HOLD verdict was retired on 13 Nov for the same reason'),
        ("builder", "B1 B5", "B1 B5; B3 for the hole"),
        ("proof", "tests/panels_25dec.cjs", 'tests/panels_25dec.cjs "voice: no HOLD verdict; near only from the live card" (voice.js only); after the fix, with a trade on, the fold Forecast prints the reason and no such word')],
 "41": [("why", "", S + 'partly: the forecast is one fold, its notes are still a closed fold of their own inside it ("Full notes")')],
 "46": [("proof", "tests/live_card_25dec.cjs", 'tests/live_view_25dec.cjs "before the first publication: safe, waiting, nothing invented"; tests/live_card_25dec.cjs "one reading missing keeps its place, says it does not count, and the rest still add up" and "age: tag from 3 s, hollow and OLD with the time and no word after 60 s"; every label on the page is one of the six or the panel\'s own words')],
 "51": [("proof", "tests/live_card_25dec.cjs", 'tests/live187_panel.cjs "every state of the badge, holding and flat, at the documented thresholds" and "flat with a middling total: no clear lead, the other side beside it"; tests/test_page_25dec.py test_help_text_matches_the_words_on_the_card; no "TAKE CHEAPER" left in apex/static')],
 "64": [("why", "", S + 'HOLE IN PART, small: the age is shown from 3 s on, the document complained that nothing was shown before 2 s; and "If sold now" shows its age only from 10 s on (break/K3.md, K3-4)')],
 "74": [("why", "", S + "a horizon of its own is saved for the forecaster's reading only")],
 "78": [("why", "", S + "HOLE IN PART: the record line gives the count, the version, the cases left out and the money sum for each word. Average, middle and worst loss, the worst move and the price basis are shown nowhere; report 05 left them out as too much for the first screen, but this line stands in a closed fold"),
        ("proof", 'same case "77 78"', 'fold "Market evidence", "Entry review", line "Its own record"; the case "77 78" does not test these figures')],
 "84": [("why", "", S + 'the lights carry the four marks only; the date of each line stands in the fold tables "09:15 anchors" and "Option swing AVWAP"; no test holds the dates')],
 "85": [("proof", "tests/test_ideas182_avwap_producer.py", '+; tests/ideas184_levels.cjs "C-04 · puts mirror calls exactly"')],
 "90": [("why", '"Keep the score"', "+. " + S + 'Open question of report 08 to the owner: may "unknown" count as covered in this row? Its advice: change nothing')],
 "91": [("why", "", S + 'while CANCELLED_QUEUE_RULE is off, "Orders cancelled, not traded" comes only when the engine says PULLED or the size halves without a trade'),
        ("proof", "tests/stocks_queue_25dec.cjs", 'tests/ideas182_queue.cjs "each class from size, volume and signed prints"; tests/stocks_queue_25dec.cjs "a queue the engine calls PULLED earns nothing" and "every queue line is eight words or fewer"; on the card "MARKET": Orders cancelled, not traded / Buyers lifting the ask / No clear buyer or seller (behind a long line about the stocks they wait under the pointer)')],
 "93": [("code", "HOLE", "FIX"),
        ("why", "panels.js line 551", S + 'built at 18:24 on 25 Dec: the two boxes no longer speak of writers under water but of "Calls sold, near the money · estimate" and "a loss on ₹.. cr, if still held"; the table and its note say sellers and estimate'),
        ("builder", "nobody", "B5"),
        ("proof", 'fold "Option money"', 'fold "Option money and walls", the two boxes: "Calls sold, near the money · estimate"; no test holds the words')],
 "98": [("code", "HOLE", "FIX"),
        ("why", "small: the table names", S + 'built at 18:27 on 25 Dec: the note of the table now says "Average-price lines and open-interest walls score in their own rows too."'),
        ("builder", "nobody", "B1"),
        ("proof", "after the fix", 'fold "Market evidence", note of the table "Nifty futures levels"; no test holds the sentence')],
 "99": [("proof", "tests/levels_oi_25dec.cjs", '+, "a broken retest lowers strength and raises evidence depth, and is worded and toned as weaker", "one observed retest makes the level demonstrated · calls and puts mirror" and "open-interest walls and peaks are candidates only while the chain is current"')],
 "100": [("why", '"no side', "+. " + S + "Open question of report 09 to the owner: eight points of this row count as covered even when it says nothing. Its advice: leave the weight alone")],
 "101": [("code", "RECORD", "FIX"),
         ("why", "already so in the fold", 'already so in the fold: both smile readings, example structures, badges "Against" and "Not known". ' + S + 'HOLE IN PART: the "next event" (what would change the reading) is shown nowhere, report 09 does not take it up, and the owner never turned it down'),
         ("builder", "nobody", "B1 for the value, B4 or B5 for the line")],
 "103": [("why", "total, nine of nine", "+. " + S + "HOLE IN PART, same as 101: the next change is shown nowhere. The reasons for and against can be read from the nine tiles")],
 "107": [("proof", "apex/static/insight-research.js line 861", 'fold "Market evidence", table "Six execution models · status and evidence · no score credit" (apex/static/session-panel.js); the remark above models() in apex/static/insight-research.js says the same')],
 "135": [("why", "HOLE IN PART", S + 'since 17:47 the card also gives the break-even price, calls the charges charges and says what was given back after the best')],
 "136": [("proof", "on the card", 'tests/trade_view_25dec.cjs "old price: the figures stay with their age, paused then old, and never NEAR; a new purchase inherits nothing"; tests/giveback_195.cjs, 14 cases; on the card PROFIT NOW with its age, and best … ▼ …')],
 "137": [("code", "HOLE", "FIX"),
         ("why", "the card prints", S + 'built at 17:47 in another way: the card no longer says "Cost in and out" (277 to 356 rupees printed, 480 to 694 right: break/K3.md) but "Break-even 154.49 · charges ₹356", and the price gap is inside the break-even price. HOLE IN PART: before a purchase nothing says what getting in and out would cost; the tested function waits in research/ui30/doc194/13_work'),
         ("builder", "nobody", "B1 B4"),
         ("proof", "research/ui30/doc194/13_work/hurdle.cjs", "tests/even_price_195.cjs, 11 cases on the eight trades of 23 and 24 Dec; for the part that is left: research/ui30/doc194/13_work/hurdle.cjs")],
 "148": [("proof", "research/summit16dec/parity.py", "research/ui30/break/K6/parity.txt: MATCH for both accounts, ALL MATCH (run again on 25 Dec at 14:16; apex/engine_main.py, apex/engine/voice.py and apex/engine/summit_odds.py were changed after that for the screen only, so it has to run once more)")],
 "151": [("why", "", S + "HOLE IN PART, small: the price basis of the purchase (order book, best offer, no quote) is not on the card while held; it stands in the closed fold and, after the sale, in the Entry review")],
 "152": [("proof", "tests/thin_call_25dec.cjs", 'tests/thin_call_25dec.cjs "the 11:06:54 put: +39, yet 2 for, 1 against, 5 silent, thin, and it could stand anywhere from -38 to +73"; after the fix the two bounds stand under the pointer on the total')],
 "153": [("why", "already so in the fold", "already so in the fold: points, budget, cover and reason of each row, and points at the purchase against now. " + S + "One time stands for all six rows, not one for each"),
         ("proof", 'fold "Market evidence", Details', 'fold "Market evidence", Details; fold "About this trade", held strip "Points at entry → now"')],
 "154": [("why", "HOLE IN PART", S + "since 17:47 the card shows bid cover, cash if sold, break-even price, charges, best, what was given back and the real stop. Left out: the spread in rupees on its own (see 137)"),
         ("proof", "tests/live_card_25dec.cjs", '+; tests/giveback_195.cjs; tests/even_price_195.cjs')],
 "155": [("proof", 'fold "Market evidence", strip', 'fold "Market evidence", strip "Conductor books"; fold "About this trade", "Who agrees"')],
 "156": [("verdict", "FALSE (14: do not build)", "PARTLY (14 says do not build: right for the paragraph, not for two short facts)"),
         ("code", "NOT", "FIX"),
         ("why", '"I don\'t have time', '"I don\'t have time to read long text" rules out the paragraph; one remark at a time is built instead. ' + S + 'HOLE IN PART: two short facts are no long text. Why the book bought stands only in a closed "More", and what would change the reading is shown nowhere (same as 101 and 103)'),
         ("builder", "nobody; B5", "B5 and B2 for the one remark; B1 and B5 for the two facts")],
 "158": [("why", "six faults", "+. " + S + 'Two files with an order path were changed on 25 Dec, names only (apex/engine/conductor.py, apex/config.py: build/B2.md), so "no file changed" was wrong; parity is the proof'),
         ("proof", "the tests of findings", "the tests of findings 22, 57, 60, 61, 65 and 77; research/ui30/break/K6/parity.txt: ALL MATCH")],
 "162": [("why", "HOLE IN PART", "+. " + S + "Breaker K6 has since measured the size of the publication (no larger) and the processor time of the engine's sentences (no slower): break/K6.md. The slow ends of the whole step still wait for 28 Dec")],
 "166": [("code", "NOT", "OWNER"),
         ("why", '"I don\'t have time', S + "this is the advice of report 11 (more text on the screen), not a decision of the owner; tell him in one line that it is not built")],
}
D = "(25 Dec, second reader)"
# no, statement, section, kind, files | verdict, code, why, builder, proof
NEW = [
 ("177", "Peer strip: keep one reserved status row on exit; never turn unavailable into neutral", "2 P1 peers", "display fault", "app.js",
  "PARTLY " + D, "FIX", "HOLE IN PART, same gap as 35 and 105: after a sale and while flat the strip empties. The second half holds: unavailable is said as unavailable", "B3", "tests/peer171.cjs has to follow; after the fix, flat: one line in the place of the strip"),
 ("178", "Commentary: show which part owns the present explanation, keep evidence apart from what sells", "2 P1 commentary", "display fault", "commentary.js live-card.js",
  "PARTLY " + D, "FIX", 'the card ends with "Not proven · sells nothing" and its bar shows the rule\'s own stop and target; the remark itself does not say where it comes from', "B4", 'on the card, last line; tests/test_page_25dec.py test_help_text_matches_the_words_on_the_card'),
 ("179", "Health: assert side, strike, source, version, freshness and exact value", "2 P1 health", "display fault", "dashboard-health.js",
  "PARTLY " + D, "FIX", "HOLE IN PART: word, number, option and side are compared with the score's own; the name of the book on the card and the version of the call are not", "B1", 'tests/health_card_25dec.cjs "a view of another option than the one held verifies nothing"; after the fix the same with another book name'),
 ("180", "Direction should use one fixed scale", "3.2 #5", "display fault", "insight-model.js insights.js",
  "TRUE " + D, "RECORD", "already so: both scores run from −100 to +100 with the same sign", "nobody", "apex/static/insight-model.js, table CALL"),
 ("181", "AVWAP: today, the two sessions before and the option's own pivots stay independently visible", "4 idea 1", "display fault", "insights.js",
  "TRUE " + D, "RECORD", "already so in the fold", "nobody", 'fold "Market evidence", tables "09:15 anchors" (today and two earlier days) and "Option swing AVWAP"; tests/ideas182_avwap.cjs'),
 ("182", "Pair the direction of the orders with the account's real sale capacity and the spread; orders are not unique people", "4 idea 3", "display fault", "insights.js live-card.js",
  "TRUE " + D, "FIX", "the card says how much of the position the bids take, what a sale now would leave and the break-even price", "B1 B4", 'tests/sale_line_25dec.cjs "the whole position: money after charges, units, age, eight words at most"; tests/even_price_195.cjs'),
 ("183", "Levels: show the failures and the change in strength", "4 idea 5", "display fault", "insight-levels.js",
  "TRUE " + D, "RECORD", 'already so: "tested 3, held 2", the column "Held / failed / stalled" and "Support minus resistance" with its changes over 30 s, 3, 5 and 15 minutes', "nobody", 'fold "Market evidence", table "Nifty futures levels" and its badges'),
 ("184", "Win chance and target before stop are shown with zero weight; right to say that they do not count", "3.1", "accuracy fault", "insight-model.js",
  "TRUE " + D, "RECORD", 'still so: weight 0, and neither stands among the nine tiles. The chance stands in the fold "About this trade" ("Ends in profit"), the target estimate in the opened row of a trade ("Target first")', "nobody", 'tests/live187_panel.cjs "eleven readings, each mapped to −1…+1; nine counted with equal weight, two shown and not counted"'),
 ("185", "No step of the capital is off by more than 0.02; five rows differ in a side field, three lows left out", "5.1", "record", "docs/194_DAILY_EXPORT_INDEX_25DEC.csv",
  "TRUE " + D, "RECORD", "counted again: 274 steps, largest difference 0.00; the five rows and the three lows are the ones named", "nobody", "research/ui30/check/sceptic_lists/sec7.py"),
 ("186", "The ledgers lack trades of days that were not saved, manual trades and refused signals", "5.1", "record", "data/paper",
  "TRUE " + D, "RECORD", "a limit of the old records; lapsed signals are saved from 28 Dec (see 134)", "nobody", "see 134"),
 ("187", "Table of eight trades: needed discount, break-even buy, delta part, change of volatility", "6", "record", "docs/194_DAILY_EXPORT_INDEX_25DEC.csv",
  "TRUE " + D, "RECORD", "counted again: all eight rows right. They are figures with hindsight, the document says so itself", "nobody", "docs/194_DAILY_EXPORT_INDEX_25DEC.csv, eight rows of 23 and 24 Dec"),
 ("188", "Keep the quote ladders and the fill clocks with each new trade", "6", "logging", "apex/engine/paper.py",
  "PARTLY " + D, "OWNER", 'the bid, the offer and the age of the quote are kept; the five levels are not ("more fields at the signal" stands on the not-built list of BUILD.md). Goes with 146', "nobody", "after the owner's yes: the levels in the new trades of data/paper"),
 ("189", "Keep the time of the decision, the first quote that could have sold everything and the booked exit apart", "6", "logging", "apex/engine/paper.py",
  "PARTLY " + D, "RECORD", 'two of three are kept: exit_trigger_t, exit_trigger_px and exit_fill_delay_s beside the booked exit, and "Exit decision" and "Close" in the Entry review; the first quote that could have taken the whole quantity is not', "nobody", 'tests/evidence194_25dec.cjs "every stage is kept with its readings, their times and the reason for each blank"'),
 ("190", "117, 90 and 43 of the winners reached +5, +10, +20 %; of 99 losers 98 went red, 86 to −5 % or worse", "7", "record", "docs/194_DAILY_EXPORT_INDEX_25DEC.csv",
  "TRUE " + D, "RECORD", "counted again, right; no rule follows from it (see 141)", "nobody", "research/ui30/check/sceptic_lists/sec7.py"),
 ("191", "Facts of a later reading may not stand in the explanation of the entry", "8", "display fault", "insights.js",
  "TRUE " + D, "FIX", "the Entry review judges the reading at the purchase; later stages stand under their own names", "B1", MISS + ' "104 the entry review judges the reading at the purchase, never the result"'),
 ("192", "Two pages of the exchange are named as sources", "6", "record", "-",
  "NOT SETTLED " + D, "RECORD", "not opened: nothing leaves this laptop", "nobody", "not checked"),
]
lines = SRC.read_text(encoding="utf-8").split("\n"); left = dict(FIX); n = 0
for i, ln in enumerate(lines):
    if not ln.strip() or ln.startswith("#"): continue
    c = ln.split("|"); k = c[0].strip()
    if k not in left: continue
    for field, old, new in left.pop(k):
        j = F[field]; was = c[j].strip()
        if (old == "" and was) or not was.startswith(old): sys.exit(f"{k} {field}: found {was[:90]!r}, expected {old!r}; nothing written")
        if "|" in new or "\n" in new: sys.exit(f"{k}: a separator in the text")
        c[j] = was + new[1:] if new.startswith("+") else new; n += 1
    lines[i] = "|".join(c)
if left: sys.exit(f"not found: {list(left)}")
if any(l.startswith("177|") for l in lines): sys.exit("rows 177 on are there already")
at = next(i for i, l in enumerate(lines) if l.startswith("1|"))
lines[at:at] = ["# \"[sceptic 25 Dec]\" = corrected by the second reader, 25 Dec 18:15, after a check of all 176 rows. Rows 177 on: sentences of the",
                "# document that the list of 176 had left out; their statements stand in doc194_more_findings.csv."]
while lines and not lines[-1].strip(): lines.pop()
lines += ["|".join((x[0], *x[5:])) for x in NEW] + [""]
if any(l.count("|") != 5 for l in lines if l.strip() and not l.startswith("#")): sys.exit("a row without six parts")
SRC.write_text("\n".join(lines), encoding="utf-8", newline="\n")
with open(HERE / "doc194_more_findings.csv", "w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f); w.writerow(["no", "statement", "section", "kind", "files", "agent", "checked_by_14", "outcome"])
    for x in NEW: w.writerow([*x[:5], "none", "not in the list of report 14", ""])
print(len(FIX), "rows changed,", n, "cells;", len(NEW), "rows added")
