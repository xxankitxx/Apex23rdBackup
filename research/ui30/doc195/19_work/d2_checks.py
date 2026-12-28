"""Checks outside the 198 (listed in the design). Every line printed is one look; they are counted at the end."""
from stats import *
bt=Boot(); S=U['sp180']; f=lambda v:'%+.2f'%v; H=(60,180,600); cnt=0; isx=np.array([d in EXP for d in DAYS])
PO=np.concatenate([np.load(p)['p'] for p in sorted(glob.glob(W+'pool_*.npz'))]).astype(float)      # day, side, price class, clock class, move class, (n, 3 net, 3 middle)
def other(z,p=''):
    """same side, price class, clock class and move class on the OTHER days of the same kind"""
    out=np.full((len(z['di']),6),np.nan); sd=(~z['ce']).astype(int); g=np.isfinite(z[p+'pc'].astype(float)); a,b,c=(np.nan_to_num(z[p+x].astype(float)).astype(int) for x in ('pc','tc','bin'))
    for kind in (False,True):
        T=PO[isx==kind].sum(0); m=g&(z['exp']==kind); t=T[sd[m],a[m],b[m],c[m]]-PO[z['di'][m],sd[m],a[m],b[m],c[m]]
        T2=PO.sum(3); T3=T.sum(2); t2=T3[sd[m],a[m],c[m]]-T2[z['di'][m],sd[m],a[m],c[m]]; few=t[:,0]<300; t[few]=t2[few]                  # any clock time when too few
        out[m]=np.where(t[:,:1]>=300,t[:,1:]/np.maximum(t[:,:1],1),np.nan)
    return out
def line(name,di,v,tail=''):
    global cnt; cnt+=1; ok=np.isfinite(v); d,x=di[ok],v[ok].astype(float); e,b=bt(d,x); return f"{name} {f(e)} ({f(np.nanpercentile(b,2.5))} to {f(np.nanpercentile(b,97.5))}) n {len(x)}{tail}"
def two(da,va,db,vb):
    global cnt; cnt+=1; a=np.isfinite(va); b=np.isfinite(vb); e1,b1=bt(da[a],va[a].astype(float)); e2,b2=bt(db[b],vb[b].astype(float)); z=b1-b2; return f"{f(e1)} against {f(e2)}: {f(e1-e2)} ({f(np.nanpercentile(z,2.5))} to {f(np.nanpercentile(z,97.5))}) n {a.sum()} and {b.sum()}"
P0,PL=other(U),other(U,'L'); g=dict(groups(U)); e=U['exp']
sets=[('all',S),('ordinary',S&~e),('expiry',S&e),('calls',S&U['ce']),('puts',S&~U['ce'])]
for way,p,P,k in (('AT ONCE','',P0,np.ones(len(S),bool)),('AFTER 60 s','L',PL,U['stay'])):
    for h in range(3):
        print(way,MIN[h],'min'); r=U[p+'res%d'%h]
        for nm,m in sets:
            m=m&k; d=U['di'][m]; print('   ',nm.ljust(9),'|',line('later',d,(r-U[p+'N%d'%h])[m]),'|',line('first five later',d,(r-U[p+'M%d'%h])[m]),'|',line('5-min move equal too',d,(r-U[p+'B%d'%h])[m]),'|',line('other days',d,(r-P[:,h])[m]))
print('SPACING AND SETS (after charges | minus later)')
for way,p,k in (('at once','',np.ones(len(S),bool)),('after 60 s','L',U['stay'])):
    for nm,m in (('600 s apart',U['sp600']),('every break, unspaced',np.ones(len(S),bool)),("document's own set",U['doc']),('in the document\'s archive',S&U['ark']),('not in it',S&~U['ark'])):
        m=m&k; d=U['di'][m]; print('  ',way,nm.ljust(26),*(f"| {MIN[h]} min {line('',d,U[p+'res%d'%h][m])} , {line('',d,(U[p+'res%d'%h]-U[p+'N%d'%h])[m])}" for h in range(3)))
print('STAYED 60 s AGAINST CAME BACK, both bought after the 60 s')
for h in range(3): m1,m2=S&U['stay'],S&~U['stay']; print('  ',MIN[h],'min',two(U['di'][m1],U['Lres%d'%h][m1],U['di'][m2],U['Lres%d'%h][m2]),'| each minus its later moment',two(U['di'][m1],(U['Lres%d'%h]-U['LN%d'%h])[m1],U['di'][m2],(U['Lres%d'%h]-U['LN%d'%h])[m2]))
print('stayed all 60 s:',round(100*U['stay'][S].mean(),1),'%; above the line at second 60:',round(100*U['at60'][S].mean(),1),'%; second of the first return, middle of those that came back:',np.median(U['back_s'][S&~U['stay']]))
print('HOW FAR ABOVE THE LINE THE ASK ALREADY STANDS'); q=np.percentile(U['over'][S],[33.3,66.7]); print('   thirds at',np.round(q,2))
for nm,m in (('lowest third',U['over']<=q[0]),('middle third',(U['over']>q[0])&(U['over']<=q[1])),('highest third',U['over']>q[1])):
    m=m&S; d=U['di'][m]; print('  ',nm,*(f"| {MIN[h]} min {line('',d,U['res%d'%h][m])} , minus later {line('',d,(U['res%d'%h]-U['N%d'%h])[m])}" for h in range(3)))
print('ONE LAKH, ONE PURCHASE AT A TIME (first break of the day, next one after the sale)')
for way,p,k,x in (('at once','',np.ones(len(S),bool),0),('after 60 s','L',U['stay'],60)):
    for h in range(3):
        r=U[p+'res%d'%h]; o=np.flatnonzero(k&np.isfinite(r)); o=o[np.lexsort((U['i'][o],U['di'][o]))]; T=[]; D=-1; fr=0
        for j in o:
            t=U['i'][j]+x+1
            if U['di'][j]!=D: D,fr=U['di'][j],0
            if t>=fr: T.append(j); fr=t+H[h]
        T=np.array(T); day=np.array([100*(np.prod(1+r[T[U['di'][T]==q]]/100)-1) for q in range(40)]); n1=U[p+'N%d'%h][T]
        print('  ',way,MIN[h],'min: trades',len(T),'lost',int((r[T]<=0).sum()),'| losing days',int((day<=0).sum()),'of 40 | average day',f(day.mean()),'%, middle day',f(np.median(day)),'% |',line('trade',U['di'][T],r[T]),'|',line('minus later',U['di'][T],r[T]-n1))
print('looks in this script:',cnt)
