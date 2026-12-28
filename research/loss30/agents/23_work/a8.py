from g import *
M,T,bk,ac=pickle.load(open(H+'M.pkl','rb')); P1=ser(['apex_edge','orb_right']); P=['apex_edge','orb_right']; O=[]
def put(i,s,b,S,ch):
    for d in ALL: O.append((i,s,b,d,round(P1[d],3),round(S[d],3),ch(d)))
n=lambda *bs:(lambda d:sum(len(L.legs(x,d)) for x in bs))
put('A split','two accounts','|'.join(P),M[P].mean(axis=1),n(*P)); put('A split','recorded ranges','apex_edge|spot_orb45',M[['apex_edge','spot_orb45']].mean(axis=1),n('apex_edge','spot_orb45'))
import importlib.util,io,contextlib
src=open(H+'a2.py').read(); src=src[src.index('def overflow'):src.index('def trades')]; exec(src); a,_=overflow(P,ALL); put('A split','overflow','|'.join(P),a.mean(axis=1),n(*P))
put('control','pair + idle','idle',P1/2,lambda d:0); put('control','pair + random_entry','random_entry',(P1+M['random_entry'])/2,n('random_entry'))
F7=['apex_edge','orb_right','spot_dc12_t12','t28_gap','c20_9y','sq_expand','m2.0_s0.5']
put('D family','seven families','|'.join(F7),M[F7].mean(axis=1),n(*F7)); put('D family','pair + Leader','c20_9y',(P1+M['c20_9y'])/2,n('c20_9y')); put('D family','pair + Leader + 12-min','c20_9y|spot_dc12_t12',(P1+M['c20_9y']+M['spot_dc12_t12'])/3,n('c20_9y','spot_dc12_t12'))
for g in ('edge_gate_only','edge_gate_trail','edge_breakout'): put('G same buys other sales',g,'apex_edge|'+g,M[['apex_edge',g]].mean(axis=1),n('apex_edge',g))
# F: equal again each morning against growing alone (money after each day, as % of start, both ways)
for lab,S in (('pair split',M[P]),('pair + Leader',pd.DataFrame({'p':P1,'l':M['c20_9y']})),('pair + sq_expand',pd.DataFrame({'p':P1,'s':M['sq_expand']}))):
    for ds in (L30,E16):
        s=(1+S.loc[ds].mean(axis=1)/100).cumprod(); al=(1+S.loc[ds]/100).cumprod().mean(axis=1); print('F',lab,'30' if ds is L30 else '16','equal each morning x%.2f, alone x%.2f'%(s.iloc[-1],al.iloc[-1]))
        for d in ds: r=al.pct_change().fillna(al.iloc[0]-1)*100; O.append(('F share again (old = growing alone)',lab,'',d,round(r[d],3),round(S.loc[d].mean(),3),0))
O+=pickle.load(open(H+'row3.pkl','rb')); O+=pickle.load(open(H+'row5.pkl','rb'))
pd.DataFrame(O,columns='idea setting book day old_day_pct new_day_pct changed_trades'.split()).to_csv(H+'rules.csv',index=False); print(len(O))
# the one lead over two years: group day of pair|orbfade against pair|idle, range and odd/even
y=[r for r in pickle.load(open(H+'row5.pkl','rb')) if r[0]=='two years']; q={}
for r in y: q.setdefault(r[1],{})[r[3]]=r[5]
def boot(z): g=np.random.default_rng(1); m=z[g.integers(0,len(z),(4000,len(z)))].mean(1); return '(%.2f to %.2f)'%tuple(np.percentile(m,[5,95]))
for b in ('orbfade','spot_pb45','Leader copy'):
    z=(pd.Series(q['pair + '+b])-pd.Series(q['pair + idle'])).values; print('two years, pair|%s less pair|idle %+.2f a day %s odd %+.2f even %+.2f'%(b,z.mean(),boot(z),z[::2].mean(),z[1::2].mean()))
for b in ('orbfade','sq_expand','rev_fbreak','c20_9y'): z=(M[b][L30]/2).values; print('30 days, partner %s less idle %+.2f %s'%(b,z.mean(),boot(z)))
