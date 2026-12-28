"""The trade card at minute 3 of each 24 Dec trade: real top three books (closed trades, rule prices), last money map of the day (layout only)."""
import json,sys; sys.path.insert(0,'.')
from apex.engine import tradecard as T; from apex.engine.tradecard import leaders as LD
day='2026-12-24'; J=json.load(open(f'data/paper/{day}.json',encoding='utf-8'))
mm=json.load(open('apex/static/live/money_map.json',encoding='utf-8'))
RD=[json.loads(l) for l in open(f'data/paper/readings_{day}.jsonl',encoding='utf-8')]
def lead(now,side,src):
    rows=[]
    for k,v in J.items():
        if not isinstance(v,dict) or not LD.is_voice(k): continue
        tr=v.get('trades') or []; cl=[t for t in tr if t.get('t_out') and t['t_out']<=now]; op=[t for t in tr if t['t_in']<=now and (not t.get('t_out') or t['t_out']>now)]
        rows.append(dict(key=k,pnl_pct=float(sum(t['ret_pct'] for t in cl)),trades=len(cl),lost=sum(t['ret_pct']<=0 for t in cl),won=sum(t['ret_pct']>0 for t in cl),
          is_account=k in('apex_edge','spot_orb45'),pos=dict(side=op[-1]['rr'],since=op[-1]['time_in'],t_in=op[-1]['t_in']) if op else None))
    return LD.top_books(rows,dict(side=side,book=src))
def card(e,now,held):
    k=e['key'].split('|'); tr=dict(side=k[4],strike=int(k[3]),entry=e['entry'],book=e['book'],key='x',time_in=e['time'],name=e['key'],t_in=e['t'])
    r=min((x for x in RD if x.get('held')),key=lambda x:abs(x['ts']-now)); tk=T.Tracker(day); tk.note(mm)
    return json.loads(json.dumps(T.build(mm,tk,tr,r['held']['win_chance'],r['held']['win_chance'].get('gain_pct'),held,leaders=lead(now,k[4],e['book'])),default=str))
if __name__=='__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    for e in [json.loads(l) for l in open(f'data/paper/conductor_{day}.jsonl',encoding='utf-8') if '"entry"' in l]:
        if e.get('event')!='entry': continue
        c=card(e,e['t']+180,180); L=c['leaders']; print(e['time'],[(b['label'] if 'label' in b else b['name'],b['stance'],b['day_pnl_pct']) for b in L['books']],L.get('own') and (L['own'].get('label'),L['own'].get('rank'),L.get('counted')))
        print('  ready',c.get('ready'),[(d['desk'],[r['verdict'] for r in d['readings']]) for d in c.get('desks',[])],c['headline']['big'])
