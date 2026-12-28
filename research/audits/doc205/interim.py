"""Snapshot partial booked trades for interruption analysis only. Never published as complete results."""
import csv,json,shutil,sys
from collections import Counter,defaultdict
import report205 as rpt
from report205 import B,ORDER,read
import evidence as e
def run():
    state=read(B/'status.json')
    active=[(d,r)for pid,d,r in state['running'].values()]
    if not active:active=list(state['failed'].items())
    label='interim'
    if len(sys.argv)>1:
        assert sys.argv[1].isalnum()
        label+='_'+sys.argv[1]
    root=B/label;root.mkdir(exist_ok=False)
    (root/'status_at_ac_hold.json').write_text(json.dumps(state),encoding='utf8')
    cov=[];alltr=[];records=[];view=[];analysis=[]
    for d,rid in sorted(active):
        src=B/'sessions'/rid;p=root/'sessions'/rid;p.mkdir(exist_ok=True,parents=True)
        if not all((src/n).is_file()for n in ('pulse.json','started.json','observations.json','booked.json')):continue
        for name in ('pulse.json','started.json','observations.json','booked.json'):
            shutil.copyfile(src/name,p/('accounts.json'if name=='booked.json'else name))
        a=read(p/'accounts.json');h=read(p/'pulse.json')
        checks={}
        for k in ORDER:
            u=a[k];n=len(u['trades'])
            assert h['closed'][k]==n,(d,k,'checkpoint mismatch')
            info=dict(count=n,net=round(u['capital']-100000,2),open=u['pos'])
            one=rpt.one(d,k,u,info)
            alltr.extend(dict(t,asOf=h['market'],partial=True)for t in one['events'])
            checks[k]=one
            records.append(dict(day=d,asOf=h['market'],account=k,net=one['profit'],trades=n,wins=one['wins'],
                     valid=not any(t['unpriced']for t in one['events']),
                     losses=one['losses'],fees=one['fees'],swept=one['swept'],ltpLegs=one['ltpLegs'],partial=True))
        rpt.identical(checks['conductor'],checks['control'])
        row=dict(day=d,marketPulse=h['market'],steps=h['steps'],packets=h['packets'],classification='partial booked only')
        for k in ORDER:
            for key in ('profit','trades','losses','fees'):row[k+'_'+key]=checks[k][key]
        view.append(row)
        cov.append(dict(day=d,run=rid,whole=False,knownDefect=(d=='2026-10-19'),verified='True'))
    # Reuse trade/slot integrity checks on the snapshots, writing to a distinct folder only.
    rpt.B=root;e.B=root
    e.rows=lambda name:cov if name=='coverage'else alltr
    e.run()
    for k,rows in [('partial_daywise',view),('partial_accounts',records),('partial_fills',alltr)]:
        rpt.write(k,rows,'day')
    print(len(view),'partial dates,',len(alltr),'closed positions')
    for k in ORDER[:9]:
        paid=[v for v in records if v['account']==k and v['valid']]
        print(k,round(sum(v['net']for v in paid),2),sum(v['trades']for v in paid),sum(v['losses']for v in paid),sum(v['swept']for v in paid))
if __name__=='__main__':run()
