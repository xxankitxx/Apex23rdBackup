"""Private shadow conductors, stepped only AFTER all native books. No live imports of this module."""
import math
from collections import Counter
from apex import config as C
from apex.engine import conductor as con, paper
import entry, exit_rules

# A-D-E use the same independent pair source stream. Plus is a separate frequency test.
VARIANTS={'control':'','premise':'A','room':'B','regime':'C','slot':'D','state':'E',
          'combined':'ABCDE','combined_plus':'ABCDE+'}
SOURCES=tuple(C.PAIR_P4_BOOKS)
def ref(t):
    return (t.get('src'),t['key'],t.get('trigger_t') or t.get('t_in'))

class Quiet(con.PairConductor):
    def _log(self,*a,**k):pass
    def _path(self,*a,**k):pass
    def _standing_reason(self,*a,**k):pass

class Model(Quiet):
    def __init__(self,day,order,tag,suite):
        self.tag=tag
        self.rules=VARIANTS[tag];self.suite=suite
        self.enabled=''.join(v for v in 'AE' if v in self.rules)
        self.captures={};self.obs={};self.last_label=None
        super().__init__(day,order,'pair','test_'+tag)
        if '+' in self.rules:
            self.members.append(dict(self.members[0],book='ts_c20_9y'))
    def _log(self,ctx,event,**kw):
        if event in ('entry','exit','occupied','rule_block','unaffordable','lost_priority','owner','pending','release','adjustment'):
            self.suite.events.append(dict(tag=self.tag,clock=ctx['now_s'],event=event,**kw))
    def _fired(self,books,now):
        fired=super()._fired(books,now)
        # An actual tie, with both estimates present, is the only reason to change ordinary priority.
        if 'D' in self.rules and len(fired)>1:
            a=[pair for pair in fired if pair[0]['book']in C.PAIR_BOOKS]
            scores=[self.suite.score(m['book'],pe,self.cb,self.context)['edge'] for m,pe in a]
            if len(a)>1 and all(v is not None for v in scores):
                self.suite.events.append(dict(tag=self.tag,clock=now,event='tie',scores=scores))
                sorted_fired=[x for _,x in sorted(zip(scores,a),key=lambda z:-z[0])]+[x for x in fired if x[0]['book']not in C.PAIR_BOOKS]
                self.members=[x[0]for x in sorted_fired]+[m for m in self.members if m not in [x[0]for x in sorted_fired]]
                return sorted_fired
        return fired
    def step(self,cb,books,ctx):
        self.cb=cb;self.context=ctx
        saved=self.members
        try:return super().step(cb,books,ctx)
        finally:self.members=saved
    def admit(self,m,pe,cb,books,ctx):
        book=m['book'];flag=None
        if any(x in self.rules for x in 'BCD'):
            s=self.suite.score(book,pe,cb,ctx)
            if 'C' in self.rules and s['veto_c']:flag='C '+s['reason_c']
            if 'B' in self.rules and s['veto_b']:flag=flag or 'B '+s['reason_b']
            if book=='ts_c20_9y':
                reg=ctx.get('regime')or{}
                sign=1 if pe['key'].endswith('|CE')else -1
                if reg.get('state')not in ('BREAKOUT','DIRECTIONAL') or reg.get('dir')!=sign:
                    flag='extra source outside aligned trend'
                elif s['edge'] is None or s['edge']<=0:flag='no positive measured headroom'
                else:flag=flag or con.pair_rest(book,cb.trades)
            self.suite.entries.append(dict(account=self.tag,clock=ctx['now_s'],key=pe['key'],book=book,
                    cash=cb.capital,decision=flag or 'eligible',**s))
        if not flag and self.enabled:
            self.captures[(book,pe['key'],pe['t'])]=exit_rules.initialize(book,pe,ctx)
        return flag
    def _open(self,cb,spos,ctx,own):
        pos=super()._open(cb,spos,ctx,own)
        if pos and self.enabled:
            self.obs=self.captures.pop((own['book'],own['key'],own['t']))
            self.obs['enabled']=self.enabled;self.last_label=None
        return pos
    def _own_exit(self,cb,books,ctx,held_by):
        if not self.enabled:return None
        p=cb.pos
        a=exit_rules.evaluate(self.obs,p,ctx)
        if 'net_pct'in a and not (a.get('exit_a')or a.get('exit_e')):
            self.suite.samples[self.tag]+=1
            if self.last_label!=a['state']:
                self.last_label=a['state']
                self.suite.exits.append(dict(account=self.tag,clock=ctx['now_s'],entry=p['t_in'],key=p['key'],**a))
        msg=a.get('exit_a') or a.get('exit_e')
        if not msg:return None
        o=ctx['by_key'][p['key']]
        assert a['trigger_t']<ctx['now_s'] and a['bid']>0 and not p.get('pending')
        p.update(exit_basis='visible_bid_vwap',exit_trigger_t=a['trigger_t'],exit_trigger_px=a.get('trigger_bid'),
                 exit_fill_delay_s=round(ctx['now_s']-a['trigger_t'],6))
        t=paper.close_trade(cb,ctx,a['bid'],msg,o)
        self.suite.exits.append(dict(account=self.tag,clock=ctx['now_s'],entry=p['t_in'],key=p['key'],executed=msg,**a))
        self._log(ctx,'exit',book=held_by,reason=msg,key=t['key'],net=t['net_rs'])
        return ('exit',t)

class Suite:
    def __init__(self,engine):
        self.day=engine.day;order=list(engine.books)
        self.events=[];self.entries=[];self.exits=[];self.samples=Counter()
        self.last=None;self.cache={};self.signals=[];self.alts=[];self.copies={}
        self.book={k:paper.Book('test_'+k,C.VARIANTS['conductor'],engine.day) for k in VARIANTS}
        self.runners={k:Model(engine.day,order,k,self)for k in VARIANTS}
        self.probe=Quiet(engine.day,order,'p4','test_probe')
        self.lookup={k:engine.books[k]for k in C.live_books(engine.day)}
        self.lookup.update(self.book)
        assert all(k in engine.books for k in SOURCES)
        assert all([x['book']for x in r.members][:2]==list(C.PAIR_BOOKS) for r in self.runners.values())
        self.pending=[];self.active=[];self.seen=set()
    def score(self,k,pe,cb,ctx):
        time=ctx['now_s']
        if self.last!=time:self.cache.clear();self.last=time
        ky=k,pe['key'],cb.capital
        if ky not in self.cache:self.cache[ky]=entry.evaluate(k,pe,cb,ctx)
        return self.cache[ky]
    def step(self,books,ctx):
        # Individual cash ledgers live outside Engine.books, so they cannot vote in the engine.
        now=ctx['now_s']
        fired=self.probe._fired(books,now)
        # Flat pairs have no work on a step without triggers. The native control still steps below.
        for k,r in self.runners.items():
            b=self.book[k]
            if fired or b.pos or b.ctl.get('owner') or k=='control':
                r.step(b,books,ctx)
        if fired and not ((ctx.get('blackout')or{}).get('on') or ctx.get('risk_only')):
            for m,pe in fired:
                book=m['book'];key=pe['key'];at=pe['t']
                if (book,key,at) in self.seen:continue
                self.seen.add((book,key,at))
                self.signals.append(dict(book=book,key=key,trigger=at,state=(ctx.get('regime')or{}).get('state')))
                # D. At the trigger, reserve the same starting cash in an independent one-order
                # probe for each occupied position. Only the source's actual fill can open it.
                owners={}
                for k,b in self.lookup.items():
                    p=b.pos or b.ctl.get('owner')
                    if not p:continue
                    src=p.get('src') or p.get('book')
                    started=p.get('trigger_t')or p.get('t_in')or p.get('t')
                    if book==src or started is None or started>at:continue
                    owners.setdefault(b.capital,[]).append([k,src,p['key'],started])
                for cash,who in owners.items():
                    self.pending.append(dict(book=book,key=key,trigger=at,before=cash,owners=who))
        if self.pending:
            keep=[]
            for z in self.pending:
                src=books[z['book']]
                if (src.ctl.get('pending_entry')or{}).get('t')==z['trigger']:
                    keep.append(z);continue
                sp=src.pos
                if not sp or sp['key']!=z['key']or (sp.get('trigger_t')or sp['t_in'])!=z['trigger']:
                    self.alts.append(dict(z,status='no fill'));continue
                b=paper.Book('test_alt',C.VARIANTS['conductor'],self.day);b.capital=z['before']
                p=self.probe._open(b,sp,ctx,dict(book=z['book']))
                if p:self.active.append((z,b))
                else:self.alts.append(dict(z,status='unaffordable'))
            self.pending=keep
        if self.active:
            still=[]
            for z,b in self.active:
                src=books[z['book']].pos
                if src and src['t_in']==b.pos['t_in'] and src['key']==b.pos['key']:
                    still.append((z,b));continue
                res=self.probe._follow(b,books,ctx)
                if not res:still.append((z,b));continue
                t=res[1]
                self.alts.append(dict(z,status='unpriced' if t.get('adjustment')or t.get('unpriced')else 'closed',
                    altNet=t['net_rs'],altQty=t['qty'],altEntry=t['t_in'],altExit=t['t_out'],
                    altBasis=t['fill_in']+'/'+t['fill_out'],altReason=t['reason']))
            self.active=still
    def report(self):
        return dict(signals=self.signals,entries=self.entries,events=self.events,exits=self.exits,samples=self.samples,
                    alternatives=self.alts+[dict(z,status='open') for z,_ in self.active]+[dict(z,status='pending')for z in self.pending])

