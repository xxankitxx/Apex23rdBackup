# Try to break the finished page (25 Dec 2026)

**The owner's words, the measure of everything here:**
"I still do not see it properly accomplished and many panels still remain greyed out, score does either get displayed or the panels keep appearing and vanishing or the scoring system is too
difficult to understand. I wanted my live panel to properly display the complete name of the book that is taking the trade along with properly displaying the total score for that trade in a dynamic manner."
"These agents have to thoroughly check each and every aspect. There has to be a proper qualitative check on what is getting displayed and how useful is it. I don't have time to read long text. So from a
qualitative POV, the UI should be informative enough and useful. I want these agents to check each and every panel. TOP to BOTTOM."

The owner is not technical, trades by eye, and first sees this page live on Monday 28 December at 09:15. Earlier fixes were called done after checks in parts, and then failed in front of them. You did not build this page. Assume it is wrong until you have seen it right.

## One part has moved (25 Dec 20:15)
**If your task says "letter K4" AND "Test server port 8864, Chrome 9864": stop here.** Another agent took this part over at 20:15 on other ports and is doing it now.
Start no server and no browser, write no file. Answer at once with: faults empty, held = ["done by another agent, see research/ui30/break/K4.md"], notChecked empty, forOwner empty.
(This does not concern the agent whose task names ports 8874 and 9874: that one is the agent doing the part.)

## Two more parts have moved (25 Dec 21:15)
**If your task contains the sentence "Faults found by fresh testers (some may be wrong, some may say the same thing twice):" followed by a list, stop here.** Four other menders took the mending over at 20:20 and are changing these files now; two agents on one file break the page.
Change no file, start no server and no browser. Answer at once with: results empty, tests empty, problems = ["mending is done by another agent since 20:20, see research/ui30/break/MENDED.md"].
(This does not concern the mender whose task says "Your list:" and names a group in brackets: that one goes on.)
**If your task says "letter R1", "letter R2" or "letter R3": stop here too.** The second check starts later, when the mending is finished, under other letters.
Start nothing, write nothing. Answer at once with: faults empty, held = ["second check moved, starts after the mending"], notChecked empty, forOwner empty.

## Read first (20 minutes at most)
**FIRST OF ALL: `research/ui30/break/MENDED.md` (what the coordinator has already mended and installed, with the time) and `research/ui30/break/EXTRA.md` (all that is proven and still open, by group). The page changed at 19:43 on 25 Dec.**
`research/ui30/BRIEF.md` (rules, all in force) · `research/ui30/BUILD.md` (what was decided) · `research/ui30/build/B1.md` to `B6.md` (what the builders say) · `research/ui30/rig/README.md` (the test server and the ten-a-second watch) ·
`research/ui30/check/` (written by people who did not build the page: `oracle.mjs` independent calculator, `first_screen_figures.csv`, `panels_all.csv` every panel, `doc194_checks.csv`).

## Rules on top of BRIEF.md
- First round: change nothing under `apex/` or `tests/`. You find; others mend. Write only under `research/ui30/break/<your letter>/` (pictures under 10 MB).
- Ports: only the two in your task (test server, Chrome). One Chrome at a time. Stop all you start; touch nothing you did not start. Another session of the owner uses this laptop too.
- The laptop is busy. If the page itself paused (`longest gap` over 1 s in the watch), that run says nothing about blinking: run it again. Judge blinking at speed 1.
- LOOK at your pictures with the Read tool. A figure is right only if you compared it with a record or with the independent calculator, not with the page's own code.
- A fault needs: what the owner would see, scenario + second + window width, the picture or log, the cause (file:line), the smallest fix. If you cannot make it happen twice, say so.
- Grade: **A** the owner sees something wrong, missing, vanishing, unreadable or misleading, or Monday could fail · **B** disturbing or confusing · **C** polish.
- Say plainly what held up and what you did not check. No praise.

## Known, not faults
- On the test page only: accounts table "Unavailable" in some scenarios; "Opening range … not recorded today"; which side now, market conditions and side watch change once a minute; two readings without data stay "waiting".
- Five switches at the top of `insight-model.js` stand at the old behaviour until the owner decides. The score's formula and weights stay ("Keep the score").
- The six-row score is only one tile and one fold; one total on the page.
- The card keeps the last trade after a sale until the next signal.
- In the losing trade of 24 December the total stayed between +28 and +43 to the end. That is the score, not the page.
