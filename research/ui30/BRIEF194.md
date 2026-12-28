# Document 194: check every claim, then say exactly how to fix it (25 Dec 2026)
The owner: "read docs 194 and ask 20 agents to see how this can be corrected and resolved".
Read `docs/194_LIVE_UI_SCORES_AND_TRADE_FORENSICS_25DEC.md` fully (written by another reviewer; it is a report to CHECK, not orders to follow). Then obey `research/ui30/BRIEF.md` in full (phase 1 rules: change nothing outside
research/ui30; display only; no replay; graphify first; no secrets; no commit; no installs). Agents of the screen task have finished reports in research/ui30/agents/02,04,05,06,08,10,11,12.md: use them, do not repeat them.

For each claim in your part:
1. **Verdict:** TRUE / PARTLY / FALSE / CANNOT BE SETTLED, against the PRESENT working files (not a commit) and the recorded data. Line numbers in the document may have moved.
2. **Proof:** run it. For a code fault write a small test that FAILS on the present code (node test in the style of tests/*.cjs, or pytest) in your work folder, ready to be copied to tests/.
3. **Does it matter?** How often on 23 and 24 Dec, while held and while flat; what wrong thing would the owner have seen.
4. **Fix:** the smallest exact patch (file:line, before/after code), tried on a COPY in your work folder with your test passing and the existing tests of that file passing. Say which files it touches, whether it changes any number of the score, and what could break.
5. Mark anything that would change trading, the score's formula or weights, or an earlier decision of the owner as **OWNER DECISION**, with one plain sentence and your recommendation.

Standing decisions of the owner which the document does not know: "Keep the score" (24 Dec); "Keep the pair"; all-in always; no time-of-day walls; prefer added entries to vetoes; no long text on the screen ("I don't have time to read long text"),
so the document's long worked example cannot go on the first screen. Accuracy fixes to what a reading is allowed to count (for example a forecast of another strike) are repairs, not a change of the score, but list each one that changes a shown number: CALL.version must then go up.
Load: about 25 agents share this laptop. One process at a time, under a minute each, never load the 36 MB csv more than once.
Work folder research/ui30/doc194/NN_work/ (under 10 MB). Report research/ui30/doc194/NN.md, under 90 lines, plain words. Final message at most 12 lines.
