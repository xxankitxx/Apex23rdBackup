export const meta = {
  name: 'prepare-screen-proof-part-two',
  description: 'After the usage limit: finish the independent calculator, the document 194 tick list and the list of every panel, then two sceptics',
  phases: [
    { title: 'Prepare', detail: 'test page readings, independent calculator, document 194 list, panel list' },
    { title: 'Verify', detail: 'two sceptics try to prove the prepared material wrong' },
  ],
}

const RULES = `Project: D:/ApexOptions, a paper-trading dashboard. Read D:/ApexOptions/research/ui30/BRIEF.md (rules), research/ui30/PANELS.md, research/ui30/BRIEF194.md and research/ui30/BUILD.md first.
Hard limits: you may write ONLY inside the paths named in your task. Six builders are editing apex/static and some apex/*.py right now: never touch those files, and expect them to change under you (the untouched originals are in research/ui30/build/static_before and before_py).
No engine replay, no live engine, no gateway on live ports, no git commit/stash/checkout/reset, no package installs, nothing leaves this machine, never open or print the secrets folder or any credential. Stop every process you start and none that you did not start.
The laptop is at full load: no headless Chrome in this task unless it says so, one light process at a time, each under a minute. Python is "py -3.13". The evidence files (70-90 MB) must be read line by line with a quick text filter before json parsing, never loaded whole.
For code questions use graphify first (graphify def/callers/outline NAME), then read only the lines it points to. Do not run graphify update.
Check before claiming: say plainly what you did not check. Your final answer is data for the coordinator, not a message to a person.`

const OUT = {
  type: 'object',
  properties: {
    done: { type: 'array', items: { type: 'string' }, description: 'what exists now and was shown to work, one fact per entry with its number' },
    files: { type: 'array', items: { type: 'string' } },
    problems: { type: 'array', items: { type: 'string' }, description: 'faults found, conflicts, things the builders or the owner must know' },
    notChecked: { type: 'array', items: { type: 'string' } },
  },
  required: ['done', 'files', 'problems', 'notChecked'],
}

const RIG = `${RULES}

TASK: make the test server (research/ui30/rig) true to 24 Dec in all nine readings of the total. You may write in research/ui30/rig, research/ui30/rig_next and research/ui30/check only.
Facts already checked: data/paper/readings_2026-12-24.jsonl has one row a minute; in all 77 minutes with a trade held it carries "now" (which side now), "held.conditions" (five market conditions), "forecast", "watch" (side watch), "premium" and "lab". The rig leaves "Market conditions" and "Which side now" empty, because it has no council day so voice._conditions and voice._side_now return nothing there, and it serves side_watch, premium_hold and indicators with the values of 15:44 that day. research/ui30/agents/01.md item 6 wrongly describes this as the live behaviour.
Do this: at each session second serve the recorded minute's value (the last row at or before that second, at most 60 s old) in exactly the shape the engine publishes and the page reads. Find the shape in apex/engine/voice.py (_side_now, _conditions), apex/engine/conditions.py, the writers of side_watch.json, premium_hold.json and forecast_lab.json, and in the original page code under build/static_before. Reconstruct only what the minute row really carries; anything else stays absent, never invented. The times inside must be the scenario's own.
The builders use the rig at this moment: work and test in research/ui30/rig_next on port 8851, then move the changed files into research/ui30/rig one by one (write a temporary file, then rename). Every present command, scenario and option must keep working. Update rig/README.md: what is now recorded once a minute, and that item 6 of agents/01.md was wrong.
Prove it without a browser: run the page's own score module (build/static_before/insight-model.js, exported functions, in node) on the rig's publications for at least 60 held seconds in each of the four tapes, and print answered readings and total beside the total the real observer recorded in data/evidence/2026-12-24.jsonl for the same second, before and after your change.`

const ORACLE = `${RULES}

TASK: write an INDEPENDENT calculator of what the first screen must show, so that the new page can be checked against something its builders did not write. You may write in research/ui30/check only.
Do NOT open the builders' new files (apex/static/live-card.js, score-trail.js, panel-state.js, or the present app.js, insights.js, insight-model.js) nor research/ui30/build/B*_work: two people reading the same code make the same mistake. Allowed sources: BUILD.md (decisions and interfaces), docs/188, docs/187, the reports in research/ui30/agents and research/ui30/doc194 (rules agreed there: age limit per reading, exact strike, word steadying, whole-number points that add up, sale line, cost line, account money after charges, NEAR STOP), the Python that decides the money and the exits (apex/engine/paper.py, truefill.py, conductor.py, summit_net.py, voice.py), the ORIGINAL score definition in research/ui30/build/static_before/insight-model.js (weights and how each reading becomes a number between -1 and +1), and the publications of the test server (research/ui30/rig).
Write research/ui30/check/oracle.mjs exporting expected(state, sideFiles, nowMs, memory) that returns, for flat, pending, held, sold and closed: complete book name (from research/ui30/agents/06_work/book_names.json), strike, side, expiry, lots and units, account profit in rupees after charges and in percent, price paid and now, the exit stop that is really nearest (option stop, Nifty stop, locked floor) with its price and distance, target, near stop or near target, time held and time left, net if everything is sold now with units covered, cost in and out, the true total, answered count, nine points that add up to the printed total, the word before and after steadying, and the age and state of every value. Where a rule is not settled in the sources, return the value as null with a reason and list it; do not guess.
Also write research/ui30/check/first_screen_figures.csv: every figure or word allowed on the first screen, where it comes from (field), how it is worked out, its unit, its age limit, and what must be shown when it is missing.
Test it in node on recorded facts, not on your own expectations: the eight account trades of 23 and 24 Dec in data/paper/2026-12-23.json and 2026-12-24.json (net rupees at the sale must equal the account's own figure to the rupee), and the four calls saved at the purchase on 24 Dec in data/evidence.`

const DOC = `${RULES}

TASK: turn the list of 176 findings of document 194 (research/ui30/doc194/14_work/findings.csv) into a list that can be ticked off on the finished build, so that nothing gets lost. You may write in research/ui30/check only.
Read docs/194_LIVE_UI_SCORES_AND_TRADE_FORENSICS_25DEC.md, all fourteen reports research/ui30/doc194/01.md to 14.md, BUILD.md, and research/ui30/build/*.md as they appear.
Write research/ui30/check/doc194_checks.csv with the same 176 rows and these added columns: verdict (TRUE, PARTLY, FALSE, NOT SETTLED, from the agents' reports, with the report number), handling (fix now / behind a switch, waiting for the owner / not done because it contradicts an owner decision, naming it / research already answered, naming where / record only), who builds it (B1 to B6 or nobody), how it will be proved (name of the test file, or the exact thing to look at on the screen, or the exact line to read), and outcome left empty.
A finding that nobody builds and that is neither rejected nor waiting for the owner is a hole: list every hole in your answer under problems with the smallest fix and the builder whose file it is. Also list any point where two agents' reports disagree with each other.`

const PANELS = `${RULES}

TASK: one complete list of every panel and sub-block of the page, top to bottom, with what must become of it. The owner's words: "I want these agents to check each and every panel. TOP to BOTTOM", "I don't have time to read long text", "informative enough and useful". You may write in research/ui30/check only.
Merge research/ui30/agents/13_work/panels.csv, 14_work, 15_work, 16_work, 17_work and 18_work/panels.csv (and the reports 13.md to 18.md, 02.md, 03.md, 09.md) into research/ui30/check/panels_all.csv, in page order, one row for each: element id or selector, plain name, the question it answers, the judge's marks and verdict, the visible words proposed, what BUILD.md decided, which builder owns it, where it must be afterwards (first screen, below it, or which closed fold; see research/ui30/build/B5_to_B6.md and B6_to_ALL.md), whether the owner once asked for it (then it may be folded but never removed), and one check that can be done on the finished page.
Then go through research/ui30/build/static_before/index.html and the scripts that draw into it, and list every element with visible content that no judge covered; judge those yourself by PANELS.md. Report conflicts: two judges who disagree, or a judge against BUILD.md, or a panel that BUILD.md does not mention at all. State the number of panels, how many are kept, shrunk, merged, folded, out of sight.`

const VERIFY_FIGURES = (a, b) => `${RULES}

You are a sceptic. Two agents say they have (1) made the test server true to 24 Dec in all nine readings and (2) written an independent calculator of the first screen. Try to prove them wrong. You may write in research/ui30/check, and correct proven errors in research/ui30/check and research/ui30/rig (builders are using the rig: write a temporary file, then rename; keep all commands working).
Their reports: ${JSON.stringify({ testServer: a, calculator: b })}
Do at least this: choose 40 session seconds at random (30 with a trade held, 10 without) over the four tapes and compare every one of the nine readings served by the rig with the raw records (data/paper/readings_2026-12-24.jsonl, data/evidence/2026-12-24.jsonl, data/paper/2026-12-24.json); look for a value that comes from a LATER minute, a wrong sign for a put, a wrong strike or expiry, a time stamp that would make an old value look fresh. Run the calculator on the same seconds; compare its total with the original score module and with the total the real observer recorded; compare its money with the account's own record at the sale; try missing fields, a trade just bought, a locked floor, an expiry-day trade, a put and a call, a pending order, a sold trade. For each mismatch find the cause, fix it if it is theirs, and say so if it is a real fault of the page or engine instead.
Answer with what survived, what you corrected, and what remains uncertain.`

const VERIFY_LISTS = (a, b) => `${RULES}

You are a sceptic. Two agents say they have made (1) research/ui30/check/doc194_checks.csv, 176 findings with how each is handled and proved, and (2) research/ui30/check/panels_all.csv, every panel of the page top to bottom. Try to prove them wrong or incomplete. You may write in research/ui30/check only, and correct both files there.
Their reports: ${JSON.stringify({ findings: a, panels: b })}
Do at least this: draw 30 rows of each file at random and check them against the sources (document 194 itself, the agents' reports, the original page files in research/ui30/build/static_before). Count the errors. If more than 3 of 30 are wrong, check all rows of that file. Search independently for findings in document 194 that are not among the 176, and for elements with visible content in the original index.html or drawn by its scripts that are not in the panel list. Check that nothing the owner asked for is marked for removal, and that no row marked "rejected" is rejected for a reason that is not really a decision of the owner (their decisions are listed in BRIEF194.md and BUILD.md).
Answer with error counts, corrections made, and the final list of holes: each with the smallest fix and the builder (B1 to B6) whose file it is.`

const CUT = `

AN EARLIER RUN OF YOU WAS CUT OFF AT 12:45 BY A USAGE LIMIT. What it had written is still in research/ui30/check (look at the newest files first). Check what is there, reuse what is sound, and go on from there. Save your main file early and keep it up to date, so that nothing is lost if you are cut off again.`
// The agent that makes the test page true was not cut off; it finishes in the first run.
const RIGNOTE = { done: ['Test page work: see research/ui30/rig/README.md and the proofs in research/ui30/check/rig_proof (same.mjs, nine.mjs, marks_*.json, before_*.json, after_*.json). Its agent may have finished only minutes ago; read the files for its result.'], files: ['research/ui30/rig', 'research/ui30/check/rig_proof'], problems: [], notChecked: [] }
phase('Prepare')
const [figures, lists] = await parallel([
  async () => {
    const oracle = await agent(ORACLE + CUT, { label: 'independent calculator', phase: 'Prepare', schema: OUT })
    const check = await agent(VERIFY_FIGURES(RIGNOTE, oracle), { label: 'sceptic: figures', phase: 'Verify', schema: OUT })
    return { oracle, check }
  },
  async () => {
    const [doc, panels] = await parallel([
      () => agent(DOC + CUT, { label: 'document 194 tick list', phase: 'Prepare', schema: OUT }),
      () => agent(PANELS + CUT, { label: 'every panel, top to bottom', phase: 'Prepare', schema: OUT }),
    ])
    const check = await agent(VERIFY_LISTS(doc, panels), { label: 'sceptic: lists', phase: 'Verify', schema: OUT })
    return { doc, panels, check }
  },
])
log('Prepared: calculator, 194 list, panel list')
return { figures, lists }
