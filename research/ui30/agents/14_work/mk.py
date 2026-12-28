import csv
W='D:/ApexOptions/research/ui30/agents/'
# panel, question, when, useful, clear, true, alive, words, verdict, new_words, note
R=[
("Status line (#liveProof)","Is the data feeding this panel fresh?","any time something breaks",1,1,4,4,"19 shut, 194 open","KEEP AND SHRINK","(green light) Live 0.7 s / (red light) No data 6 s","The 194-word body goes to one 'System' fold. Nobody loses a trading fact."),
("Peer books (#peerBooks)","Does the other book hold the same way?","holding",1,2,5,5,"12","MERGE INTO call card","Opening range: flat","Pair has one other book, and it was flat in all 4,640 held readings on 24 Dec. Owner asked for this."),
("Held card (#heldcard)","Which readings changed since I bought?","holding",2,2,5,4,"22","MERGE INTO six bars","Arrow on each bar: now, with a tick at entry","Same six facts as the rows. Its small point figures are the third scale for one fact."),
("LIVE scores title line (#insHeadline)","None of its own: it prints the second score","never",0,1,3,3,"9-14","REMOVE FROM SIGHT","LIVE score","Six-row score sits beside a different big total. Main cause of F4."),
("Option picker (#insOptions)","What if I look at another option?","before a trade, seldom",2,4,5,3,"8","FOLD LOW","Call | Put | strike","The account picks its own option. Choosing here changes nothing it buys."),
("Call total (#insCall)","For or against my option, and how much?","holding and before",4,3,3,4,"82","KEEP, the one owner of the score","HOLD - WEAK  +7  (bar)  4 of 9","Drawn twice in the band (also #posCall). Keep the top one large, this one goes."),
("Reading chips","Who says yes, who says no?","holding",3,2,4,3,"about 45","KEEP AND SHRINK","Up: Forecast +28, Side +100. Down: Market -100","Move silent chips and the two 'not counted' chips into the fold."),
("The call's own record","Has this call been right?","after the close",1,2,4,1,"about 35","FOLD LOW until 20 trades","Unproven: 0 trades counted","Twelve zeros on show today."),
("How to read this","What do the words mean?","once",2,3,4,5,"177","FOLD LOW","(i)","Already shut. Cut to 3 lines."),
("Details fold","Where is the rest?","never in market hours",1,1,2,3,"about 3,500 inside","KEEP SHUT, cut to six bars","Why: six readings","About eleven laptop screens when all of it is open."),
("Row AVWAP","Is price on my side of the average-price lines?","before and holding",3,1,4,4,"46-400","KEEP AS BAR","Average price: against 7 of 15","Biggest steady voice: median 8 points of 15. Owner asked for this."),
("Row Nifty stocks","Are the 50 stocks pulling my way?","holding",3,2,4,4,"354","KEEP AS BAR","Stocks: 5 with, 43 against","The count is what the owner can use. Owner asked for this."),
("Row Queue change","Is buying or selling pressure turning now?","holding",2,1,3,4,"61-161","KEEP AS BAR, smoothed","Order pressure: with you","Changed side 496 times in 4,661 held readings on 24 Dec."),
("Row Open interest","Is option money with me?","seldom",1,2,4,4,"25","FOLD LOW","Option money: no lean","Never above 3.8 of 12 points; median 0.2. Money map owns this."),
("Row Support & resistance","How far to the next wall?","before and holding",2,1,3,1,"51","MERGE INTO levels strip","Wall above 25478, 2 points away","A tested support existed in 1-4 % of readings. Owner asked for this."),
("Row Seller pressure","Are option sellers in trouble?","almost never",1,1,3,1,"404","REMOVE FROM SIGHT unless it speaks","Sellers squeezed (only when seen)","Exactly or nearly zero in 98 % of readings. Owner asked for this."),
("Requirements pills","Why is there no score?","never",0,1,3,4,"17","REMOVE FROM SIGHT","Not enough readings","Explains the machine, not the market."),
("Basket of eight premiums","Which of eight options reads best?","before a trade",1,2,4,3,"59","FOLD LOW","8 small bars, chosen one outlined","Gone while holding. Its grade column can only read Mixed or Withheld. Owner asked for the eight."),
("Readout","Same score again, with text","never in market hours",1,0,4,3,"206-390","REMOVE FROM SIGHT","none","Real text saved on 24 Dec: 299-386 words per trade."),
("Session pulse","How much of the time did we have data?","after the close",0,1,4,3,"60","MERGE INTO System fold","none","Percent here means time covered, but reads like a score. Holds 1 useful line: best sale price."),
("All-in comparison & runner targets","What move do I need for +10, +20, +30 %?","before and holding",3,0,3,2,"204-290","MERGE INTO position card","Needs 38 points for +20 %","One very useful figure buried in 13 columns. Owner asked for runners."),
("Support & resistance, 30 minutes","Are the walls getting weaker?","seldom",1,1,3,1,"39","REMOVE FROM SIGHT","none","Chart is blank nearly all day: no levels to draw."),
("Fifty stocks & cash anchors","Which stock is where?","never in market hours",1,1,3,2,"64 + 650 cells","FOLD LOW","Top 5 helping, top 5 dragging","Heavyweights panel should own it. Owner asked for all 50."),
("Order events & price impact","Can I sell everything now, at what price?","holding",2,0,2,2,"390-429","MERGE one line INTO position card","Sell all now: 137.66, net +1,121","Contains one false sentence and six models, three of which can never apply to this account. Owner asked for the models."),
("Writer pressure, expiries, stress","What would sellers lose?","never in market hours",0,0,3,1,"155 + 76 cells","REMOVE FROM SIGHT","none","Invented seller positions, not real ones. Owner asked about trapped writers."),
("Availability & system health","Did our machine run well?","after the close",0,1,3,4,"331 + 232 numbers","MOVE to the System fold at page foot","System OK","For the builder, not the owner."),
("Where the points came from","Which row gave what?","after, seldom",1,3,5,4,"42 + 28 cells","MERGE INTO six bars","none","The bars show the same thing."),
("How the score works","How is it built?","never in market hours",0,0,2,5,"856","REMOVE FROM SIGHT (docs)","none","Its last paragraphs contradict its first. Longest paragraph 309 words."),
("Entry review","Was the entry a good one?","after a trade",2,1,3,2,"127-156 + 299-386 a trade","KEEP AND SHRINK, one row a trade","09:28 Pullback 25500 put: AWAY -40, result","Says Mixed for all four trades of 24 Dec."),
("Side watch: anchors & nearby levels (#insWatch)","How far are the lines that matter?","holding",2,1,4,2,"120","MERGE INTO one levels strip","Below 25,440 / now 25,484 / above 25,510","Repeats rows 1 and 5 word for word. Its largest-OI table belongs to Money map."),
]
with open(W+'14_work/panels.csv','w',newline='',encoding='utf-8') as f:
    w=csv.writer(f);w.writerow('panel question when useful clear true alive words verdict new_words'.split())
    for r in R:w.writerow(r[:10])
T='\n'.join(f"| {r[0]} | {r[1]} | {r[2]} | {r[3]}/{r[4]}/{r[5]}/{r[6]} | {r[7]} | **{r[8]}** | {r[9]} | {r[10]} |" for r in R)
open(W+'14.md','w',encoding='utf-8',newline='\n').write(f'''# Agent 14: the evidence stretch (#liveEvidence, #liveProof, #insWatch)

**In short.** {len(R)} panels. Only one earns a large place (the call total). Three useful facts are buried: how much I get if I sell everything now, how many points I need for +20 %, and how many of the 50 stocks pull my way. About 3,500 words sit in the folds; they should shrink to six bars.

**How I checked.** Recorded data of 23 and 24 Dec (45,919 records); the code; my own copy of the page on port 8814 at 1366 wide, holding the real 25500 put of 24 Dec 09:28 with its recorded readings, and flat. The rig is agent 09's, extended with the session panels. Pictures: 14_work/shots. The rig has no option chain, cash candles or anchor file, so word counts of rows 1, 4, 5 and the session tables are **low**, and a live table is fuller than my picture.

Marks are useful / clear / true / alive, 0 to 5. "Alive" uses recorded data where it exists, otherwise my judgement from the inputs.

| Panel | Question it answers | Useful when | Marks | Words on show | Verdict | What it should say | Note |
|---|---|---|---|---|---|---|---|
{T}

## Is it true? Values checked
- Held card at 09:36:04 on the page: -2.92, -1.45, +5.1, +1.06, -1.66, quiet. Recorded: -2.917, -1.446, 5.097, 1.063, -1.657, 0. Correct.
- Six-row score on the page +0.14, recorded 0.140, coverage 92.33. Correct.
- Peers on the page: Opening range neutral. Recorded for that trade: neutral. Correct.
- Not checked against data: chips other than six-row, session tables (their live contents were never saved), the fifty prices.

## Is it alive? Share of records with a reading
| | AVWAP | Stocks | Queue | Open interest | Support/resistance | Sellers | Six-row score |
|---|---|---|---|---|---|---|---|
| 23 Dec, all / held | 100 / 99 | 95 / 99 | 99 / 99 | 97 / 99 | 100 / 99 | 98 / 97 | 32 / 28 |
| 24 Dec, all / held | 57 / 100 | 64 / 100 | 53 / 98 | 64 / 95 | 53 / 100 | 50 / 95 | 49 / 94 |

24 Dec: data paused in 33 % of records, plus 8 holes of over 4.5 s (1,070 s together, 3 of them with a trade held). "Alive" is not "says something": sellers read zero 98 % of the time.

## Faults, worst first
1. **Two scores, one above the other, on the same scale.** The title line shows the six-row score (+0.14 Mixed) directly over the call total (+7 HOLD - WEAK). Recorded on 24 Dec at 11:06:54: six rows +1.1, call +39.1 TAKE. The owner cannot know which is "the score". insights.js:561 (title line), insights.js:174 (call). Fix: title line prints only "LIVE score"; the six-row figure stays a chip.
2. **The six-row grade can only say "Mixed".** In 35,269 records with 25 or more points covered, the range never once passed the +35 / -35 line (0 on both days). The confirmation it also needs was missing in 98-99 % of them. So the words "Well supported" and "Poorly supported" never appeared. insight-model.js:79. It informs nobody. Rule and formula stay; stop printing the word.
3. **Everything blanks at once on any pause.** `pause()` empties the call, held card, six rows, readout and hides the content (insights.js:507-536), triggered after 4.5 s without an update (app.js:226, insights.js:620). In one page run (busy machine, updates late) it left one line, "Scores paused", and a tall empty space (shots/held_live_default.png). Fix: keep the last picture, dimmed, with "6 s old".
4. **One fact, four scales.** AVWAP shows as -19.44 (row and Side watch), -2.92 points (held card), "of 15" (row) and inside the total. Use one: a bar from against to for.
5. **False sentences.** "The grade's size test stays top bid only" is printed under Order events (session-panel.js:350) on every day. Since 24 Dec the test adds up all visible buyers. "How the score works" carries three generations of rules and tells the reader to trust the last (index.html:165-172).
6. **Support/resistance chart is nearly always blank.** A support level existed in 1.1 % (23 Dec) and 2.4 % (24 Dec) of live records, resistance in 0.8 % and 1.0 %. session-panel.js:306.
7. **Flicker of sign.** While held on 24 Dec the queue row changed side 496 times and support/resistance 484 times in 4,661 records; the six-row score jumped 5 points or more in 748 of 4,299 steps. A number the owner cannot read at that speed. Fix: draw the bar with a short glide and show words only (with / against / no lean).
8. **Useful money line hidden.** "Sell all now" existed in 58-60 % of held records and is three folds deep. It belongs in the position card, with its age when missing.
9. **Zeros and empties on show.** Record line shows twelve zeros; five of nine chips can be grey dashes at once; basket and stress tables are half dashes in my rig.
10. **Text cut off.** Order events table: the Evidence column runs off the right edge at 1366 (shots/held_sessionQueue.png). Up to 55 pieces of text under 12 px inside the six rows, 38 in Availability.

## What this stretch should look like (all of it, about 25 words)
```
HOLD - WEAK   +7   [red ====|==== green]   4 of 9
Average price  <==|      Stocks 5 / 43  <===|      Order pressure  |==>
Option money   |         Next wall 2 points        Other book: flat
Sell all now 137.66      Needs 38 points for +20 %
> Why     > Past trades
```
Heights now, all folds shut, trade on: this stretch 559 px of a 1,728 px band. Proposed: about 170 px.

## Who loses what
Nothing is deleted: code, recording and the observer stay. The owner loses sight of the six execution models, the seller stress table, the 50-row stock table and the method text, all of which were asked for (docs/181 lines 260-304). **These need the owner's yes** before they leave the page; folding them low does not.

## Not checked
The page with a live feed; a phone; the sound; whether any reading predicts a win (docs/190 says none has been shown to). The "38 points" and "5 / 43" in the sketch are examples of the form; 5 and 43 are the recorded 09:28 reading, 38 is made up.
''')
print(len(open(W+'14.md',encoding='utf-8').read().splitlines()))
