# Every panel, top to bottom: is it useful? (added to BRIEF.md on the owner's word, 25 Dec)
**The owner:** "These agents have to thoroughly check each and every aspect. There has to be a proper qualitative check on what is getting displayed and how useful is it. I don't have time to read
long text. So from a qualitative POV, the UI should be informative enough and useful. I want these agents to check each and every panel. TOP to BOTTOM."
Measured on the preview: 23 blocks, about 9,300 px tall (nine laptop screens).

Obey BRIEF.md (phase 1 rules: change nothing outside research/ui30). For EVERY panel, fold, tile and sub-block in your stretch (list them first from index.html and the JS that fills them; none may be skipped):
1. **The question it answers** for the owner, in one short line. If you cannot write it, say so.
2. **When it is useful:** before a trade / signal / holding / after / never in market hours. What would the owner do differently because of it?
3. **Is it true and fresh?** Check at least three values against the recorded data and the code that makes them. Wrong, stale, duplicated or contradicted values are the worst fault.
4. **Is it alive?** Share of the 24 Dec session (23 Dec too where recorded) with real content, against empty, grey or "waiting".
5. **Reading load:** words and numbers on show, longest text, jargon, cut-off text, text under 12 px. Seconds to get the point.
6. **Same fact elsewhere?** Name the panel that should own it.
7. **Marks 0-5:** useful, clear, true, alive. **Verdict:** KEEP / KEEP AND SHRINK / MERGE INTO x / FOLD LOW / REMOVE FROM SIGHT (code and data stay). Say who loses what if it goes.
8. **What it should look like:** the replacement in at most 12 visible words plus shapes (number, bar, badge, dial, light), with the exact words. Sentences only inside a fold.
Be strict: a panel earns its place only if it helps in a live session. Do not keep one because it was hard to build. Do not call something useless without checking who asked for it (memory of owner requests: docs/ and git log); flag those as "owner asked for this".
Look at real screenshots (preview or research/ui30/rig when ready). Report NN.md under 110 lines with one table row per panel, then ranked faults with file:line; also NN_work/panels.csv (panel, question, when, useful, clear, true, alive, words, verdict, new_words). Final message at most 14 lines.
