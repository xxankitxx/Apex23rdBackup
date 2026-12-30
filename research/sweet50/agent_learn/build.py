"""joins the working parts into the single final file mech.py, keeping only the classes that are used"""
import ast
H="D:/ApexOptions/research/sweet50/agent_learn/"
L=[("Logit","chance line","A logistic line on 16 readings (index moves, range, straddle, crowd, results so far today) is refitted each morning on all past paper trades; refuse a pair trade scoring in the lowest 30 % of past pair trades."),
("Ridge","profit line","Same readings, but a straight line that predicts the size of the result, refitted each morning; refuse the lowest 30 %."),
("KNN","nearest neighbours","Find the 40 past situations most like this one; refuse the pair trade when their average result is in the lowest 30 % of what pair trades have had."),
("NB","naive Bayes","Each reading votes on its own, by how often winners and losers fell in its four bands; refuse the lowest 30 %."),
("Tree","small decision tree","Three yes/no questions learned each morning from all past trades; refuse the pair trade if its branch is among the lowest 30 %."),
("Boost","boosted yes/no questions","25 small yes/no rules, each correcting the ones before, refitted each morning; refuse the lowest 30 %."),
("Forest","random forest","40 random three-question boxes averaged (fixed seed); refuse the lowest 30 %."),
("MLP","small neural network","A six-cell network trained each morning on past trades (fixed seed); refuse the lowest 30 %."),
("BigLoss","full-stop alarm","A logistic line learns only the chance of a full loss (worse than -8 %); refuse the 30 % of pair trades with the highest chance."),
("Novel","never seen before","Refuse a pair trade when the situation is in the oddest fifth, that is, least like anything in past sessions."),
("SignalFacts","facts on the signal","A logistic line on the facts printed with each signal (trend strength, spread, volatility, breadth and so on); refuse the lowest 30 %."),
("OpenLogit","any book, top one per cent","Pair first; any other book with a positive past may trade when the chance line puts its signal in the top 1 % of all past trades."),
("LCB","safest guest","Pair plus one guest a day: the paper book with the best past average after taking off one unit of doubt."),
("Thompson","Thompson guest","Pair plus one guest a day, chosen by a random draw from each book's possible true average (fixed seed)."),
("Kalman","drifting averages","Each book's true average is tracked as it drifts; pair books play while theirs is above zero, and one guest joins only if its lower bound is above zero."),
("Hedger","guest for losing days","The book that did best on the pair's past losing days may trade, but only while the account is down today."),
("LateGuest","guest only in silence","The safest guest may trade only when two hours have passed without any account trade."),
("HourGuest","guest of the hour","Pair plus, in each clock hour, the book with the best past average in that hour, if above +3 % a trade."),
("FamilyBayes","family-weighted guest","Book averages are pulled toward their family's; the best such book gets one trade a day, only while the account is not in profit."),
("GuestGate","guest through the alarm","The safest guest gets one trade a day, and only a signal the full-stop alarm puts among the safest third of pair trades."),
("LearnStop","learned day stop","16 day-stop rules (profit, loss, trade count, clock) are replayed on all past days; today uses the one with the best record so far."),
("PeakStop","usual best point","Stop buying for the day once the day's profit is above the middle one of the pair's best points of past days (at least +8 %)."),
("LockTight","tight after the usual best","Past that usual best point the pair may go on, but only with a 5 % stop."),
("QTable","go on or go home","Learns from replayed days whether going on from this state (profit so far, trades done) helped or hurt the day; stop where it hurt."),
("Pause","learned rest after a loss","Rest 0 to 90 minutes or the whole day after a loss, whichever would have served past days best."),
("ExitBandit","exit bandit","Four exits compete (own, stop -10, sell +15, sell +20 with stop -10); each trade uses the one with the best optimistic average of the account's own trades."),
("DoubtExit2","quick exit when in doubt","Take every pair trade, but one flagged by the full-stop alarm sells at +10 % with a 10 % stop."),
("Markov","after-the-last-trade habit","Refuse when this book, after a last pair trade with the same result and the same or other side, has lost on average (shrunk)."),
("KthTrade","trade number","Refuse the first, second, third... trade of the day if that number has lost on average so far."),
("HourTab","book by clock","Refuse a pair book in a 45-minute slot where its past average is negative (shrunk)."),
("DayKind","kind of day","Refuse when the pair book has lost on past days of this kind (expiry, eve, trade with or against the opening gap)."),
("SimilarDays","five most similar days","Compare today's path up to this minute with past days; refuse when pair trades after this time lost on the five nearest."),
("OneRule","one learned fact","The one yes/no reading that splits the pair's own record most clearly is found each morning; refuse its losing side."),
("DayMarkov","yesterday decides","Each pair book plays today only if, after days like its last one (won or lost), its next day was not a loser."),
("Cusum","bench on a slump","Bench a pair book while its running slump on paper is deeper than 25 points; it returns when paper trades mend it."),
("HMM","is the tape working","Every finished paper trade moves the belief that signals are working now; no buying while the belief is low."),
("SideHedge","side weights","Calls and puts each carry a weight moved by today's finished paper trades; refuse the clearly weaker side."),
("Breadth","share of winners today","A learned line from the share of paper trades won so far today to the pair's result; refuse when it says below zero."),
("CrowdLine","crowded entry","A learned line from the number of books that just bought the same side to the pair's result; refuse when below zero."),
("VolLine","straddle direction","A learned line from the straddle's last 15 minutes to the pair's result; refuse when below zero."),
("BadCrowd","losers on my side","Contrarian: refuse when, in the last 15 minutes, proven losing books on the same side outnumber those on the other side by more than two."),
("GoodLive","good books' open trades","Books with a positive past vote with their open trades, weighted by past average; refuse when the vote is against the trade."),
("Elo","Elo top 25","Books trading in the same 20 minutes play matches and earn ratings; refuse when the open trades of the 25 top-rated books lean the other way."),
("Friends","friends and strangers","Learns for each other book whether its presence went with better or worse pair trades; refuse when those present are a bad sign."),
("C_PeakLoss","usual best + full-stop alarm","Stop for the day at the usual best point, and refuse trades the full-stop alarm flags."),
("C_PeakElo","usual best + Elo","Stop for the day at the usual best point, and refuse when the top-rated books' open trades lean the other way."),
("C_PeakBad","usual best + losers on my side","Stop for the day at the usual best point, and refuse when proven losing books crowd the same side."),
("C_LossBad","alarm + losers on my side","Refuse when either the full-stop alarm or the losing-books crowd says no."),
("C_Comm","committee of seven","Seven learners vote (losers crowd, Elo, good books, alarm, boosted, similar days, habit); take the pair trade only when at least four agree."),
("C_Trust","trusted advisers","Eight learners vote, each weighted by how right its past yes and no were on pair trades; refuse when the weighted vote is negative.")]
src=[]; seen={}
for f in ("learn_base","b1","b2","b3","b4","b5","b7"):
    t=open(H+f+".py").read(); T=ast.parse(t)
    for n in T.body:
        s=ast.get_source_segment(t,n); 
        if isinstance(n,(ast.Import,ast.ImportFrom)) and (f!="learn_base" and ("from b" in s or "learn_base" in s or "sys" in s)): continue
        nm=getattr(n,"name",None)
        if isinstance(n,ast.Expr): continue
        if isinstance(n,ast.Assign) and n.targets[0].id in("M","MECHS"): continue
        src.append((nm or (n.targets[0].id if isinstance(n,ast.Assign) and hasattr(n.targets[0],"id") else None),s,{x.id for x in ast.walk(n) if isinstance(x,ast.Name)}))
need={c for c,_,_ in L}; 
while True:
    new=set().union(*[u for n,_,u in src if n in need])&{n for n,_,_ in src}|need
    if new==need: break
    need=new
out='"""Fifty learning ways to run the live panel. Every one starts as the live pair and learns only from what the bench has shown it:\npast sessions, today\'s finished paper trades, the index path. Built by build.py from the working parts b1..b7."""\n'+"\n".join(s for n,s,_ in src if n is None or n in need)
out+="\nMECHS=[\n"+",\n".join(f"dict(name={a!r}, how={h!r}, make={c})" for c,a,h in L)+"]\n"
open(H+"mech.py","w",encoding="utf-8").write(out); print(len(L),len({a for _,a,_ in L}),len(out))
