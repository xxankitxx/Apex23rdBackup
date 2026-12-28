# The owner's screen: brief for 30 agents (25 Dec 2026)

**The owner's words:** "improve the way my scoring system is displayed on the UI. I still do not see it properly accomplished and many panels still remain greyed out, score does either get
displayed or the panels keep appearing and vanishing or the scoring system is too difficult to understand. I wanted my live panel to properly display the complete name of the book that is taking the
trade along with properly displaying the total score for that trade in a dynamic manner. All of these have not been accomplished properly."

The five faults: **F1** panels greyed out. **F2** score missing. **F3** panels appear and vanish. **F4** score hard to understand. **F5** live panel must show the book's complete name and a total score that moves.
The owner is not technical and judges by eye in seconds during a live trade. They like dials, bars and badges, one figure the biggest; wordy panels low or folded; no cut-off text; no developer words.

## Known facts
- Measured, the SIX-ROW evidence score while a trade was held: 23 Dec shown in 969 of 3,521 records, 800 on/off switches; 24 Dec 4,401 of 4,661, 201 switches. Data: `data/evidence/<day>.jsonl` (one record about a second: contract, trade, reading [net, covered, score, grade, ..], detail of six rows, votes, halted, guard).
  Some fixes (clock lag, trade card, premium forecast, version 3 of the call) went in on the evening of 24 Dec and have never been seen live.
- There are TWO scores on the same -100..+100 scale: the six-row score (`ApexEvidence`, insight-model.js `assess/evaluate`) and the call total (`callTotal`, up to 9 readings held, 6 flat, one of which is the six-row score).
- The preview page (`apex.preview_server`) cannot show LIVE scores ("invalid publication or position"), so nobody has seen the finished page with a trade on. That is why faults got through.
- Files: apex/static/index.html, app.js (position band, panels, `stale`), insights.js (LIVE scores, `#posCall`, `#insCall`), insight-model.js (score), insight-flows/levels/stocks.js (readings), insight-research.js + apex/dashboard_evidence worker (observer),
  panels.js, session-panel.js, dashboard-health.js, voice.js (`BOOK_NAME`), style.css, insights.css; apex/gateway.py; engine publish: apex/engine_main.py `publish`. How to read the panel now: docs/188. History: docs/187 items 1-10, docs/190 sections 1, 4, 6.

## Rules
1. **Display only.** Never change a trading rule, a fill, an order, or anything the engine decides. "Keep the score": the readings, weights and formula stay as they are (CALL.version unchanged); how the result is held, worded and drawn may change.
2. Honest screen: never invent a number, never show an old value as fresh. An old value may stay on screen, clearly marked with its age, instead of vanishing. The score has not been shown to pick winners (docs/190); one short line may say so.
3. NO engine replay, no full test suite, no live engine start, no gateway on port 8788 or the live ports. Your own test servers: the port in your assignment only. Stop every process you start. Never stop one you did not start.
4. Never open or print `secrets/` or any credential. No package installs. No git commit, stash, checkout or reset (the tree holds weeks of uncommitted work). No web services; nothing leaves this machine.
5. Python is `py -3.13`. Browser: headless Chrome at "C:/Program Files/Google/Chrome/Application/chrome.exe" with your own `--user-data-dir` under your work folder and `--headless=new`; drive it over DevTools from Node's built-in WebSocket if you need clicks. LOOK at your screenshots with the Read tool.
6. CLAUDE.md: use graphify (`graphify def/callers/outline`) before grep. Do not run `graphify update`. Edited files keep their line endings (most here are LF).
7. Phase 1 agents (01-12) change NOTHING outside research/ui30/. Work in research/ui30/agents/NN_work/ (under 20 MB), report research/ui30/agents/NN.md (under 100 lines, plain words, file:line for each cause). Scripts end within a minute or run in the background.
8. Check before claiming: each fault needs a cause seen in the code AND shown in recorded data or on a page. Say what you did not check. Final message: at most 14 lines.
