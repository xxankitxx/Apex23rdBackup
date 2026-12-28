"""24 Dec, 12:05. Suspected mistakes seen in today's trades, FIXED BEFORE ANY RESULT, counted on past trades of the live pair.
A) two earlier years: research/live23dec/M/trades_hist2.csv (rebuilt trades, both fill assumptions kept apart), spot minutes from the
   history database (read only).  B) live weeks to 22 Dec: research/live23dec/K/trades.csv (98 trades; no spot, so only the order checks).
Checks (each splits the trades in two; mean net %, lost of n, for each book):
 1 AGAINST THE DAY: put bought while Nifty is above its open, or call while below.
 2 LATE: bought with the day when Nifty is already 0.6 % or more from its open (today's 11:06 put: 0.68 %).
 3 SAME SIDE AGAIN after a winner on that side earlier in the day (any of the two books).
 4 SAME SIDE AGAIN after a loser on that side.     5 SECOND OR LATER trade of that book in the day.
 6 AFTERNOON: bought at 12:00 or later.            7 OPENING RANGE broken in the first minute it can be (10:00).
A difference counts only if both halves of the two years agree in sign and a day-resampled 95 % range leaves out zero."""
import csv,sqlite3,collections,numpy as np,ctypes,os
ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(),0x40)
os.chdir('D:/ApexOptions/research'); rng=np.random.default_rng(1)
con=sqlite3.connect("file:D:/ClaudeCodeImproved/mythos/data/history/history.db?mode=ro&immutable=1",uri=True)
def feats(rows,spot):
    by=collections.defaultdict(list)
    for r in rows: by[r['day']].append(r)
    for d,v in by.items():
        v.sort(key=lambda r:r['time_in']); sp=spot(d) if spot else None
        for i,r in enumerate(v):
            s=1 if r['side']=='CE' else -1; prev=[p for p in v[:i] if p['time_out']<=r['time_in']]; same=[p for p in prev if p['side']==r['side']]
            f={}
            if sp:
                m=int(r['time_in'][:2])*60+int(r['time_in'][3:5])-556; c=[sp[k] for k in range(max(0,m-3),m+1) if k in sp]; o=sp.get(0)
                if c and o: g=100*(c[-1][1]/o[0]-1)*s; f['1 against the day']=g<0; f['2 late, 0.6 % gone']=g>=.6
            f['3 same side after a winner']=bool(same) and same[-1]['net']>0; f['4 same side after a loser']=bool(same) and same[-1]['net']<=0
            f['5 second or later of the book']=any(p['book']==r['book'] for p in prev); f['6 from 12:00']=r['time_in']>='12:00'
            if r['book']=='spot_orb45': f['7 broken at 10:00']=r['time_in']<'10:01'
            r['f']=f
    return rows
def show(rows,halves):
    D=sorted({r['day'] for r in rows}); mid=D[len(D)//2]
    for bk in ('apex_edge','spot_orb45','both'):
        R=[r for r in rows if bk in('both',r['book'])]
        for k in sorted({k for r in R for k in r['f']}):
            a=[r for r in R if r['f'].get(k) is True]; b=[r for r in R if r['f'].get(k) is False]
            if len(a)<4 or len(b)<4: print(bk,k,'too few',len(a)); continue
            M=lambda q:np.mean([r['net'] for r in q]); L=lambda q:'%d of %d lost'%(sum(r['net']<=0 for r in q),len(q)); h=''
            if halves:
                h=' halves '+' '.join('%+.2f'%(M([r for r in a if (r['day']<mid)==w])-M([r for r in b if (r['day']<mid)==w])) for w in(True,False))
            ix={d:i for i,d in enumerate(D)}; X=np.zeros((len(D),4))
            for q,j in((a,0),(b,2)):
                for r in q: X[ix[r['day']],j]+=r['net']; X[ix[r['day']],j+1]+=1
            z=X[rng.integers(0,len(D),(3000,len(D)))].sum(1); w=z[:,0]/np.maximum(z[:,1],1)-z[:,2]/np.maximum(z[:,3],1); lo,hi=np.percentile(w,[2.5,97.5])
            print(f"{bk:10} {k:30} yes {M(a):+.2f} % ({L(a)}) | no {M(b):+.2f} % ({L(b)}) | gap {M(a)-M(b):+.2f} ({lo:+.2f} to {hi:+.2f}){h}{'  <<<' if lo*hi>0 else ''}")
if __name__=='__main__':
    H=list(csv.DictReader(open('live23dec/M/trades_hist2.csv')))
    def spot(d):
        return {int(t[11:13])*60+int(t[14:16])-555:(o,c) for t,o,c in con.execute("select ts,o,c from bars where kind='spot' and expiry='' and strike=0 and right='' and interval='1minute' and ts between ? and ?",(d+' 09:15',d+' 15:30'))}
    C={}; cs=lambda d:C.setdefault(d,None) or C.__setitem__(d,spot(d)) or C[d]
    for mode in sorted({r['mode'] for r in H}):
        R=[dict(r,net=float(r['net_ret'])) for r in H if r['mode']==mode and r['book'] in('apex_edge','spot_orb45')]
        print('\nTWO YEARS',mode,len(R),'trades'); show(feats(R,cs),True)
    K=[dict(r,net=float(r['net_ret']),side=r['key'][-2:]) for r in csv.DictReader(open('live23dec/K/trades.csv'))]
    if K and 'time_out' not in K[0]:
        E={(r['day'],r['book'],r['time_in']):r['time_out'] for r in csv.DictReader(open('live23dec/exits/trades.csv')) if 'time_out' in r}
        for r in K: r['time_out']=E.get((r['day'],r['book'],r['time_in']),r['time_in'])
    print('\nLIVE WEEKS',len(K),'trades'); show(feats(K,None),False)
