import json,csv,sys,collections,math
sys.stdout.reconfigure(encoding='utf8')
R='D:/ApexOptions/'
# Section 1: one light pass per day
allrec=0
for day in ('2026-12-23','2026-12-24'):
    n=0;g=collections.OrderedDict();bad=0;miss=0;haltflat=0;haltnoguard=0;build=0;ung=0;maxerr=0
    prev=None;chg=collections.Counter();run={};best=collections.Counter()
    graded_nosale=graded_unknown=graded_short=0;peer=collections.Counter();pend=0
    for l in open(R+f'data/evidence/{day}.jsonl',encoding='utf8'):
        r=json.loads(l);n+=1
        held=r['trade'] is not None
        rd=r['reading'];det=r['detail']
        if held and not r['contract'][2]: miss+=1;prev=None;continue
        k='held' if held else 'flat'
        c=g.setdefault(k,collections.Counter());c['rows']+=1
        ok=sum(1 for d in det if d[1] and d[1]>0);c['six']+=ok==6
        num=rd[2] is not None;c['num']+=num;c['mixed']+=num and rd[3]=='Mixed';c['pending']+=bool(rd[5])
        net=sum((d[3] or 0) for d in det);cov=sum(d[0]*(d[1] or 0) for d in det)
        if rd[0] is not None: 
            e=max(abs(net-rd[0]),abs(min(cov,100)-rd[1]));maxerr=max(maxerr,e)
        if k=='flat' and r['halted']:
            haltflat+=1;haltnoguard+=not r.get('guard')
        if k=='flat' and not r['halted'] and not num and any('building' in str(d[4]).lower() and 'queue' in str(d[4]).lower() for d in det): build+=1
        if held:
            he=r.get('heldExit') or {};nosale=he.get('netRs') is None
            v=next((x for x in (r.get('votes') or []) if 'exit_verdict' in x),{}) 
            if num: graded_nosale+=nosale;graded_unknown+=v.get('exit_verdict') in (None,'unknown');graded_short+=v.get('exit_verdict')=='short'
            for q in (r.get('peers') or {}).get('rows',[]): peer[q['state'],q['book'],q['pending']]+=1
        ref=(tuple(r['contract'][:2]),r['worker'],json.dumps(r['trade']))
        a=not r['halted'];
        cur=(r['at'],ref,num,a,k)
        if prev and a and prev[3] and prev[1]==ref and 0<cur[0]-prev[0]<=2:
            chg[k]+=prev[2]!=num
            if not num and not prev[2]: run[k]=run.get(k,0)+cur[0]-prev[0];best[k]=max(best[k],run[k])
            else: run[k]=0
        else: run[k]=0
        prev=cur
    print(day,'records',n,'missqty',miss,{k:dict(v) for k,v in g.items()},'changes',dict(chg),'longest',dict(best),'maxerr',maxerr)
    print('  haltflat',haltflat,'noguard',haltnoguard,'queue-building',build,'graded nosale/unknown/short',graded_nosale,graded_unknown,graded_short,dict(peer))
# ledgers
idx=list(csv.DictReader(open(R+'docs/194_DAILY_EXPORT_INDEX_25DEC.csv',encoding='utf-8-sig')))
f=lambda x:float(x) if x not in('',None) else None
old=[r for r in idx if r['session']<'2026-12-23'];new=[r for r in idx if r['session']>='2026-12-23']
rc=collections.Counter(r['result_class'] for r in old)
print('older',len(old),rc,sum(f(r['recorded_result_rs']) for r in old),'new',[(r['session'],r['book'],round(f(r['recorded_result_rs']),2),f(r['fees_rs'])) for r in new])
L=[r for r in old if r['result_class']=='loss'];W=[r for r in old if r['result_class']=='win']
spr=sum(1 for r in L if (f(r['paid_per_unit'])-f(r['sold_per_unit']))>f(r['entry_ask'])-f(r['entry_bid'])+1e-9)
print('loss > spread',spr,len(L))
for n,S in(('L',L),('W',W)):
    t=[r for r in S if f(r['trigger_ltp'])];print(n,'trig',sum(f(r['paid_per_unit'])>f(r['trigger_ltp'])+1e-9 for r in t),len(t),'adverse',sum((f(r['futures_directional_pts']) or 0)<0 for r in S),
      'peak5,10,20',[sum((f(r['recorded_peak_pct_rule']) or 0)>=q for r in S) for q in(5,10,20)],
      'min usable',sum(f(r['recorded_worst_pct_rule']) is not None for r in S),'neg',sum((f(r['recorded_worst_pct_rule']) or 0)<0 for r in S),'<=-5',sum((f(r['recorded_worst_pct_rule']) or 0)<=-5 for r in S))
# raw ledgers independently
import glob,os
T=wins=loss=fl=tf=gap=st=0;books=set();maxnet=0;files=0
for p in sorted(glob.glob(R+'data/paper/2026-??-??.json')):
    d=json.load(open(p,encoding='utf8'));files+=1
    for b,v in (d.get('books') or d).items():
        if not isinstance(v,dict): continue
        for t in v.get('closed') or v.get('trades') or []:
            T+=1;books.add(b);x=t.get('net_rs') if t.get('true_fill') else t.get('pnl_rs')
            if x is not None: wins+=x>0;loss+=x<0;fl+=x==0
            gap+=bool(t.get('gap'));st+=bool(t.get('stale_exit'))
            if t.get('true_fill'):
                tf+=1;maxnet=max(maxnet,abs((t['fill_exit']-t['fill_entry'])*t['qty']-t['fees_rs']-t['net_rs']))
print('ledgers',files,'rows',T,'books',len(books),wins,loss,fl,'truefill',tf,'gap',gap,'stale',st,'maxneterr',maxnet)
print('exports',len(glob.glob(R+'data/paper/trades_2026-??-??.csv')),'empty',sum(len(open(p,encoding='utf-8-sig').readlines())<2 for p in glob.glob(R+'data/paper/trades_2026-??-??.csv')))
# observer windows
W=list(csv.DictReader(open(R+'docs/194_OBSERVER_WINDOWS_25DEC.csv',encoding='utf-8-sig')))
by=collections.defaultdict(list)
for r in W: by[r['session'],r['open_ist']].append((float(r['observed_s']),float(r['observer_net_rs'])))
for k,v in by.items():
    lo=min(v,key=lambda x:x[1]);hi=max(v,key=lambda x:x[1]);print(k,len(v),'first',v[0],'firstneg',next((x for x in v if x[1]<0),None),'worst',lo,'best',hi,'neg',sum(x[1]<0 for x in v),'gap',round(max(b[0]-a[0] for a,b in zip(v,v[1:])),1),[x for x in v if x[0]<=60][-1])
