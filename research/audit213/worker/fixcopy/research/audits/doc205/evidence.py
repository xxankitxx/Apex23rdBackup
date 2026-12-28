"""Reconcile every declined and displaced opportunity from private engine observations."""
import csv,datetime,collections,os,hashlib
from report205 import B,read,write,money,PAIR,SUMMIT,ORDER
def rows(name):
    with open(B/'tables'/('results_'+name+'.csv'),encoding='utf-8-sig')as f:return list(csv.DictReader(f))
def ist(t):
    return datetime.datetime.fromtimestamp(float(t),datetime.timezone(datetime.timedelta(hours=5,minutes=30))).strftime('%H:%M:%S.%f')[:-5] if t else ''
def ident(name,src,key,t):
    return name,src,key,round(float(t),4)
def run():
    opp=[];orders=[];checks=[];ent=[];st=[];flow=[];scores=[];denied=[];refs=[]
    final={x['day']:x for x in rows('coverage') if x['verified']=='True'}
    for d,v in sorted(final.items()):
        folder=B/'sessions'/v['run'];acc=read(folder/'accounts.json');doc=read(folder/'observations.json')
        start=read(folder/'started.json')
        for tag,m in acc.items():
            for t in m['trades']:
                assert t['t_out']>=t['t_in']>=(t.get('trigger_t')or t['t_in'])
        stamp=dict(day=d,whole=v['whole'],defect=v['knownDefect'])
        trigger_map={}
        for tag,b in acc.items():
            cash=100000.
            for n,t in enumerate(b['trades']):
                key=ident(tag,t['src'],t['key'],t.get('trigger_t')or t['t_in'])
                assert key not in trigger_map,(d,key)
                trigger_map[key]=(t,n,cash)
                cash=t['capital_after']
        alts=collections.defaultdict(list)
        for alt in doc['alternatives']:
            for tag,src,key,tt in alt['owners']:
                ky=ident(tag,src,key,tt)
                # A pending owner may have lapsed without buying. Do not assign it a P&L.
                original=trigger_map.get(ky)
                if not original:continue
                trade,i,cash=original
                if alt['trigger']>=trade['t_out']:continue
                assert alt['trigger']>=tt and abs(alt['before']-cash)<.011,(d,ky,cash,alt['before'])
                ready=alt['status']=='closed'
                if ready:
                    assert alt['trigger']<=alt['altEntry']<=alt['altExit'] and alt['altQty']%65==0
                rec=dict(**stamp,account=tag,id=i,book=src,start=trade['time_in'],end=trade['time_out'],
                         net=trade['net_rs'],key=key,before=cash,blockedAt=ist(alt['trigger']),
                         rival=alt['book'],rivalKey=alt['key'],inPair=alt['book']in ('spot_orb45','apex_edge'),
                         state=alt['status'],rivalEntry=ist(alt.get('altEntry')),rivalExit=ist(alt.get('altExit')),
                         rivalNet=alt.get('altNet'),rivalQty=alt.get('altQty'),rivalBasis=alt.get('altBasis'),
                         rivalMinusHeld=money(alt['altNet']-trade['net_rs'])if ready else None,
                         pendingAtSignal=alt['trigger']<trade['t_in'],extends=alt.get('altExit',0)>trade['t_out']if ready else None,
                         trigger=alt['trigger'])
                alts[ky].append(rec);opp.append(rec)
        for ky,(t,i,cash)in trigger_map.items():
            tag,src,key,tt=ky
            rivals=sorted(alts.get(ky,[]),key=lambda r:r['trigger'])
            valid=[x for x in rivals if x['state']=='closed']
            info=dict(**stamp,account=tag,id=i,book=src,key=key,trigger=ist(tt),start=t['time_in'],end=t['time_out'],
                    before=cash,qty=t['qty'],net=t['net_rs'],status='unpriced' if t.get('unpriced')else 'closed',
                    rivalSignals=len(rivals),rivalClosed=len(valid))
            for pool,prefix in (([r for r in valid if r['inPair']],'firstPair'),(valid,'firstFour')):
                first=pool[0]if pool else {}
                for col in ('rival','rivalNet','rivalMinusHeld','blockedAt','extends','rivalBasis'):
                    info[prefix+'_'+col]=first.get(col)
            orders.append(info)
        for x in doc['entries']:
            ref=trigger_map.get(ident(PAIR,x['book'],x['key'],x['clock']))
            baseline=ref[0]if ref else {}
            r=dict(**stamp,at=ist(x['clock']),**x,pairedNet=baseline.get('net_rs'),pairExit=baseline.get('time_out'))
            ent.append(r)
            if x['decision']!='eligible':denied.append(r)
        for x in doc['exits']:
            tag=x['account']
            if x.get('executed'):
                hits=[t for t in acc[tag]['trades']if t['t_in']==x['entry']and t['key']==x['key']]
                assert len(hits)==1 and hits[0]['reason']==x['executed'] and x['clock']==hits[0]['t_out']
                assert x['clock']>x['trigger_t']and x['clock']-x['trigger_t']<=5
                assert hits[0]['fill_out']=='sweep' and abs(hits[0]['fill_exit']-x['bid'])<.011,(d,tag,x,hits[0]['fill_out'])
            st.append(dict(**stamp,at=ist(x['clock']),**x))
        for x in doc['events']:
            flow.append(dict(**stamp,at=ist(x['clock']),**x))
        checks.append(dict(**stamp,signals=len(doc['signals']),alternatives=len(doc['alternatives']),ties=sum(1 for r in doc['events']if r['event']=='tie' and r['tag']=='slot'),**doc['samples']))
        for tag in ('room','regime','combined','combined_plus'):
            seen=[x for x in doc['entries']if x['account']==tag]
            scores.append(dict(**stamp,account=tag,eligibleChecks=len(seen),estimable=sum(x['edge']is not None for x in seen),
                            unknown=sum(x['reason_b'].startswith('unavailable')for x in seen),rejected=sum(x['decision']!='eligible'for x in seen),
                            wouldDeclineB=sum(bool(x['veto_b'])for x in seen),wouldDeclineC=sum(bool(x['veto_c'])for x in seen)))
    assert len(orders)==len(rows('fills'))
    for label,rs in [('slots',orders),('alternatives',opp),('reasons',ent),('refusals',denied),('states',st),('trigger_events',flow),('activity',checks),('model_coverage',scores)]:
        write(label,rs,'day')
    print('Trades',len(orders),'alternatives',len(opp),'entries',len(ent),'refusals',len(denied),'state rows',len(st),'exits',sum(bool(x.get('executed'))for x in st))

if __name__=='__main__':run()
