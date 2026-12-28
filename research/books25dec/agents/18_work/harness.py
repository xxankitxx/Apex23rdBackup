# Q5: drives the REAL account classes on made-up books. Nothing is written outside a temp folder.
import os,sys,tempfile,datetime,numpy as np
os.environ['APEX_PORT']='9880'; sys.dont_write_bytecode=True; sys.path.insert(0,'D:/ApexOptions')
from apex import config
from apex.engine import conductor as K, paper
tmp=tempfile.mkdtemp(); DAY='2026-12-28'; IST=config.IST
T0=datetime.datetime(2026,12,28,11,0,tzinfo=IST).timestamp()
KC='NIFTY|OPT|2026-12-29|25500|CE'; KP='NIFTY|OPT|2026-12-29|25500|PE'
def quote(key,i,ltp,now,sz=5000,age=.1):
    return dict(key=key,id=i,strike=25500.,rr=key[-2:],expiry='2026-12-29',ltp=ltp,bid=ltp-.1,ask=ltp+.1,age=age,ltt=now,delta=.5,iv=12.)
def ctx(now,pc=100.,pp=100.,sz=5000,black=False,**kw):
    q=[quote(KC,0,pc,now),quote(KP,1,pp,now)]
    snap={'bpx':np.array([[o['bid']-.05*j for j in range(5)] for o in q]),'bq':np.full((2,5),float(sz)),'apx':np.array([[o['ask']+.05*j for j in range(5)] for o in q]),'aq':np.full((2,5),float(sz)),
          'bqty':np.full(2,float(sz)),'aqty':np.full(2,float(sz)),'depth_ns':np.full(2,int((now-.05)*1e9)),'recv_ns':np.full(2,int((now-.05)*1e9)),'open':np.zeros(2)}
    return dict(now_s=now,now_dt=datetime.datetime.fromtimestamp(now,IST),fut=25500.,spot=25500.,by_key={o['key']:o for o in q},entry_snap=snap,blackout={'on':black},advisors={},**kw)
def mk(name='conductor',pol='pair'):
    B={n:paper.Book(n,config.VARIANTS[n],DAY) for n in('apex_edge','spot_orb45','ts_c20_9y','noise_brk')}
    cb=paper.Book(name,config.VARIANTS[name],DAY); B[name]=cb
    return B,cb,K.PairConductor(DAY,list(B),pol,name,log_dir=tmp)
def fire(b,key,t): b.ctl['pending_entry']=dict(t=t,time='x',key=key,id=0,why='test',weather_trig=None,trigger_ltp=100.)
def fill(b,c,key,trig):
    b.ctl.pop('pending_entry',None); o=c['by_key'][key]
    b.pos=dict(key=key,id=o['id'],strike=25500.,rr=key[-2:],expiry='2026-12-29',lots=15,qty=975,entry=o['ltp'],t_in=c['now_s'],time_in='x',trigger_t=trig,dir=1,fut_in=25500.,best=25500.,best_prem=o['ltp'],peak_pts=0.,why='test',trail=False)
def say(n,cb,co): print(f'  -> {n}: holds',cb.pos and (cb.pos['src'],cb.pos['key'][-2:],cb.pos['qty'],cb.pos.get('fill_in')),'closed',[(t['src'],t['reason'][:45],t.get('fill_out'),t.get('fill_exit')) for t in cb.trades],'| says:',co.reason)
E_,O_='apex_edge','spot_orb45'
print('1. first order lapses while the second book fired 0.3 s later and fills')
B,cb,co=mk(); fire(B[E_],KC,T0); co.step(cb,B,ctx(T0)); fire(B[O_],KP,T0+.3); co.step(cb,B,ctx(T0+.3)); B[E_].ctl.pop('pending_entry'); B[E_].blocked='entry lapsed: no print'
c=ctx(T0+.8); fill(B[O_],c,KP,T0+.3); co.step(cb,B,c); say('after lapse',cb,co); co.step(cb,B,ctx(T0+2)); say('later',cb,co)
print('2. both fire on the same step; first lapses; second fills')
B,cb,co=mk(); fire(B[E_],KC,T0); fire(B[O_],KP,T0); co.step(cb,B,ctx(T0)); print('   owner',cb.ctl['owner']['book']); c=ctx(T0+.6); fill(B[O_],c,KP,T0); co.step(cb,B,c); B[E_].ctl.pop('pending_entry'); B[E_].blocked='entry lapsed: no print'; co.step(cb,B,ctx(T0+3.1)); say('after lapse',cb,co)
print('3. range book sells and fires the other side on the same step')
B,cb,co=mk(); fire(B[O_],KC,T0); co.step(cb,B,ctx(T0)); c=ctx(T0+.5); fill(B[O_],c,KC,T0); co.step(cb,B,c); say('bought',cb,co)
c=ctx(T0+900,pc=90.); paper.close_trade(B[O_],c,90.,'STOP',c['by_key'][KC]); fire(B[O_],KP,T0+900); co.step(cb,B,c); c=ctx(T0+900.6); fill(B[O_],c,KP,T0+900); co.step(cb,B,c); say('after',cb,co)
print('   journal has the lost signal:',any('PE' in l for l in open(os.path.join(tmp,f'conductor_{DAY}.jsonl')).read().splitlines()[-3:]))
print('4. restart while holding (save and read back), then the source sells')
B,cb,co=mk(); fire(B[E_],KC,T0); co.step(cb,B,ctx(T0)); c=ctx(T0+.5); fill(B[E_],c,KC,T0); co.step(cb,B,c)
import json; B2={n:paper.Book.from_json(json.loads(json.dumps(b.to_json(),default=float))) for n,b in B.items()}; cb=B2['conductor']; co=K.PairConductor(DAY,list(B2),'pair','conductor',log_dir=tmp)
co.step(cb,B2,ctx(T0+300)); say('after restart',cb,co); c=ctx(T0+310,pc=120.); paper.close_trade(B2[E_],c,120.,'TARGET',c['by_key'][KC]); co.step(cb,B2,c); say('source sold',cb,co)
print('5. restart while the order waits; the source order is not saved')
B,cb,co=mk(); fire(B[O_],KC,T0); B[O_].ctl['orb_done']=[1]; co.step(cb,B,ctx(T0)); B2={n:paper.Book.from_json(json.loads(json.dumps(b.to_json(),default=float))) for n,b in B.items()}; cb=B2['conductor']; co=K.PairConductor(DAY,list(B2),'pair','conductor',log_dir=tmp); co.step(cb,B2,ctx(T0+60)); say('after restart',cb,co); print('   range book has used up',B2[O_].ctl.get('orb_done'))
print('6. order larger than the five visible levels (10 a level)')
B,cb,co=mk(); fire(B[E_],KC,T0); co.step(cb,B,ctx(T0,sz=10)); c=ctx(T0+.5,sz=10); fill(B[E_],c,KC,T0); co.step(cb,B,c); say('bought',cb,co); c=ctx(T0+60,pc=80.,sz=10); paper.close_trade(B[E_],c,80.,'STOP',c['by_key'][KC]); co.step(cb,B,c); say('sold',cb,co)
print('7. profit-floor account, thin book: best was +12 %, now -5 %')
for sz in(5000,10):
    B,cb,co=mk('conductor_pf','pf'); fire(B[E_],KC,T0); co.step(cb,B,ctx(T0)); c=ctx(T0+.5); fill(B[E_],c,KC,T0); co.step(cb,B,c); B[E_].pos['best_prem']=112.; co.step(cb,B,ctx(T0+60,pc=112.,sz=sz)); co.step(cb,B,ctx(T0+90,pc=95.,sz=sz)); say(f'size {sz} a level',cb,co)
print('8. futures and Nifty both missing for a moment while holding')
B,cb,co=mk(); fire(B[E_],KC,T0); co.step(cb,B,ctx(T0)); c=ctx(T0+.5); fill(B[E_],c,KC,T0); co.step(cb,B,c); co.step(cb,B,ctx(T0+30,black=True,risk_only=True)); say('account',cb,co); print('   source still holds',bool(B[E_].pos))
