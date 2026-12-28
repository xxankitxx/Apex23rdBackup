# Verifier "page_v" — the seven findings of auditor "page" (28 Dec 2026, 03:53 to 04:10)

Folder: research/audit213/page_v/ . proof/ = my scripts and measures. fixed/ = four page files with the proposed fixes applied (copies only). gen/, gen_fix/, gen_p7/ = generator outputs. tests_base.txt, tests_fixed.txt = 32 page test files run on my own copy before and after the fixes. Nothing outside this folder was changed. No server was started. My browser ran with the network blocked and has ended. The bulky copies (tree/, site/) are removed.

## Result: 7 of 7 CONFIRMED. None touches what an account buys or sells. One proposed fix (P5) is only partly right.

| id | verdict | made to happen by me | proposed fix |
|---|---|---|---|
| P1 | CONFIRMED | yes, the row; the tile and total by reading | right, but it is the owner's choice |
| P2 | CONFIRMED | yes | right |
| P3 | CONFIRMED (older than ChatGPT, left open) | yes | right |
| P4 | CONFIRMED | yes, with the fallback font | right |
| P5 | CONFIRMED | yes, the page part | page part right; engine part short and breaks two pinned test lines |
| P6 | CONFIRMED | yes, on a made-up report | right, one more place |
| P7 | CONFIRMED | by reading | right |

## P1 — a switch that was OFF is ON
- `node proof/p1_switch.cjs` loads the installed insight-model.js: LEVEL_HISTORY_REPAIR true, turned() = ["LEVEL_HISTORY_REPAIR"], version 4. The copy of 26 Dec 10:32: false, turned() = [].
- The installed insight-levels.js, same publications, last print stamped two seconds late. Switch as installed: support 25000 kept, row value 39, quality 0.150. Switch as on 26 Dec: support none, value none, quality 0. So the row "Support & resistance" differs.
- The step from that row to the tile "Market evidence" and TOTAL SCORE is read from the code (insight-model.js 600), not measured.
- docs/196 section 6 is headed "Waits for the owner — do not build without a yes"; item 9 (line 142) is this switch. In docs 198 to 213 I found no owner's yes; docs/199 line 52 and docs/201 line 68 only report it as done. What the owner said to ChatGPT outside the documents I cannot see.
- The grade rule is new too: `gradeSupport` has 0 hits in the 26 Dec copy. Then: lower end >= 35 (line 90). Now: 3 to 1 and two margins of 35 % (lines 112-140).
- Fix (line 11 back to false): on my copy the file parses, turned() is [] again, and the same 30 of 32 test files pass before and after. The other two fail both times for files I did not copy (apex/forecast_lab/core.py, data/paper/trades_*.csv). The last commit (22 Dec) has no such switch, so the 26 Dec copy is the only earlier state. An owner's yes would make the installed line right instead. There is no replacement for the grade rule.

## P2 — the generators no longer make the installed page
- I ran mk.py and css.py into gen/: "index.html differ: char 9596, line 144", "style.css differ: char 20911, line 287". Differences: index.html 144-145 and 329, style.css 287-288. Nothing else.
- The auditor's patched generators, run by me into gen_fix/: both files byte-identical to the installed ones.
- Installed index.html and style.css were both written 28 Dec 01:19:45. mk.py last changed 26 Dec 12:16, css.py 26 Dec 10:41. No test names the generators.
- Fix: three replacements in the two generator scripts only. Small remark: the paragraph replacement in mk.py has no assert, so it would pass silently if the old text ever changed.

## P3 — "15m call below" under a CALL
- `node proof/p3_lights.cjs` (my own cut of the installed lightRow): CALL with no reading -> "25400 CALL 15m call below ○ waiting". With the first reading -> "15m put below ✓ yes" (insight-levels.js 1071 names the opposite side).
- It was so before ChatGPT. It is row 17 of docs/196 section 4.2, "needed before Monday 09:15", and was not touched.
- Fix applied on my copy (fixed/panels.js): CALL -> "15m put below", PUT -> "15m call below". The file parses. The six test files that load panels.js pass as before. With no option at all the label becomes "15m below".

## P4 — "No rules · sell" is cut
- My rows in the installed list #ev, headless Chrome, 1366x768 and 1536x830 (proof/p4_measure.jsonl). The network was blocked by rule, so the page's second font (Segoe UI) was used, not Chakra Petch.
- "No rules · sell" needs 125 px, has 122: cut. "No rules · buy" 122 of 122. The words of 26 Dec: "RAW sold" 86, "RAW bought" 107.
- The auditor's 128 px differs from my 125: most likely his run had the web font. The tag is cut in both measures.
- The engine sends RAW-EXIT for the book RAW (engine_main.py 3244, 3639; the book is made at 1011).
- Fix: "No rules buy" 113 px, "No rules sell" 116 px of 122 in my measure (auditor: 114 and 119). No test pins these words. Older fault, same list: "Straddle spike" 126 of 122, cut.

## P5 — "signal price" in one file, "rule price" in others
- `node proof/p5_words.cjs` runs session-panel.js 305-308 with the file's own helpers: "Held trade money · estimate on the rule price · net −₹1,576 · at the rule price before charges +₹5,850".
- app.js has "signal price" in 11 places and rewrites the engine's words in the events list only (2469). The 26 Dec copy of app.js had 0 "signal price" and 13 "rule price". So the split is new.
- Page part of the fix (four strings in session-panel.js): right. On my copy the nine test files that load the file pass as before; no test pins the four strings.
- Engine part: the list is short. The same wording is also at decision_commentary.py 262 and 313, commentary.py 400-401 and 511, voice.py 74, paper.py 223. With the fix as written two names remain.
- tests/test_pair_remarks_25dec.py lines 27 and 29 pin the two sentences of cmt_pair.py; they fail unless changed with it. Words only; the engine part can wait until after the session.

## P6 — the page /shadow-24
- `py -3.13 -B proof/p6_render.py` calls the project's display.render with two made-up books; measured in headless Chrome at 1366x768 (proof/p6_measure.json).
- One text under 12 px: 11 px, "ApexOptions / Doc 210 / Paper only". All other texts 12 to 14 px, the heading 40.
- Body ground rgb(244,246,248): a light page. Lines on it: "Frames sent / processed", "Peak handoff — µs · Crossed 95 ms during handoff", "Prepare 300 µs · Publish 200 µs".
- gateway.py 230-245 serves it; index.html 329 links to it. No real report exists yet; none was seen.
- Fix right. No test names "Doc 210", "kicker" or "Paper only". Also line 110: the tab title ends in "· Doc 210".

## P7 — aria-label "Conductor books compared with the trade"
- index.html 107 has it; app.js 2506, 2509, 2549 write "Live books · ..." (the 26 Dec copy wrote "Conductor books · ..."). Not visible on the screen.
- Fix tried: one more pair in a copy of the patched generator (gen_p7/mk_p7.py). The count check passes; the output differs from the installed index.html at line 107 only. It needs the fix of P2 first.

## Not done
- No real page with a trade on, no real /shadow-24 report, no measure with the web font Chakra Petch.
- The engine part of P5 was not applied or tested.
- Only the 32 page test files that load the four changed files were run, on my copy; no Python test.
