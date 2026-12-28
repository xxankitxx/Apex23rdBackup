# docsB: docs 204 to 209, read in full (documents only, no code audited)

## Worst first
- Docs 204-209 say NO live setting, rule or account was changed. 204: "No account, strategy, live deployment, power plan or scheduler was changed as a result of this research." 208: "No strategy has been promoted or changed in production." 209: "The new proposals have not been deployed". Code auditors must confirm this.
- Two long replay campaigns ran: 26 Dec 14:00:56 (planned 8 hours) and 27 Dec from 01:01:22 (46 dates, 16 workers). None of the six documents quotes the owner allowing the replays.
- 26 Dec: the batch had no reaction to loss of mains. The laptop ran flat and shut down at 16:00:57.
- 27 Dec: 16 workers were only paused on mains loss; battery fell 99% to 23%. 208 then says the battery gate was removed "at the user's request".
- The replay's own table (my sums from doc 208, which does not say this): the live pair made 247,873 on the first 22 dates and LOST 28,797 on the last 23. In December (18 dates) it LOST 109,539, with 11 red days.
- Summit's 12.3 lakh is mostly hindsight. From 16 Dec, when it went live (project memory, not these docs), 7 dates: Summit -79,892, pair -51,461.

## Changes the documents record (all research only, none ON in live trading)
- 204: research/audits/doc203/* (driver, worker, power guard replay_power.py, pricing and reports). Wake request removed, power check added. Five fixture checks and one real mains loss.
- 204: code published to public GitHub ApexOptionsLatest, commit 5ffc5ba, before the campaign.
- 205: research/audits/doc205/* (entry, exits, experiments, report205); frozen copy in data/replay/batch/doc205/strategy. Two c20_9x switches backdated in the sandbox only. External pair copy matched on every date.
- 206: campaign stopped at 02:52:55. No automatic launch left.
- 207/209: shadow_policies.py and shadow_context.py, six tests per book plus one regime-history test. Calculated only.
- 208: worker battery gate removed for the runs after the first 16 dates.

## Against the owner's rules, or needing his word
- Replays: 204 "Eight-hour campaign started after publication." 206 "The campaign began at 01:01:22 IST". No permission quoted.
- Push: 204 links "Public version" and says "The GitHub publication preceded this experiment." Who allowed it is not stated. Check that the public repository does not hold secrets/ (not checked by me).
- Safety: 208 "All subsequent launches removed the battery gate at the user's request."
- Not found: package installs, score or word changes, switches turned on, live trading changes, secrets touched.

## For the owner
- Nothing in 204-209 is required before 09:15 today.
- Battery holds about 46% of design capacity (25,005 of 54,000 mWh). Mains dropped at least six times on 26-27 Dec. Check charger, socket and cable; keep mains in during the session.
- Decide nothing on these results: 206 "Do not use these observations to ... change production settings."
- Optional later: C (Opening Range not in RANGE or EXHAUSTION), Plan + Pressure, ORB rearm.

## Left open
- None of the 171 book proposals has had its own full-engine run.
- spot_orb45 (live book): signal uses up its side even when no purchase is recorded (30 Nov call). Rearm not built.
- 251 closes have different signs before and after costs; retry rules read the gross figure.
- 40 of 16,555 closes differ between repricing and engine. 117 book-days excluded. conductor_pp lacks 28 Oct and 27 Nov.
- 8 tapes have a damaged part. 13 of the 45 main dates fail the stricter tape check.
- Laptop hibernation unavailable; cause of mains loss not found.

## Claims to doubt
- Summit 12,34,698 v pair 2,19,076: hindsight, see above. Without 17 Nov and 8 Dec Summit is 8,21,045.
- Pair +2,19,076 in 208: only 56,931 on the 32 good tapes; 1,36,709 with extra cost. 175 of 334 fills priced the whole order at the best quote.
- C +17,890: becomes -5,488 without its two best days; the range crosses zero.
- Plan + Pressure +35,783 over Summit: six dates only; -1,577 without two.
- "24 books repeated improvement": only 18 distinct results; none positive both overall and later. 207: later dates are "not untouched data".
- fade20 +3,602: rule chosen after looking; 10 trades; doc says so.
- D equals pair: it never had a case to act on, so it proves nothing.
- "closes checked, 0 different" (208): replay equals earlier replay, not the live record.
- Hash match (205) is to the code of 27 Dec. Later edits (docs 210-213) are not covered by the 46-date run.
- 204 "Final status": zero full dates completed; its numbers are part-days. Superseded by 208.

## My checks
- Day table in 208 adds up to its stated totals and red days. Book counts in 209 add up (24+50+96+1=171). Every ../ link in 204-209 points to an existing file.
