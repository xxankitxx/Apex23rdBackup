import csv
base="since 17 Nov"
R=[
("conductor","It was several different pools in 30 sessions; the c20/t28 and Leader pools made nothing after costs (177 trades, 109 lost, -0.22 % each)","KEEP","none here; it became the pair on 24 Dec, so only 24 Dec is comparable","136 refused trades averaged -0.81 % against -0.22 % taken; 36 % chance by luck. Pair rebuilt on the same 27 days: 6 losing days, +14.5 % a day against 15 and +2.4 %"),
("conductor_sl","Same pool as conductor_m; the side lock refuses winners and losers alike","RETIRE","remove","109 distinct refusals, 64 lost, avg -0.57 %, luck 48 %; it refused 19 of 40 trades that made 15 %+"),
("conductor_wp60","Same pool as conductor_m; the 15-minute pause changed 11 days","RETIRE","remove; pauses after losses are already settled","37 refusals, 28 lost, avg -4.13 %, luck 5-8 % before allowing for six rules tried; day result still 2.4 % worse (it refused a +66.6 % trade on 17 Nov)"),
("conductor_d1","Added thrust books lose before costs","RETIRE","remove","87 added trades on 6 days, 46 lost, -1.98 % each, -1.45 % before costs; 7.2 % a day worse than conductor_m (range -14.8 to -0.9)"),
("conductor_fd","Added fades rarely get the account","RETIRE","remove","18 added trades, 12 lost, +0.11 % each, -4.49 % without the best two"),
("conductor_fo","Two fade books that already keep their own records","RETIRE","remove; read fade20 and fade60 themselves","9 trades, 8 lost, -8.39 % each: too few to judge the fades, but the account adds nothing"),
("conductor_xs","Exact copy: the switch has stayed in pool mode","RETIRE","remove (duplicate)","247 of 247 trades the same as conductor_m since 17 Nov"),
("conductor_rt","Its book c20_9t left the pool in November","RETIRE","remove (duplicate)","141 of 141 trades the same as conductor_m since 2 Dec"),
("conductor_v1","Old five-Leader pool; one day carries it","RETIRE","remove; its trades can be rebuilt exactly from the books","+5.96 % a day, -4.62 % without 17 Nov; no refusals"),
("conductor_candidate","Frozen 16 Nov plan; one day (+503 %) carries it","RETIRE","remove","+12.99 % a day, -5.84 % without 17 Nov; its expiry rule refused 104 trades averaging +1.67 %"),
("conductor_m","The pool with no refusals: 0.34 % a trade before costs, -0.05 % after","KEEP","keep as the one reference for the old four-book pool, only while conductor_four is kept","247 trades, 147 lost; five other accounts are copies of it"),
("conductor_g1","Room-to-level rule separates nothing","RETIRE","remove","55 distinct refusals, 25 lost, 30 won, avg +0.22 %; luck 61 %"),
("conductor_g2","Rule also refuses entries that have just broken the day's extreme (negative room)","RETIRE","remove rather than repair","83 refusals, avg +2.10 %, worse than chance; it refused 13 of 38 trades that made 15 %+, one of +92.8 % on 8 Dec"),
("conductor_g3","No put after VIX fell: separates nothing","RETIRE","remove","66 refusals, 42 lost, avg -0.19 % against -0.18 % taken; luck 53 %"),
("conductor_g4","Quiet-premium rule leans the right way, not beyond luck","RETIRE","remove","100 refusals, 57 lost, avg -0.87 % against +0.35 % taken, luck 16 %; day gain +2.74 %, odd days -1.22, even days +7.00"),
("conductor_f1","Added 12-minute breakouts, no better than random entries","RETIRE","remove","72 added trades on 9 days, 47 lost, +0.66 % each, -0.60 % without the best two; 15 % of random sets as good"),
("conductor_f2","Exact copy: the filler never traded","RETIRE","remove (duplicate)","247 of 247 trades the same as conductor_m; orbfade added none in 27 days"),
("conductor_f3","Added t28_fill, no better than random entries","RETIRE","remove","94 added trades on 13 days, 55 lost, +0.23 % each, -0.41 % without the best two"),
("conductor_f4","Too many trades: the filler makes 0.17 % before costs","RETIRE","remove","216 added trades, 120 lost, -0.36 % each; 4.2 % a day worse than conductor_m (range -7.5 to -0.9)"),
("conductor_f5","Too many trades: the filler makes 0.16 % before costs","RETIRE","remove","286 added trades, 152 lost, -0.36 % each; 2.7 % a day worse"),
("conductor_f6","Filler makes 0.11 % before costs","RETIRE","remove","35 added trades, 18 lost, -0.41 % each"),
("conductor_ts","ts_c20_9y became the live Leader on 2 Dec, so the swap swaps nothing","RETIRE","remove (duplicate)","141 of 141 trades the same as conductor_m since 2 Dec; its lead is one day, 1 Dec (+142 %)"),
("conductor_alt","No other Leader to swap in since 2 Dec","RETIRE","remove (duplicate)","246 of 247 trades the same as conductor_m since 17 Nov"),
]
csv.writer(open('books.csv','w',newline='',encoding='utf8')).writerows([("book","main_cause","verdict","change","evidence")]+R); print(len(R))
