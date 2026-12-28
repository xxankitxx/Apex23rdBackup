# Auditor "page" — the card and the first screen (28 Dec 2026, 03:05 to 03:50)

Work folder: research/audit213/page/ . gen/ = output of the two generators. gen2/ = patched generator copies that reproduce the installed files. diff/ = installed files against the state of 26 Dec 10:32 (research/ui30/doc194/07_work/copy/apex/static; panels.js from break/K2/root). pics/ = pictures with their measures (json). proof/ = small proofs. shadow/ = a sample of the /shadow-24 page. shot2.mjs = my picture taker. My server (port 8885) stopped at 03:46; no browser of mine is left; nothing outside this folder was changed.

## Findings, worst first (none is grade A; none touches what an account buys or sells)

### P1 (B) A switch that was OFF is ON, and it feeds the total on the card — not my file, shown by the diff
- apex/static/insight-model.js line 11: `LEVEL_HISTORY_REPAIR: true` (was `false` on 26 Dec 10:32; docs/196 section 6 item 9 "waits for the owner"). insight-levels.js reads it in six places (132, 399, 446, 452, 459, 541). It changes the row "Support & resistance", one of the six rows behind the tile "Market evidence" (insight-model.js 600), so also TOTAL SCORE.
- Same file, lines 112-152 `gradeSupport` ("Evidence grade v2"): Well supported / Mixed / Poorly supported follow new limits (3 to 1, 35 %).
- The file's own lines 5-6 say of these switches "the owner decides". docs/196 section 6 item 9 lists it as open, with Claude's recommendation "yes". Docs 198 and 199 describe the change; I found no line saying the owner decided it. The other four switches are unchanged.
- Also follows from it: the saved rows of the call carry `sw:["LEVEL_HISTORY_REPAIR"]` (insight-model.js 770, 811-812) and the browser keeps the call's record under a new key `apex.liveCall.v4.LEVEL_HISTORY_REPAIR` (insights.js 165). No session has run on version 4 yet, so no shown record is lost.
- Proof: `diff research/ui30/doc194/07_work/copy/apex/static/insight-model.js apex/static/insight-model.js` -> `11c11`, 227 changed lines (diff/insight-model.js.diff). By reading only: I did not measure a changed number on the page.
- Fix if the owner did not say yes: line 11 back to `LEVEL_HISTORY_REPAIR: false,     // recommended true: an ordinary late print no longer erases the tested levels`. Only tests/levels_oi_25dec.cjs names the switch and it sets it itself; not rerun with the line changed.

### P2 (B) index.html and style.css were edited by hand; the generators no longer make them
- Proof: mk.py and css.py run into gen/, then cmp: "index.html differ: char 9596, line 144", "style.css differ: char 20911, line 287".
- Three hand edits: index.html 144-145 (the paragraphs under "How the six-row score works"), index.html 329 (link "Compare 24 after costs ↗" to /shadow-24), style.css 287-288 (two rules `.shadow24-link`).
- Loss: the next run of the generators (the rule of docs/196 section 2) removes the link and puts back the paragraph of 26 Dec.
- Fix, proven: gen2/mk_fixed.py and gen2/css_fixed.py differ from the generators by three replacements only (`diff` shows mk.py 141-144 and one new pair after 161; css.py two lines after 246). Their outputs are byte-identical to the installed files (cmp).

### P3 (B) docs/196 item 17 is still open: "15m call below" under a CALL
- apex/static/panels.js 881 and 891 (`STEP4`), before the first average-price reading of a call.
- Proof: `node research/audit213/page/proof/step4_label.cjs` (runs the installed lightRow) -> `CE => Average price rule · 25400 CALL 15m call below ○ waiting`.
- Fix: the two lines of research/ui30/doc194/07_work/07b_label.patch. Applied on a copy (proof/panels_fixed.js): `CE => ... 15m put below`, `PE => ... 15m call below`; the file parses.

### P4 (B) The new tag "No rules · sell" is cut in the events list
- apex/static/app.js 2467 (was "RAW sold"). The tag box is 124 px wide with an ellipsis (style.css 1326, 1331-1333).
- Proof: proof/raw_tag.js in the installed page at 1366 and 1536: "No rules · sell" needs 128 px, has 122 (cut); "No rules · buy" 122 of 122 (no spare). The engine sends this event at every sale of the no-rules book (engine_main.py 1011, 3244, 3639).
- Fix: `"RAW-ENTRY": "No rules buy", "RAW-EXIT": "No rules sell"` -> 114 and 119 px, measured (proof/raw_tag_fix.js). No test pins the words.
- Older than ChatGPT, same list: "Straddle spike" needs 129 of 122, cut.

### P5 (C) One figure, two names: "signal price" in app.js, "rule price" elsewhere
- Seen with a trade on and the folds open (pics/allopen_held_eval.json, 4 places): session-panel.js 287, 306, 308, 387; the engine's sentence "by the rule's price" (decision_commentary.py 259, cmt_pair.py 51 and 53).
- Fix: the same word in those seven places. No test names the session-panel words.

### P6 (C) The new page /shadow-24: one text of 11 px, developer words
- research/audits/doc210/display.py 171 `.kicker{font-size:11px` and 113 "ApexOptions / Doc 210 / Paper only"; also "Peak handoff 1250 µs", "Crossed 95 ms during handoff", book codes (conductor_alt), rule codes (failed_thrust). A light page beside a dark dashboard.
- Proof: shadow/sample_live_1366x768.png and its measure: `small: [[11, "ApexOptions / Doc 210 / Paper only", "kicker"]]`.
- Fix: `font-size:11px` -> `font-size:12px`; the words need the owner's say.

### P7 (C) index.html 107: aria-label "Conductor books compared with the trade", the strip says "Live books"
- Proof: `grep -n "Conductor books" apex/static/index.html`. Fix: one more pair in the label list of mk.py.

## The questions
- **What was changed in my files** (diff/): app.js 46 places (words: signal price, best price, paper purchase, CALL/PUT, No rules; strip "Live books · n of m other books read"; `v.buysFrom`), live-card.js 7 (first answers, PAID pointer by basis, BOOKED TODAY, a paused total after 09:15 ends the wait, `data-waiting`), live-card.css 3 (total 78/108 px, was 92/128; a block for 700-880 px), panels.js 15 (CALL/PUT), commentary.js 2, voice.js 2, index.html 19, style.css 2. shadow24.js is new.
- **The 17 points of docs/196 4.2**: mended and seen on the page: 1 (a reload inside a pause keeps the paused total and the tiles, pics/flatgap_reload*), 3 (VIX change, with a close I supplied, pics/vixprev_*), 5 (strip words; one label left, P7), 7 (no CE/PE in 50 open folds), 14 (BOOKED TODAY + RESULT NOW = the header's today). Mended in code with passing tests, not seen: 4, 6, 9, 11, 12. Not my file, not looked at: 2. Partly: 8 (P5), 10 (RAW is gone, the new tag is cut, P4; the health fold still says "Numeric in a verified render"). 13 looked at: the "overlap" the measure reports is the line box of the Nifty figure over the small line "Fut H … L …" by 3 to 4 px, nothing visible; still reported. 15 is the test page. 16 not seen by me either. Open: 17 (P3).
- **Mends of 25/26 Dec written over: none.** Seen: complete book names in the two boxes, RESULT NOW, "PROFIT LOCKED · SELLS AT 167.76", "STOP 135.50 · −₹11,540", "PROFIT LOCK 167.76 · +₹13,580", one arrow on the line of the total, "best score now", the dash on unanswered tiles, header links (Trades, Scores at 1366; Trade, Trades, Scores at 1536; the same with the VIX change shown), "Fut H 25,515.80 L 25,393.00". In code, unchanged: K2-13 (`bids: 6`, live-card.js 10), K2-14 (app.js 477). score-trail.js/.css, folds.js, held.js, book-names.js, panel-state.*, twins.css, session-panel.css are byte-identical to 26 Dec 10:32. Line endings kept in all nine files.
- **shadow24.js** (36 lines): loaded only by the gateway's route /shadow-24 (gateway.py 245 puts it in place of `<!-- live-refresh -->`). It renews the comparison page of the 24 shadow books every 5 s while its status is Tracking or Starting, keeps search and sort, says "Refresh failed · showing the last snapshot" or "Final snapshot". The dashboard reaches it by the link beside the heading "Shadow books today" (13 px, not cut, pics/shadow_head_*).
- **Console errors**: none from the page in any scenario. Only the test server's own 404s (indicators_8885.json, favicon.ico).

## Checked and fine
- Pictures at 1366x768 and 1536x830: held_win, held_lose, flat, sale (before, after), pending (signal, bought), closed, gap20 (inside, after), flat with a reload inside a pause. 0 texts under 12 px (also with all 50 folds open), nothing cut but the hidden reader line, no sideways scroll, card 376 px in every state.
- Money: held_win header +₹25,726 today = BOOKED TODAY +₹20,810 + RESULT NOW +₹4,916, capital ₹1,25,726; held_lose 20,685 − 2,907 = 17,778; sale 20,810 + 16,772 = 37,582, after it Today +₹34,149 = header; closed +₹18,631 in header, card and trades line; gap20 20,810 + 5,579 = 26,389.
- Score: the tiles add up to the total in 14 of 16 measured moments (held_win 3 −2 +14 +14 +11 −14 = +26). The two others are inside a data pause: a tile that is waiting keeps its last figure with the words "waiting · 13 s" (Market evidence ▲ +4) and the total leaves it out (FOR 46 − AGAINST 19 = +27, "6 of 9 answered"), so the figures on the tiles add to +31. Rule of live-card.js 125, unchanged since 26 Dec 10:32. Not ChatGPT's; the owner may still read it as a mismatch.
- 40 s watch of a held trade at 1536x830 (pics/watch_held_win.json): 397 samples, nothing vanished, emptied or changed height; one header-sized link appeared once at 0.1 s and stayed.
- 62 page test files pass on the installed page (run/node_tests.txt); the 63rd is a helper that wants an argument.

## Not checked
- Before 09:15 and until the first total ("Market not open yet", "Buys from 09:25"): no tape before 09:28. Unit tests only.
- The pill NEAR STOP, "Nifty, auction", K2-14 after 15:30 on an expiry day: not reachable in the seven scenarios; code lines unchanged.
- Whether the broker's "close" for India VIX is yesterday's close (engine_main.py 4130): needs the live feed. With it the header shows the change under VIX; links stay at 1366 and 1536, at 1280 only Scores and Panels remain.
- /shadow-24 with real data and a gateway. Sound. A real screen. 1920x1080; the 700-880 px block.
- A changed number on the page from the switch of P1 (read from code only).
- Whether tests were weakened to pass: another auditor's.
