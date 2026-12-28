from lib import *
P=g[g.ep_type=='SPOT-PULLBACK'].copy(); P=P[P.day>='2026-10-29']
P['pri']=(P.book!='t28_gap').astype(int); P=P.sort_values(['pri','trigger_t']).drop_duplicates('setup').sort_values('trigger_t')
CUT=(14*60+45-540)*60; F5=(15*60-540)*60
out=[]; miss={}
SET=[('base','',{})]+[('1 slow',str(m),dict(mins=m)) for m in(10,20,30)]+[('2 room',str(k),dict(room=k)) for k in(.75,1.,1.25)]+[('4 strike',s,dict(st=s)) for s in('0.46','nearest','one in')]+[('6 two','slow20+room1',dict(mins=20,room=1.))]+[('7 ask again','room %dm'%w,dict(room=1.,wait=w*60)) for w in(2,5,10)]+[('8 opposite',s,dict(opp=s)) for s in('structure','t28 exits')]
def alive(S,pb,d,j):   # setup still valid at second j
    e=pb['ext_px']; f=(e-S[j])*d/pb['rng']; return f
for day,z in P.groupby('day'):
    M=Day2(day); D=M.D; S=D.spot; I=[]
    for r in z.itertuples():
        i=D.sec(r.trigger_t); d=1 if r.rr=='CE' else -1; a,b=M.legs(i,d); k=D.ix[B.key(r)]; K=int(r.strike)
        if r.book in('t28_d46','t28_core','t28_all'):
            q=M.band(r.rr,i); k,K=q['k'],q['K']
        I.append(dict(r=r,i=i,d=d,mins=(b-a)/60,k=k,K=K,pb=J(r.pb),lv=J(r.lv_ahead) or [],x=M.gr(k,K,r.rr,i),setup=r.setup))
    for idea,name,o in SET:
        free=0
        for c in I:
            i,d,k,pb,lv=c['i'],c['d'],c['k'],c['pb'],c['lv']; rr=c['r'].rr; side='same'
            if i<free: continue
            if o.get('opp') and c['mins']<20:
                q=M.band('PE' if d>0 else 'CE',i)
                # existing trade stays; the opposite trade is written as an extra row
                if q:
                    x=run(D,q['k'],i+1,-d,dict(origin=pb['ext_px'],ext_px=pb['origin'],rng=0.),levels(M,i,-d),False,last=F5,plain=o['opp']=='structure')
                    if x: out.append((idea,name,day,c['setup'],'opp',i+1,x[1],x[0],x[3],x[2],c['mins'],q['K']))
                else: miss[(idea,name)]=miss.get((idea,name),0)+1
            if o.get('mins') and c['mins']<o['mins']: continue
            if o.get('room') and M.room(c['x'],i,o['room']):
                if not o.get('wait'): continue
                hit=None; e=pb['ext_px']; mx=0
                for j in range(i+1,min(i+o['wait'],CUT)+1):
                    f=(e-S[j])*d/pb['rng']; mx=max(mx,f)
                    if f<0 or mx>.80: break
                    if .5<=f<=.78:
                        y=M.gr(k,c['K'],rr,j)
                        if y and not M.room(y,j,o['room']): hit=j; break
                if hit is None: continue
                i=hit; side='late'
            if o.get('st'):
                q=M.side(rr,i)
                if o['st']=='0.46': q=[y for y in q if .42<=abs(y['delta'])<=.52]; q=min(q,key=lambda y:abs(abs(y['delta'])-.46)) if q else None
                elif o['st']=='nearest': q=min(q,key=lambda y:abs(y['K']-S[i])) if q else None; q=q if q and abs(q['K']-S[i])<=30 else None
                else: q=next((y for y in q if y['K']==c['K']-50*d),None)
                if not q: miss[(idea,name)]=miss.get((idea,name),0)+1
                else: k=q['k']; side=f"d{abs(q['delta']):.2f} p{q['ltp']:.0f}"
            x=run(D,k,i+1,d,pb,lv,False,last=F5)
            if not x: continue
            free=x[1]; out.append((idea,name,day,c['setup'],side,i+1,x[1],x[0],x[3],x[2],c['mins'],c['K']))
pd.DataFrame(out,columns='idea setting day setup side i j cost peak why mins K'.split()).to_csv('prun.csv',index=False); print(len(P),miss)
