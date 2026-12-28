# Audit 213 · score_v · check of the seven "score" findings (28 Dec, 03:42 to 04:05 IST)

Every figure below is from my own scripts in `research/audit213/score_v/` (s1 to s7 `.cjs`), run on the installed files and on my own
copy of the 26 Dec 10:32 page files (`base/`). Fixes were tried on copies (`tree`, `tree1`, `tree2`). Nothing outside this folder was
written (checked: no file in apex, tests, docs, data changed since 03:42). No process of mine is left. None of the seven touches an account.

## Wrong or incomplete in the auditor's hand-in (first)

- **S5 fix breaks a test as written.** Budget 192 MiB plus `tests/ipc171.cjs` 138 only: `tests/challenge171.cjs` fails ("same-second
  restore retains measured log size and the next write checks actual capacity", line 72 `priorBytes=128*1024*1024-bytes`), and the page
  still prints "/ 128 MiB" (`apex/static/session-panel.js` 472). With those two lines changed too: 62 of 62 node test files exit 0.
- **S6, the CE/PE half is wrong.** The page's own text filter (`insights.js` 12-13, mend K4-5, `plain` inside `esc`) turns CE and PE into
  CALL and PUT in everything `field()` prints. Drawn through the test helpers the installed strip reads "Direction · 25000 CALL"
  (`s6.cjs`); "25350 CE / 25400 PE · aligned" comes out "25350 CALL / 25400 PUT · aligned" (`s6b.cjs`). The auditor printed the model's
  string, not the page. Its fix is not needed, and the change at `insight-model.js` 351 makes `tests/ideas184_levels.cjs` fail
  (line 469 expects `25000 CE / 25000 PE`).
- **S3 fix leaves half of S3 in place.** The second change (`insight-levels.js` 1443) is not behind the switch. A tested one-line way
  back exists, see S3.
- Small: "ungraded" and "of 100 covered" were already in the 26 Dec scorer (lines 251, 254); only their new places are new.

## Verdicts

**S1 · CONFIRMED.** `s1.cjs`: rows 0, +10, +12, +4, +3, +2, setup pending, net +31: 26 Dec scorer "Mixed" (page: "No clear side");
installed "Well supported", strict Mixed, without 61.29, adverse 100.00. Mirror -31: "Poorly supported". `s2.cjs` on the saved rows:
row 1718 of 23 Dec (09:43:12, 25400 CALL held, +25.52 on 87.66, pending) Mixed then, Well supported now (53.44 / 46.46); row 1202
(-23.17) Poorly supported now (39.62 / 36.45). All 45,919 saved rows rebuilt equal to what was saved. Strong readings on them:
26 Dec scorer 0, installed 187 + 346. The 26 Dec 10:33 copy of the test on the installed files: `FAIL 7`; the diff shows the
expectation changed from `['Mixed','Well supported']` to `['Well supported','Well supported']`. `s7.cjs`: the switch
ANCHOR_BLOCKS_GRADE true or false now gives the same shown grade. Lines 95, 96, 99 out on a copy: 11 of 62 test files fail (mine has
ideas185_integrity where the auditor has observer187). docs/196 line 137 and docs/197 line 27 read as cited.
Limit: docs 198 to 213 record no yes of the owner; what the owner said to ChatGPT in chat cannot be seen from files.
Fix: none in code, rightly. The way back (parts of four page files and eight tests from the 26 Dec copies) was tried by nobody.

**S2 · CONFIRMED.** `s2.cjs`, installed scorer on the saved rows, one a second. 23 Dec: a strong word came up 127 times, 123 stood
under 3 s, 75 a single reading, longest 4.1 s. 24 Dec: 178 times, 153 under 3 s, 94 single, longest 10.4 s. Title word between two
scored readings at most 1.5 s apart: 26 Dec scorer 0 changes; installed 972 in 4,524 pairs and 2,665 in 10,521. My counts differ from
the auditor's by a few (how a stand is timed); same picture. No holding rule: `insights.js` 150 and 139-143 print the word of each
publication; `steadyWord` is used for the total's word only (line 350). Limit: saved rows lack the S/R side split, so the live count
of the "Leans / Favours" words may differ. Fix: none in code; a holding rule would be new code.

**S3 · CONFIRMED.** Diff with 26 Dec: line 11 `false` then, `true` now. The file's own table (line 811) still says false and
`turned()` returns `["LEVEL_HISTORY_REPAIR"]`. `s3.cjs`, my prices (24910, 24910, 24902, 24908, then a print stamped 1 or 2 s
older): switch OFF, S/R reading gone, net 28.00 on 85.00, Market evidence 0.3294; switch ON, +44 kept, 28.99 on 87.25, 0.3323. Same
result with the 26 Dec file and the switch on, so the switch alone is the cause. 3 s older: gone both ways.
Case B, `s3b.cjs` (switch OFF in both files, calls 101.8, 101.8, 100.2, 101.4, no futures, no earlier sessions): 26 Dec "none", installed
+43 at 0.05 answered.
Fix OK: applied on a copy, old text found once, new line byte-equal to 26 Dec; 62 of 62 node test files exit 0, with
ideas184_levels and ideas186_levels and their Python producer, which the auditor could not run.
For case B (tried on `tree2`): line 1443 old `structure:structure(s,side,now,first.source||first.pricesOnly,first)};` new
`structure:structure(s,side,now,first.source,first)};` gives the 26 Dec answer again; the 20 test files that load the levels file or
the page exit 0. `research/ui30/check199/levels.cjs` line 108 asserts true (not in tests/).

**S4 · CONFIRMED.** `s4.cjs`, the installed producer's own records (aligned_1021) through both readers. Bounce on the other line of the
same 5m candle: 26 Dec 91.67, pending, sequence [0,1,1,1]; installed 98.33, [1,1,1,1], chart confirmed, AVWAP points 13.75 to 14.75,
strict grade Mixed to Well supported. Put 0.004 under a line shown as a tie: 86.67 pending then, 93.33 confirmed now. Exactly on the
line: pending in both. Failed rolling bounce: same reading, "invalid" then, "15m passed · need 5m bounce" now. `c5_alt` and
`exactLines` are not in HEAD's Python. Fix: owner's decision, agreed. The page side alone (reader lines 748-752, 800-807, 829-840)
would be enough to go back; three "202" cases of `tests/ideas184_levels.cjs` pin the new rule. Not tried.

**S5 · CONFIRMED (size; the limit is reached only in the auditor's worst case).** `s5a.cjs`: 22 setup objects of the installed reader
are 351 to 430 bytes, median 385. `s5.cjs`, the saved rows plus what lines 404-414, 422-424, 437 add (a low estimate: my proof has no
S/R side split): 23 Dec 84.7 MiB as saved (34 % under the limit); 113.7 MiB with the stand-in, 123.1 / 124.5 / 126.4 MiB with a
351 / 385 / 430 byte setup: 11 % to 1.3 % under, not reached. 24 Dec: 88 to 98 MiB. Line 224 is unchanged from 26 Dec; line 472
drops the row and does not retry. Fix: see top; complete it with `tests/challenge171.cjs` 72 and `session-panel.js` 472.

**S6 · CONFIRMED for developer words and long text, REFUTED for CE/PE (see top).** On the page: strip "100 of 100 covered", "Needs 75
covered", "Waiting for coverage", "Withheld" (`insights.js` 132-142); Details "Strict range", "Grade withheld", "Original strict
check · Mixed", "three-to-one test failed", "strict range overlaps the −35 to +35 band" (836-844); a sentence of up to about 40 words,
for example "Mixed because opposing factor votes are too large for a clear 3 to 1 majority and too dependent on stocks and too little
margin for missing evidence. Margin without stocks -11%, with missing evidence against it 2.3%. Each needs 35%."

**S7 · CONFIRMED.** `s7.cjs` prints lines 4-13. Lines 4-6 say the switches stand as before 25 Dec; one is turned. Line 10 describes an
effect the switch no longer has on the shown grade. Line 11 no longer names the recommended side, which line 6 promises.
The S3 fix makes 4-6 and 11 true again; line 10 waits for S1.

## Not checked

- The page in a browser. The live count of word changes. A real day's row size. The whole way back for S1 and S4.
- Whether the owner approved any of this in chat with ChatGPT.
