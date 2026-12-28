import csv,pandas as pd
from com import W
c4="wrong from the start: 15 of 23 losers never got 3 % up; without the best two trades -2.58 % a trade"
c5="normal-day trades lose 0.89 % each; all profit is 8 Dec (+34 of +30 points)"
c6="16 trades, 11 lost; profit is two trades on 8 Dec (+61 of +36 points)"
R=[("m1.5_s0.4",c4,"KEEP","keep as the parent of the rule copies","34 trades 20 days -0.50 %; early 24 trades +1.54 %"),
("m1.5_s0.5",c5,"RETIRE","same book as m2.0_s0.5","all 44 trades of 46 sessions identical"),
("m1.5_s0.6",c6,"RETIRE","same book as m2.0_s0.6","all 33 trades of 46 sessions identical"),
("m2.0_s0.4",c4,"RETIRE","same book as m1.5_s0.4","all 58 trades of 46 sessions identical"),
("m2.0_s0.5",c5,"KEEP","the base every variant is compared with","23 trades 16 days +1.31 %, without best two -1.69 %"),
("m2.0_s0.6",c6,"KEEP","one copy of the 0.6 level is enough","16 trades 10 days +2.22 %, without best two -1.80 %"),
("m2.5_s0.4",c4,"RETIRE","same book as m1.5_s0.4","one trade different in 46 sessions (10 Dec 09:30, -3.7 %)"),
("m2.5_s0.5",c5,"RETIRE","same book as m2.0_s0.5","all 44 trades identical"),
("m2.5_s0.6",c6,"RETIRE","same book as m2.0_s0.6","all 33 trades identical"),
("gap3_s0.4","5 of 7 lost; all 7 trades are also in m1.5_s0.4","TOO FEW","none","7 trades 6 days +2.38 %, one trade of +24 % decides it"),
("gap5_s0.4","5 of 6 lost; the gap3 episodes, up to 2 s later","RETIRE","same episodes as gap3_s0.4","6 trades 5 days; no episode of its own in the 30 sessions"),
("m2.0_s0.5_bookexit","sells after about 25 seconds: cut +41.7 % to +0.5 % on 8 Dec","TOO FEW","none","23 trades +0.48 %; early 22 trades -0.93 %"),
("m2.0_s0.5_ivinterp",c5,"RETIRE","same book as m2.0_s0.5","all 44 trades identical: its volatility cap never decided a trade"),
("m2.0_s0.5_novol","36 of 57 lost, 24 never 3 % up; before costs +0.13 %","NEW VERSION","add the 30-minute trend rule","trend rule: day gain +3.01, odd +1.19, even +4.82, early +1.78; 21 trades changed on 16 days; two-year stand-in fails"),
("m2.0_s0.5_trend","10 of 18 lost; 8 Dec made 65.7 of its 67.2 points","KEEP","keep unchanged; it is the live test of the trend rule","18 trades 14 days +3.73 %, without best two +0.10 %; early 15 trades +3.01 %"),
("m2.0_s0.5_d20","wide stop: 8 Dec 14:28 lost 49.5 % and 13:13 lost 32.7 %","TOO FEW","none","21 trades -0.42 %, without best two -5.22 %"),
("m2.0_s0.5_tvfast","18 of 23 sold by its quick exit after about 1 minute","TOO FEW","none","23 trades +0.42 %; early 22 trades -0.16 %"),
("m1.5_s0.4_r002","trades almost only on expiry days; 34 points from 8 Dec","TOO FEW","none","13 trades 7 days +1.37 %, without best two -4.35 %"),
("gap3_s0.4_r002","three trades","TOO FEW","none","3 trades 2 days"),
("m1.5_s0.4_r003",c4,"RETIRE","same book as m1.5_s0.4","one trade different in 30 sessions (17 Dec 10:48, -1.8 %)"),
("gap3_s0.4_r003","same as gap3_s0.4","RETIRE","same book as gap3_s0.4","all 7 trades of 30 sessions identical")]
assert len(R)==21
w=csv.writer(open(W+'books.csv','w',newline='')); w.writerow("book main_cause verdict change evidence".split()); w.writerows(R)
M=pd.read_pickle(W+'M.pkl'); L=M[M.per=='L30']
for b in ('m2.0_s0.5','m2.0_s0.6','m2.0_s0.5_trend'): x=L[L.book==b]; print(b,x.cost.sum(),x[x.day=='2026-12-08'].cost.tolist())
g5=set(zip(L[L.book=='gap5_s0.4'].day,L[L.book=='gap5_s0.4'].episode)); g3=set(zip(L[L.book=='gap3_s0.4'].day,L[L.book=='gap3_s0.4'].episode)); s4=set(zip(L[L.book=='m2.0_s0.4'].day,L[L.book=='m2.0_s0.4'].episode)); print(len(g5-g3),len(g3-s4))
r=pd.read_csv(W+'rules.csv'); print(r.groupby(['idea','setting','book']).size().describe(),r.isna().sum().sum())
