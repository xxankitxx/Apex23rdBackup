import pickle,re
R=pickle.load(open('table.pkl','rb')); full,ent=pickle.load(open('dup.pkl','rb'))
M={}
def put(names,v,why):
    for n in names.split(): M[n]=(v,why)
W='WORKING'; Q='QUIET, AS DESIGNED'
put('m1.5_s0.5 m1.5_s0.6 m2.0_s0.5 m2.0_s0.6 m2.5_s0.6 m2.0_s0.5_bookexit m2.0_s0.5_ivinterp m1.5_s0.4 m2.0_s0.4 m2.5_s0.4 m2.5_s0.5 m2.0_s0.5_novol m2.0_s0.5_trend m2.0_s0.5_d20 m2.0_s0.5_tvfast m1.5_s0.4_r003',Q,'needs a 15-point move in 15 s; such moves are about a third as frequent now (12 a day against 39)')
put('gap3_s0.4 gap5_s0.4 gap3_s0.4_r003','RULE CANCELS ITSELF','idea is "stocks moved, future has not", but the common floor also demands the future moved 15 points in 15 s (paper.py evaluate_entry)')
put('gap3_s0.4_r002','RULE CANCELS ITSELF','as gap3; plus R-002: no normal-day trade in 25 normal days')
put('spot_pb45_r002 c20_9x_r002','BLOCKED BY ITS OWN RULE','R-002 never passed on any normal day; the book is only its parent on expiry days')
put('spot_orb45_r002','BLOCKED BY ITS OWN RULE','R-002: 1 normal-day trade; a break before 10:15 is always refused and uses up that side for the day')
put('m1.5_s0.4_r002 spot_dc12_t12_r002','BLOCKED BY ITS OWN RULE','R-002 refuses nearly every normal-day trade')
put('spot_orb45',"FAULT (live book)",'trades when it should except 9 Nov (engine stall) and 3 Dec (index distrusted); range itself wrong on 25 Nov, 1, 10, 14 Dec')
put('spot_orb45_r003 spot_orb45_r005','FAULT (shares it)','same wrong opening range as spot_orb45')
put('fade20 fade60 conductor_fo',Q,'signals re-counted on Nifty: only a big stretched move fires it; one or none in the last 10 days')
put('fade60x fade3x itm_vw',Q,'expiry days only')
put('thr_sis thr_hw',Q,'only the session before expiry; traded on 6 of 6 such days')
put('conductor_nd',Q,'normal days only; also silent 3 Dec (index distrusted)')
put('noise_brk ec_noise_brk rev_fbreak orbfade',Q,'normal days only')
put('mem_brk',Q,'6 live days, 0 triggers when re-run on full option prices; nearest 22 Dec 4.7x volume against 5x. Its own log lines are lost (record fault)')
put('conductor_f2','NEVER TESTED','its extra book is refused every time by the bench rule or because the account is busy; identical to conductor_m')
put('conductor_xs','NEVER TESTED','the expiry switch has chosen the normal pool on every expiry day; identical to conductor_m')
put('conductor_f8 conductor_f7 conductor_fd',W,'over 90 % the same trades as conductor_m')
put('conductor_pl','NOT STARTED','built 24 Dec, first session is the next one')
par={b:[] for b in R}
for r,a,b,*_ in sorted(full,reverse=True):
    if a in par and b in par: par[a].append((r,b)); par[b].append((r,a))
out=['# Every configured book (170), last 10 sessions 11-24 Dec','','n10 = trades / days traded in the last 10; earlier = trades a day before 11 Dec; twin = book with the same contract, buy second and sell second.','','|book|first seen|first trade|last trade|n10|a day now|a day earlier|verdict|why|closest twin|','|-|-|-|-|-|-|-|-|-|-|']
import collections; c=collections.Counter()
for b,r in R.items():
    v,w=M.get(b,(W,'')); c[v]+=1; t=max(par[b],default=None)
    f=lambda x:'' if x is None else f'{x:.1f}'
    out.append(f"|{b}|{r['since']}|{r['first']}|{r['last']}|{r['n10']}/{r['d10']}|{f(r['rl'])}|{f(r['re'])}|{v}|{w}|{'' if not t else f'{t[1]} {100*t[0]:.0f} %'}|")
open('VERDICTS.md','w',encoding='utf-8').write('\n'.join(out)+'\n'); print(c, sum(c.values()), [x for x in M if x not in R])
import sys; sys.path.insert(0,'D:/ApexOptions/research/books25dec'); import bench as B, numpy as np
n=[]
for d in B.days():
    s=B.day(d).spot[1500:23400]; m=np.abs(s[15:]-s[:-15])>=15; n.append(int((m[1:]&~m[:-1]).sum()))
print('mean 15-pt moves a day earlier',np.mean(n[:-10]),'last10',np.mean(n[-10:]))
