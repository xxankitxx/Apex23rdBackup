# Mender of the group "score" (25 Dec 2026, 20:25 to 22:35)
Work folder `research/ui30/break/mend_score/`: `m1`..`m9_*.py` the exact replacements (argument: the root of a tree; each wrote its
file in one go with apex.fsutil.replace; every change was first tried on a copy of the page and its checks, deleted at the end),
`before/` my files as they stood at 20:50, `run_tests.sh`, `rfinal.txt` the last run, `*_eval.js` what the browser was asked, `pics/`.
New checks: `tests/mend_score_25dec.cjs`, 16 cases, each failed before its mend. Before any change the 21 page checks of my files passed (`base.txt`).
To take one mend back: put the old text of its `m*.py` in the place of the new one. Nothing is committed.

## Installed (each also has its line in MENDED.md)
- 20:50 **K2-4 B** insights.js: a delay standing at the limit of 5 s flipped Live / PAUSED (K2: 34 times in 160 s). Off over 5 s, on again only
  within 4.5 s (`lagSide`). The limit stays. m1. Page, clock 6 s slow, 45 s: 0 changes (`pics/clock6.png`; it stood at WAITING all the time).
- 21:03 **78 C** insights.js: line "Its own record" also says "losing trades · WORD n, average, worst". m2. Not seen on the page (needs a record).
- 21:12 **179 C** dashboard-health.js: the heading of the card is compared with the complete name of the book that holds the trade;
  "WRONG BOOK NAME ON SCREEN" after 1.5 s. m3. Page, held trade: "total and call shown" with the right name.
- 21:12 **45, 160 C** dashboard-health.js: "word changed n times · shortest Ns" in the fold Dashboard status. m3. Seen on the page.
- 21:12 **16 C** dashboard-health.js: counts kept by day in localStorage (`apex.visible.days.v1`), the day before shown in the fold. m3.
  On the page the store is written; the line "The day before" needs a second day (node check only).
- 21:24 **62 C, half** insight-model.js: `peerView(s).why` says why the list of books cannot be shown. Not enumerable, records unchanged. m4.
- 21:37 **K2-7 B** insights.js: a kept score without its small lines is not taken back after F5 (before: no total, a warning each second). m5.
- 21:54 **dead style rules** insights.css 137-182: 12 rules gone, 20 lines. m6. `css_eval.js` at ten widths, 1536 to 360: header the same.
- 22:13 **K2-8 B, score half** insights.js: view().stocks and .queue carry `ageMs`; the card (installed 21:56) prints it. m7.
- 22:13 **137, score half** insights.js: view().cost.inOut without a trade, from an observer packet at most 4.5 s old. m7 (after
  `mend_card/for_score.py`, limit added). Page, 30 s waiting: "Buying and selling now costs about ₹639", steady after 3.6 s (`pics/flat.png`).
- 22:18 **K6-13 C** session_evidence.cjs: the Lab is "late" in the day file only beyond the 22 s up to which it is taken. m8.
- 22:21 **K2-12 C** insights.js: the wait for three answers after a start is kept for each option, not for the tab. m9 (after K2/fix3.py).

## No fault, or left
- **faults_all.json, group score**: K1-2, 4, 5, 6, 8, 12, K3-2, K3-14 were mended by the coordinator before I began; K6-13 is above.
- **K5-1 A** (TAKE / STAY AWAY read as orders): left. The coordinator's note of 21:45 in MENDED.md: the words stay, owner's decision list.
- **13** (seconds after a strike change): no fault that I could make. `row13.cjs`: with an earlier frame the queue row never says "Building
  queue history" / "Need 10s history"; it answers through the other premiums (quality 0.22) and its detail says "ATM moved; queue history
  for 25200CE restarts for 10 s". The seconds count from a start or a gap because only then there is no earlier frame.
- **58** (least distance of the two levels): left for the owner. It needs a number of points. The engine's own width of a level (1.5 to 6)
  would not change what the judge saw (levels 5 and 7 away), and leaving out a level the price stands on hides a true wall.
- **179, version of the call**: left. The observer's packet to the page does not carry it (only its day file, session_evidence.cjs 693).
- **101, 103, 156**: for the owner, as the task says.

## Belongs to another file
- 62, second half: the mender of page prints `peerView(s).why` since 22:17 ("Conductor books · unavailable: the list is for another trade").
- K2-3 (no line says why the score is paused for a delay): app.js, installed by the mender of page at 22:17.
- app.js 233-234 hides the strip of books at the same single limit of 5 s that K2-4 flipped on (read, not seen).
- insights.css line 10 and 216-217 are dead or doubled in the same way as the twelve rules; outside the range given, left.

## Not checked
- No watch longer than 45 s, none at a purchase or a sale. K2-7, K2-12, 78, the wrong-name alarm and the 4.5 s limits: node checks only.
- `tests/test_page_scripts.py`, parity and `graphify update` were not run (whoever is last).
- shot.mjs cannot use a fixed Chrome port (`--port 9872`: "Chrome did not start"); I ran it with its default port and my own folder.
