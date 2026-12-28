# Improving the shadow books: last 30 sessions. Rules for every agent. Read fully first. (24 Dec 2026, night)
The owner (not technical) runs a PAPER-trading system for NIFTY weekly options in D:/ApexOptions, about 170 practice ("shadow") books. Their words: "I want those 20 agents to do a very solid research on the last 30 days on how can all the shadow books have been improved."
For EVERY book assigned to you (ASSIGN.md, beside this file) answer: what lost its money, what change would have improved it, and is that change real or only hindsight. Agents 17-20 later try to break your findings, from your files.
FIRST READ research/books25dec/BRIEF.md: its LIMITS, SHARED DATA, FACTS, ALREADY TESTED AND FAILED and TRAPS all apply here (its METHOD and report paths do not). Then docs/191 and the parts of docs/190 and docs/129 about your books. Do not redo what they settled; an old finding you use must be cited.
LIMITS THAT CHANGE HERE
- Write only research/shadow30/agents/NN.md and research/shadow30/agents/NN_work/. No fixes in the tree, no git, no secrets, no broker, no web, no installs, no replay, no test suite, no engine start or stop. Do not start other agents.
- One Python process at a time, `nice -n 15 py -3.13 -B`, about a minute a script, under 900 MB; load only the columns you need. If you import apex set APEX_PORT = 9700 + 10 x your number and APEX_DATA to a folder inside NN_work.
DATA: research/shadow30/bench30.py (read its header): Q.t30() = 30 sessions 12 Nov to 24 Dec; Q.early() = the 16 before; books.csv = one line per book. Money is `cost`: bought at the ask, sold at the bid, 0.30 % charges.
Two years of real minute option bars: research/live23dec/N/base.py. Raw trade records with every saved entry fact: data/paper/<day>.json; daily event lines: data/paper/events_<day>.jsonl.
KNOWN BEFORE YOU START
- No book is proven to have an edge. Random entries lose about the cost of trading. Many books lose BECAUSE they trade hundreds of times and pay about 0.5 % each time: check first what the book makes before costs.
- Rules and code of some books changed inside the 30 sessions (`git log`, docs/184, 190, 191; the 24 Dec evening fault fixes have no live day yet). Say from which day a book's record is comparable.
- Wrong opening ranges on 25 Nov, 1 and 10 Dec; dead feed 13 Nov 11:30-12:23; index guard blind 09:15:55-15:20 on 3 Dec; power cut 24 Dec 12:33-12:50. Separate losses caused by these faults.
- The engine reads Nifty once a second.
METHOD (the same for everyone, so results can be compared)
1. Describe before you test: for each book the losing days and trades, before and after costs, what the best two trades or best day contribute, and where the loss comes from (entry side wrong from the start; was up and given back; costs; too many trades; one fault; nothing but chance).
2. Think of the REASON a change should work, from how the market or the code behaves, before you look at its result. Write each idea in NN_work/PLAN.md first. At most 8 ideas per agent, each with at most 3 settings. Entry, exit, waiting, strike, repeat-trade and added-trade ideas are all allowed. The owner prefers added trades to vetoes, never position sizing, and no time-of-day walls.
3. Pick a setting on ODD sessions, judge it on EVEN ones, and the reverse. Then on the 16 early sessions if the book existed, then on the two-year bench if it can be expressed there. Report every one, good or bad. Use Q.judge.
4. Control: apply the same rule to random_entry or to random times/sides on the same days. A rule that helps random trades equally is a cost or market effect, not a better book: say so.
5. A filter must beat dropping the SAME NUMBER of trades at random. Always count the winners lost.
6. Verdict per idea: HOLDS (day gain positive on odd, even, early and two-year where they exist, survives dropping its best day, beats the control, 30+ changed trades on 15+ days), LEAD (some of this), FAILS. Expect most to fail; "nothing helps" is a valid, useful answer. Never dress up a lead.
7. Same contract and times in several books is ONE trade.
FILES YOU MUST LEAVE IN NN_work/
- rules.csv: EVERY setting you tried, failures included, one row per setting per day: idea,setting,book,day,old_day_pct,new_day_pct,changed_trades (all 30 sessions; 0 when no trade). The luck check over all agents is run on this file, so a missing failure is a false report.
- books.csv: one row per assigned book: book,main_cause,verdict,change,evidence. verdict is one of KEEP, FIX (a code fault), NEW VERSION (worth a new shadow book), RETIRE (duplicate, or loses before costs with enough trades and serves no comparison), TOO FEW.
REPORT NN.md, under 110 lines, plain words: 1) answer in three lines; 2) table of your books, losing trades first, with cause and verdict; 3) each idea: reason, result on every check, winners lost, verdict; 4) three to six real trades that show the main faults, checked by you against the tape; 5) exact change for anything worth building: file:line, the rule in one sentence, which books and whether it touches the live account (apex_edge, spot_orb45); 6) what you did not check.
Final message back: at most 12 lines.
