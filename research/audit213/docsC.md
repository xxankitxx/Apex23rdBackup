# docsC: what documents 198 to 213 say (28 Dec, 03:05 to 03:10)

Read in full: 196, 197, 199, 201, 202, 210, 211, 212, 213. In part: 198, 200, 203 to 209 (openings, searches, chosen sections), research/ui30/check197/REPORT.md.
[seen] = I also looked at the file. Everything else is the document's word only.

## Worst first
1. NO-GO at the last online preflight: the Breeze session had expired (212). Not rechecked since (213).
2. Laptop clock about 2.0 s slow, not mended (212, 213). The same fault hurt the afternoon of 24 Dec (201).
3. Rules check (parity) last said ALL MATCH on 26 Dec 10:39. engine_main.py was changed again up to 28 Dec 02:46 [seen], feed_breeze.py 02:54, option_swings.py and dashboard_anchors.py 26 Dec afternoon. Docs 198-213 report no later rules check.
4. "Shadow 24" starts by default with the next live session (211): one more process, an 80 MB shared buffer, a hand-off on the engine's own thread each cycle. Rule: no extra work in the engine's step. Never run live. Way off: APEX_SHADOW24=0 before the start.
5. Windows thread priority raised for feed and engine by default (213). Way off: APEX_THREAD_BOOST=0.
6. LEVEL_HISTORY_REPAIR turned ON (199; insight-model.js line 11 [seen]). It waited for the owner (196 s.6 item 9).
7. The evidence grade follows a new rule, "Version 2" (201). Doc 197: formula, weights and limits stay. It can now show Well supported / Poorly supported; the old rule gave zero in 76,258 readings.
8. A "Public version" on GitHub, repository ApexOptionsLatest, commit 5ffc5ba (203, 204). Rule: no commit or push. The documents do not say who allowed it, whether it is open to everyone, or whether secrets/ is in it. Not checked online.
9. index.html was changed by hand 28 Dec 01:19 [seen]: the "Compare 24 after costs" link is not in mk.py. The next mk.py run deletes it.
10. Replays: 26 Dec from 14:00 and 27 Dec from 01:01, up to 16 at once, all 46 tapes. Doc 197 forbade a replay. Permission is only hinted at (202 "newly authorised", 208 "at the user's request").

## Can it change what the live account buys or sells?
The documents say no: apex_edge then spot_orb45, all-in, unchanged. By design the shadow books cannot feed back. Indirect ways left: engine step time, the feed reader's priority, changed file reading in two council books (c20_8x, fade), a new .venv interpreter. None has been seen on a live feed.

## Owner, before 09:15
Clock: Sync now. `.\ApexOptions.cmd session`, then `.\ApexOptions.cmd start`. Look for "SHADOW 24 tracking 24 paper pairs", "websocket scheduling verified base 12", "engine scheduling verified base 12". Mains power in. Fresh browser tab.

## Not done or not proven
Any live run; true effect on step time; tick completeness; profit of the 24; full Python suite after 26 Dec 11:00 (only chosen tests are reported); graph file is of 26 Dec 12:32 [seen]; no entry in MENDED.md after doc 197's work.

## Results that are hindsight
Summit Rs 12.35 lakh and Plan + Pressure Rs 12.70 lakh on 45 days: rules chosen on much of the same history; both lost Rs 64,986 on 21-24 Dec.
The pair: +2,19,076 on 45 days, but -28,797 on the later 23 and -34,444 on 21-24 Dec.
The 24 changed books: none is positive both overall and later; only 18 distinct results among them.
