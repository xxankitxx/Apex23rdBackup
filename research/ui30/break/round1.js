export const meta = {
  name: 'break-the-new-page',
  description: 'Six fresh agents try to break the finished page, four mend what is proven, three check again',
  phases: [
    { title: 'Break', detail: 'whole trades, faults, numbers, every panel, the owner\'s eye, Monday morning' },
    { title: 'Mend', detail: 'one agent for each group of files' },
    { title: 'Check again', detail: 'three agents repeat the failed cases and look once more' },
  ],
}
const BASE = `Project: D:/ApexOptions, a paper-trading dashboard. Read D:/ApexOptions/research/ui30/BREAK.md first and follow it; it names what else to read and the limits.
Hard limits: no engine replay, no live engine, no gateway on live ports, no full test suite, no git commit/stash/checkout/reset, no package installs, nothing leaves this machine, never open or print the secrets folder or a credential. Stop every process you start and none that you did not start.
For code questions use graphify first (graphify def/callers/outline NAME), then read only the lines it points to. Do not run graphify update. Python is "py -3.13". Scripts end within a minute, or run in the background.
Your answer is data for the coordinator, not a message to a person. Plain short sentences.`
const FAULT = { type: 'object', properties: {
  id: { type: 'string', description: 'your letter and a number, for example K2-3' },
  grade: { type: 'string', enum: ['A', 'B', 'C'] },
  seen: { type: 'string', description: 'what the owner would see, in one or two sentences' },
  where: { type: 'string', description: 'scenario, second, window width, or test name' },
  evidence: { type: 'string', description: 'picture or log path, and the numbers' },
  cause: { type: 'string', description: 'file:line and why' },
  fix: { type: 'string', description: 'the smallest fix, exact enough to apply' },
  group: { type: 'string', enum: ['card', 'score', 'page', 'python'], description: 'card = live-card/score-trail js+css; score = insights.js, insight-*.js, insights.css, panel-state, session-panel, dashboard-health, session_evidence.cjs; page = index.html, style.css, folds.js, app.js, held.js, commentary.js, voice.js, panels.js, twins.css, book-names.js; python = apex/**/*.py' },
  twice: { type: 'boolean', description: 'seen at least twice' } },
  required: ['id', 'grade', 'seen', 'where', 'evidence', 'cause', 'fix', 'group', 'twice'] }
const FOUND = { type: 'object', properties: {
  faults: { type: 'array', items: FAULT },
  held: { type: 'array', items: { type: 'string' }, description: 'what you tried and could not break, with the count' },
  notChecked: { type: 'array', items: { type: 'string' } },
  forOwner: { type: 'array', items: { type: 'string' }, description: 'at most 5 facts the owner should know, plain words, each with its number' } },
  required: ['faults', 'held', 'notChecked', 'forOwner'] }
const DONE = { type: 'object', properties: {
  results: { type: 'array', items: { type: 'object', properties: { id: { type: 'string' }, outcome: { type: 'string', enum: ['mended', 'not a fault', 'left'] }, how: { type: 'string' } }, required: ['id', 'outcome', 'how'] } },
  tests: { type: 'array', items: { type: 'string' }, description: 'each test file run and its count' },
  problems: { type: 'array', items: { type: 'string' } } }, required: ['results', 'tests', 'problems'] }
const report = l => `Write your report to research/ui30/break/${l}.md (under 80 lines) as you go, so that nothing is lost if you are cut off.`

const K = {
  K1: `YOUR PART (letter K1): whole recorded trades, from signal to sale, in a real browser at speed 1. Test server port 8861, Chrome 9861. ${report('K1')}
Run full_orb, full_apex, full_loss, the fourth tape (the call trade), pending, sale and old_book. With the ten-a-second watch count on #liveCard, #liveTiles, #liveSmall, #sessionTrades, #lights, #liveAccounts: appeared, vanished, emptied, greyed, changed height. In a second run open every fold and count the same there.
At the same time sample the page five times a second: is the printed total the total of ApexInsights.view(); do the nine tiles add up to it; does the word fit it; how often does the number move in a minute (it must be alive), how often does the word flip; does the line of the score advance; is the profit the account's own at that second; does the heading carry the complete name of the book from the first moment of the order to the end; what happens in the 5 seconds around the purchase and around the sale.
Then one trade after another: does anything of trade A (score, line, tiles, cost, stop, name, colour) stand under trade B's heading, even for half a second? Also: two purchases of the same option, a call after a put, a sale and a new signal within 10 seconds.`,
  K2: `YOUR PART (letter K2): everything that can go wrong around the page. Test server port 8862, Chrome 9862. ${report('K2')}
Run gap3, gap20, stall, engine_stall, clock2, clock6, observer_off, no_files, closed. Press F5 while flat, while an order is pending, in mid-trade and just after a sale. Hide the tab for 60 seconds and come back. Open two tabs. Stop and start the test server under the open page (a gateway restart); cut and restore the connection; let the engine restart in mid-trade; make localStorage full, blocked, damaged; let side files come late, half-written, or with yesterday's date; open the page at 09:00 before the session and across 09:15; pass 15:30.
After each: does anything vanish, grey out or stay empty; does an old value ever look fresh; is the age printed; does the page recover by itself without F5, and how many seconds does it take; is a total, stop or profit ever wrong; is there an error in the console?`,
  K3: `YOUR PART (letter K3): the numbers. Test server port 8863, Chrome 9863. ${report('K3')}
Use the independent calculator research/ui30/check/oracle.mjs and the records (data/paper, data/evidence, the tapes). On all four tapes take 300 random seconds (240 with a trade held) and compare every figure and word on the first screen AS PRINTED on the page with what it must be: book name, strike, side, expiry, lots, units, total, nine points, plus and minus sum, word, profit in rupees and per cent, price paid, price now, stop, target, near stop, profit lock, time held, time left, cost, result if sold now, today's figure, won and lost, levels, stocks, lights, trades table, accounts table. If the calculator and the page differ, find out which is wrong from the raw record.
Then the eight account trades of 23 and 24 December: rupees and per cent at the sale against the account's own record.
Then made-up edge cases through the page's own functions: locked floor, expiry-day trade, zero and minus zero, a loss larger than a lakh, 2,000 units, bids for part of the quantity, a missing price, an option at 3 rupees, a trade carried over a gap, a total of exactly +20, -20, 0, a tile at 0.4 or -0.4, eight or three answers.`,
  K4: `YOUR PART (letter K4): every panel, top to bottom. Test server port 8864, Chrome 9864. ${report('K4')}
Go through research/ui30/check/panels_all.csv row by row on the finished page, closed folds and opened folds, at 1366x768 and 1920x1080, with a trade held and without one. LOOK at every panel. For each row write in research/ui30/break/K4/panels_result.csv: where it is now, what question it answers, what it showed, and yes or no for: in the planned place; says something true and useful; readable (12 px or more, contrast 4.5 or more, nothing cut off, nothing overlapping); no developer words, no codes, no sentence over 16 words outside a "why" or tooltip; its figures move or carry their time; its title says what it answers; not greyed or empty without a plain reason.
Check that every panel the owner once asked for still exists. Count words and numbers on the first screen, on the whole page with folds closed, and with folds open, against the old page (research/ui30/build/static_before). Name the five least useful things still on the first screen and the most useful thing that is missing there.`,
  K5: `YOUR PART (letter K5): the owner's eye. Test server port 8865, Chrome 9865. ${report('K5')}
Make pictures at 1366x768, 1536x864, 1920x1080 and 1280x720 of: flat with a candidate, flat without one, order pending, held and ahead, held and behind, near the stop, profit locked, just sold with a gain, just sold with a loss, after the close, first minute after 09:15. Look at each for five seconds as a person who is not technical and is losing money: which book, which option, how much am I up or down, what is the total score and is it good or bad, is it rising or falling, where will it be sold, what should I do. Write down for each picture what can be read in five seconds and what misleads. Judge the words HOLD, SPLIT, AGAINST, TAKE, NO CLEAR LEAD, STAY AWAY, and anything contradictory side by side.
Then names: put every book of apex/static/book-names.js into the card's heading, the trades table and the accounts table at 1280, 1366, 1536, 1920 and 2560 and at 125 % and 150 % zoom: the complete name must be readable, never cut, never running into its neighbour. With all folds open search the visible text for codes (RAW, ts_c20_9y, apex_edge, spot_orb45, c20, exe, PE, CE and every key of the names table).
Then colour-blind views (Emulation.setEmulatedVisionDeficiency) and a dimmed screen: is gain or loss, for or against, still told by a sign or a word?
The coordinator's own doubts, for you to judge: a tile of -1 is painted as red as one of -14; the empty 32 px strip under the header when nothing is wrong; the row "NOTE · No remark on this trade yet."; HOLD standing beside NEAR STOP; the row of lights repeating two of the nine tiles; the half-empty middle of the card while flat; whether the owner can tell that the total does not decide the trade.`,
  K6: `YOUR PART (letter K6): Monday morning. Test server port 8866, Chrome 9866, APEX_PORT 9466. ${report('K6')}
(1) What the engine publishes now against research/ui30/build/before_py and git: size of a publication, time to make it (small timing on recorded data, not a replay), any exception path that could stop a step; a book, option or trade shape the new code does not expect.
(2) The way the owner starts it: run_apex.py, launch.py and the scripts they call, up to the page being served; are all new static files served; does a browser that still has yesterday's page get the new one; does tests/test_install.py know the new files.
(3) The observer worker apex/session_evidence.cjs: starts, writes the same file format, names its version; do the nightly readers (apex/engine/track.py, research/live23dec, research/shadow30/track.py, research/loss30/count_checks.py, anything else that reads data/evidence or data/paper/readings_*) still understand it.
(4) Cost of the page on the same recorded minute, old page files against new: time per publication, longest task, memory after 15 minutes, number of listeners and timers.
(5) Going back: follow the way back in research/ui30/STATE.md on a COPY and show that the old page then works with today's Python files.
(6) Tests: list every test file that touches changed files; run them in parts of under two minutes, several at once at most two; research/summit16dec/parity.py must say ALL MATCH (run it in the background, it needs about two to four minutes). Name each failure and whose it is.`,
}
const ask = (l, ph = 'Break') => () => agent(`${BASE}\n\n${K[l]}`, { label: `${l} ${ {K1:'whole trades',K2:'faults and reloads',K3:'numbers',K4:'every panel',K5:"the owner's eye",K6:'Monday morning'}[l] }`, phase: ph, schema: FOUND })

phase('Break')
// Three chains, so that at most three browsers run at once on this laptop.
const chains = await parallel([['K1', 'K2'], ['K3', 'K5'], ['K6', 'K4']].map(c => async () => { const o = []; for (const l of c) o.push([l, await ask(l)().catch(() => null)]); return o }))
const found = Object.fromEntries(chains.filter(Boolean).flat())
const missing = Object.keys(K).filter(l => !found[l])
if (missing.length) log('No answer from: ' + missing.join(', '))
const all = Object.values(found).filter(Boolean).flatMap(r => r.faults)
log(`${all.length} faults: ${['A', 'B', 'C'].map(g => all.filter(f => f.grade === g).length + ' ' + g).join(', ')}`)

phase('Mend')
const FILES = {
  card: 'apex/static/live-card.js, live-card.css, score-trail.js, score-trail.css and their tests (tests/live_card_25dec.cjs). Test server port 8871, Chrome 9871.',
  score: 'apex/static/insights.js, insights.css, insight-model.js, insight-flows.js, insight-levels.js, insight-stocks.js, insight-research.js, panel-state.js/.css, session-panel.js/.css, dashboard-health.js, apex/session_evidence.cjs and their tests. Test server port 8872, Chrome 9872.',
  page: 'apex/static/index.html, style.css, folds.js, app.js (keep its CRLF line endings), held.js, commentary.js, voice.js, panels.js, twins.css, book-names.js and their tests. Test server port 8873, Chrome 9873.',
  python: 'apex/**/*.py and their tests. APEX_PORT 9474. Display and records only: never a trading rule, a fill, an order or a switch of config.py. After touching summit.py, paper.py or conductor.py research/summit16dec/parity.py must say ALL MATCH.',
}
const groups = Object.keys(FILES).filter(g => all.some(f => f.group === g))
const mended = await parallel(groups.map(g => () => agent(`${BASE}
You mend. You alone may change these files now: ${FILES[g]} No other file; if a fault belongs elsewhere, say so under problems.
Faults found by fresh testers (some may be wrong, some may say the same thing twice): ${JSON.stringify(all.filter(f => f.group === g))}
For each: make it happen first (a failing test, or the page itself), find the true cause, make the smallest change that removes the cause, show it gone, run the tests of the files you touched (never weaken an expectation; change one only if the old behaviour is what the owner called wrong, and say so). Grade A first, then B, then C as long as the change is small and safe. The score's formula, weights, limits and the five switches stay as they are. Do not add words to the first screen; prefer taking away. A fault that is no fault: say why. Write research/ui30/break/mend_${g}.md (under 60 lines) as you go.`, { label: `mend ${g}`, phase: 'Mend', schema: DONE })))
const mend = Object.fromEntries(groups.map((g, i) => [g, mended[i]]))

phase('Check again')
const again = (n, ls, port, what) => () => agent(`${BASE}
You check again, with fresh eyes, after others mended the page (letter ${n}; test server port ${port}, Chrome ${port + 1000}; ${report(n)}). You change nothing under apex/ or tests/.
Faults found in the first round: ${JSON.stringify(all.filter(f => ls.some(l => f.id.startsWith(l))))}
What the menders say: ${JSON.stringify(mend)}
1. Repeat every fault of grade A and B yourself: gone, or still there? 2. ${what} 3. Did the mending break something that held before? Report only faults that are there NOW.`, { label: `${n} again`, phase: 'Check again', schema: FOUND })
const second = await parallel([
  again('R1', ['K1', 'K2'], 8867, 'One whole trade at speed 1 with the watch, one F5 in mid-trade, one 20-second gap, one gateway restart.'),
  again('R2', ['K4', 'K5'], 8868, 'Look at the whole page once more, flat and held, at 1366x768 and 1920x1080, folds closed and open, as the owner would.'),
  again('R3', ['K3', 'K6'], 8869, 'Compare 100 new random seconds with the independent calculator; run all page tests and the Python tests of the changed files once, in parts.'),
])
return { found, missing, mend, second }
