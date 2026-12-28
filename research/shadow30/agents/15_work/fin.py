import pickle,pandas as pd,csv
R,a=pickle.load(open('R.pkl','rb')); e=pickle.load(open('rows_E.pkl','rb')); g=pickle.load(open('rows_G.pkl','rb'))
d=pd.DataFrame(a+e+g,columns='idea setting book day old_day_pct new_day_pct changed_trades'.split())
d.loc[d.setting=='c20_9y yields','book']='pair+c20_9y'; d.loc[d.setting=='random yields','book']='pair+random_entry'; d.loc[d.setting=='p4 no rest','book']='conductor_p4'
d.loc[d.idea=='E','setting']='third book '+d.setting
d['idea']=d.idea.map({'A':'A profit floor on the pair','B':'B Leader and Breakout added','C':'C Opening range on premium plan','D':'D no late Opening range','E':'E one third book','F':'F third book gives way','G':'G rest after 2nd loser','H':'H plan and no late','G control':'G control random'})
d.to_csv('rules.csv',index=False); c=d.groupby(['idea','setting','book']).size(); print(len(d),len(c),c.unique())
B=[
('conductor_f7','Leader ts_c20_9y (79 trades, 49 lost, -207 %); one day (17 Nov, +545 %) carries it','RETIRE','none','92 % the same trades as f8; without 17 Nov the average day is -11.6 %; sq_expand runs as its own book'),
('conductor_f8','same Leader losses (80 trades, 50 lost, -208 %)','RETIRE','none','93 % the same trades as f7; without 17 Nov -8.9 % a day; rev_fbreak runs as its own book'),
('conductor_nd','two t28 books traded all day: loses before costs','RETIRE','none','262 trades, 167 lost, -0.27 % before costs, -0.82 % after; 10 of 17 days lost'),
('conductor_rg','Leader (-60 %) and Breakout (-42 %); Pullback and Opening range made +195 %','RETIRE','none','every one of the 47 shared trades is in conductor_four; -3.1 % a day against the pair +10.8 %'),
('conductor_av','Breakout (-40 %); its few Leader trades won','KEEP','none; watch its Leader trades only','8 Leader trades, 3 lost, +72 %; two years of real bars favour the filter (283 trades +2.37 %); without 8 Dec -1.0 % a day'),
('conductor_cy','Breakout (-44 %), Leader about zero','RETIRE','none','97 % the same trades as c9s; -6.6 % a day, pair +1.7 %'),
('conductor_p1','forecast book p02_top1: 124 trades, 66 lost, -98 %, nothing before costs','RETIRE','none','188 trades, 103 lost, -0.09 % before costs; -15.7 % a day'),
('conductor_fl','Breakout (-78 %); loses before costs','RETIRE','none','71 trades, 41 lost, -0.30 % before costs; -12.7 % a day; 93 % the same trades as rg'),
('conductor_c9s','Breakout (-44 %) and Leader c20_9s (-24 %)','RETIRE','none','97 % the same trades as cy; -7.9 % a day'),
('conductor_cxe','nothing but chance: best day carries it','RETIRE','none','96 % the same trades as cy; 47 trades, 24 lost; without 21 Dec -5.8 % a day'),
('conductor_four','Breakout (-26 %); best day carries it','KEEP','none','the one old account to compare conductor_av with; 47 trades, 26 lost'),
('conductor_alpha','Breakout (-24 %); best day carries it','RETIRE','none','92 % of its trades are in conductor_four; -0.8 % a day'),
('conductor_s17','Leader: 9 trades, 7 lost, -59 %','RETIRE','keep its settings row: four accounts copy it (apex/config.py:798-804)','all 17 shared trades the same as the three trial accounts'),
('conductor_pf','sells winners early','RETIRE','none','30 sessions: 11 losers saved +134 %, 17 winners cut -216 %; day -2.65 %, early -0.94 %; two years flat to negative on Opening range (docs/191)'),
('conductor_p4','Leader and Breakout hold the slot while the pair signals','RETIRE','none','30 sessions: 25 pair trades (16 winners, +159 %) lost, 83 added trades (47 lost) made +42 %; day -5.3 %, -10.5 % since 2 Dec'),
('conductor_pp','cuts the long Opening range winners at +20 %','TOO FEW','none','one live day; 30 sessions -3.6 % a day, early -0.9 %, two years 0.0; not worse than chance'),
('conductor_pl','no trade yet','KEEP','none','30 sessions +0.1 % a day (9 refused, 3 of them winners), early -3.0 % (3 refused); two years 263 to 254 losing days (live24dec 11.md)'),
('trial_summit','Leader: 6 trades, 5 lost, -56 %','RETIRE','start-up check needs it: change apex/engine/summit_readiness.py:18-28 and apex/config.py:779 together','17 of 17 trades the same as the other two trials'),
('trial_plan_pressure','Leader: 6 trades, 5 lost, -56 %','RETIRE','as trial_summit','17 of 17 trades the same'),
('trial_entry','Leader: 6 trades, 5 lost, -56 %','RETIRE','as trial_summit','17 of 17 trades the same'),
('conductor_y23','one day, the same 4 trades as the live pair','KEEP','none','the record of the account replaced on 24 Dec; the start-up check uses it as reference'),
]
assert len(B)==21
with open('books.csv','w',newline='',encoding='utf-8') as f: w=csv.writer(f); w.writerow('book main_cause verdict change evidence'.split()); w.writerows(B)
