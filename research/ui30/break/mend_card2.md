# Second mender of the card, night of 25 to 26 December (23:00 to 00:55)

Changed: apex/static/live-card.js, live-card.css, score-trail.js, score-trail.css, tests/mend_25dec.cjs, tests/live_card_25dec.cjs. No other file.
Way: each change first on a copy; its new case seen failing, then passing; the real file written in one go (apex.fsutil.replace, base sha1 checked, line endings kept); nine test files run on the real tree after each install; one line in MENDED.md.

| at | item | cause | the change | seen on the page |
|---|---|---|---|---|
| 23:40 | K5-2 | The card drew whatever the score view held: an old total before the open ("+16 OLD 09:09:17"), a part total after it. | Before the open (the trade view's own "the market is not open yet") and until the first total with enough answers, option, total and tiles wait together. Levels and market cards stay. No clock time in the code. | 09:07 to 09:17:39, 1280, 1366, 1920 |
| 00:02 | K2-13 | Bids are 3 to 5 s old on a healthy page; a tag from 3 s comes and goes. | The age beside "If sold now" is said from 6 s. | held looks, no tag |
| 00:05 | K5-3 | The pill named the place, not what happens there. | "⚠ NEAR STOP · SELLS AT 138.65", "◆ PROFIT LOCKED · SELLS AT 167.76", "◎ NEAR TARGET · SELLS AT NIFTY 25,312.6". | 1280, 1366, 1920, 1024, 911 |
| 00:08 | K5-12 | Two texts, each with its own arrow; at 1280 and 1366 the long one pushed the last minute off the line. | One arrow, the last minute, big. Beside it "+9 since bought", plain, no colour. | 1280, 1366, 1920 |
| 00:09 | K5-9 | The boxes used a short name of their own. | The complete name, as the heading. Words go to a second line in the same box when they do not fit. | flat, signal, sold |
| 00:14 | K5-18 | Words that sound like the next purchase. | "best score now"; "BEST SCORE NOW, NOT BOUGHT"; after the close the small card is LAST TRADE. | flat, sold, closed |
| 00:17 | K5-6 | 1 point was painted like 14. | Tiles of 1 to 3 points on a pale ground with a thin edge (a colour, no opacity). | flat, held |
| 00:21 | K5-10 | "PROFIT NOW" over a loss. | "RESULT NOW", whatever the sign. | ahead and behind |
| 00:26, 00:31 | K2-15 | A box without words from the engine held a bare dash. | "not buying now" when the trade view says so: after the last purchase time and before the open. | 09:10, 09:15, 15:31 |
| 00:26 | K2-16 | In a pause the words about buyers and sellers had no age. | Their age from 10 s ("· 16 s old"). | case only |
| 00:38 | stop figure (new) | Not there. | "STOP 138.65 · −₹13,360", "PROFIT LOCK 167.76 · +₹13,580": the result now moved to that price, less the charge of selling taken in proportion to the price; to ₹10; kept per purchase and stop price. None for a Nifty level, an estimate, or unknown charges. | two sessions, one figure; 1280 to 1920, 1024, 911 |
| 00:42 | tiles | "waiting" under every tile. | The dash only; the count under the word of the total says it once. After the close with no total kept: nine dashes, NOT KEPT. | flat, held, closed |
| 00:44 | K5-13 | Under 1100 px one column: card 784 px at 911, rupees off the first screen. | Total and rupees side by side, line below: card 600 px. Pinned by a case (00:47). | 911x512, 1024x768 |

## Expectations that followed a decided item (no other was weakened)
- mend_25dec K3-4: "· 3 s old" at 3.1 s -> no tag under 6 s, then "· 6 s old", "· 14 s old".
- mend_25dec K1-3, three strings: "● No change since…", "▲ 5 up since bought…", "▲ 10 up since the first score…" -> "No change since the first full score (was +31)", "+5 since bought (was +31)", "+10 since the first score (was +10 on 7 answers)".
- live_card_25dec "three readings joining…": "▲ 6 up since the first full score (was +44)" -> "+6 since the first full score (was +44)".
- live_card_25dec "flat:": PULLBACK, OPENING RANGE -> the two complete names.
- live_card_25dec "sold:": NEXT CANDIDATE, NOT BOUGHT -> BEST SCORE NOW, NOT BOUGHT.
- live_card_25dec "eight answered…" and mend_25dec K2-1: a bare tile's word "waiting" -> empty.
New cases: 13 in mend_25dec (29 -> 42). live_card_25dec stays at 50.

## For another file (written, not applied)
- mend_card2/for_page.py: one line for app.js, `v.buysFrom`. With it the card says "Buys from 09:25" before buying starts. Without it: "Not buying now". The card and its case are ready for the field.

## To know
- Status line in the fold "System and events" (dashboard-health.js 249-300): while the card waits (before the open, first minutes) it says "waiting for score display" with its warning mark. Not my file, not changed.
- Stop figure: the task's example for the 24 Dec trade reads −₹11,570; the card says −₹11,530 for it, because the charge of selling is counted at the stop's price (₹226), not at the price now (₹255). It stays within about ₹10 of the page's own charge model (tape: label −₹13,360, model −₹13,352). The real sale on the tape left −₹13,464: it filled 0.10 under the stop.
- "waiting for a candidate" is still said when no option has a score yet. Not in the decision; left.
- The total the count started from ("was +31", "on 7 answers") now stands under the pointer only.
- Under 1100 px a box with long words takes two lines; the card is then 14 px taller (614 for 600 at 911 px). At 1280, 1366, 1920 the heights are as before: 376, 376, 450.
- At zoom 150 % (911x512) the stop bar is still below the first screen; the rupees are on it.
- K2-16 was not seen on the page (it needs a pause while the stocks are waited for).
- app.js, insights.js, dashboard-health.js and index.html were changed by others during the night. The last look (00:46 to 00:50) ran on the installed page as it stood then: every state right, nothing cut, nothing under 12 px, no overlap in the card.

## Tests on the real tree after the last install (00:47)
live_card_25dec PASS 50 · mend_25dec PASS 42 · mend_page_25dec PASS 10 · even_price_195 11 of 11 · giveback_195 PASS 14 · health_card_25dec 14 of 14 · dashboard_169 16 passed · doc194_missing_cases_25dec 10 of 10 · pytest test_live_card_25dec 2 passed.

## To redo
- mend_card2/edits.py holds every change as exact, counted replacements; step.sh N tries item N on a copy, installs it and runs the tests.
- Page looks: jobs/fin.json (copy), jobs/real1.json (installed page), `node drive.mjs jobs/NAME.json --par 3 --static DIR`; results `py -3.13 rep.py JOB`; pictures in mend_card2/pics; the files as they were in mend_card2/before.
