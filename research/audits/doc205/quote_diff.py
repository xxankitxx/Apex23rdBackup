"""Accounting cross-check on the original native account orders. Each difference stays visible."""
import csv,collections,sys
from shadow_orders import B,load_day,sources
from shadow_report import rows
from report205 import write, money
def run():
    partial='--partial'in sys.argv
    kind='preview_'if partial else ''
    control={}
    with (B/'tables/results_native_fills.csv').open(encoding='utf-8-sig')as f:
        for t in csv.DictReader(f):
            if t['basis']=='account_after_fees':control[t['day'],t['book'],int(t['id'])]=t
    times=collections.Counter()
    out=[];summ=[]
    paths=collections.defaultdict(list)
    for r in rows('shadow_'+kind+'coverage'):
        if r['basis']=='account':paths[r['day']].append(r)
    for d,rs in paths.items():
        study=load_day(d)
        for item in rs:
            name=item['book'];base=study['books'][name]['rules']['base']
            legs={v[0]:v for v in base['legs']};matches=0;old=0;repl=0
            for i in range(int(item['original'])):
                original=control[d,name,i]
                v=legs.get(i);old+=float(original['net'])
                same=bool(v and int(original['qty'])==v[6] and abs(float(original['paid'])-v[7])<1e-6 and
                          abs(float(original['sold'])-v[8])<1e-6 and abs(float(original['net'])-v[1])<.005)
                repl+=v[1] if v else 0.
                if same:matches+=1
                if same and v[4]==original['priceBasis']:continue
                cause='price basis only'if same else 'cannot fund'if not v else 'quantity' if int(original['qty'])!=v[6] else 'entry price' if abs(float(original['paid'])-v[7])>=1e-6 else 'sale price' if abs(float(original['sold'])-v[8])>=1e-6 else 'rounded net'
                for k in (('all',cause),('control' if item['book'] in ('trial_summit','conductor') else 'other',cause)):times[k]+=1
                out.append(dict(day=d,book=name,id=i,source=original['source'],at=original['start'],key=original['key'],category=cause,
                        engineBasis=original['priceBasis'],modelBasis=v[4]if v else '',engineBuy=original['paid'],modelBuy=v[7]if v else None,
                        engineSell=original['sold'],modelSell=v[8]if v else None,engineQty=original['qty'],modelQty=v[6]if v else None,
                        engineNet=original['net'],modelNet=v[1]if v else None,delta=money((v[1] if v else 0.)-float(original['net']))))
            assert matches==base['matched'] and money(repl)==base['net']
            summ.append(dict(day=d,book=name,orders=int(item['original']),matches=matches,engine=money(old),model=money(repl),delta=money(repl-old)))
    write('shadow_'+kind+'checks',summ,'day book')
    write('shadow_'+kind+'differences',out,'day book')
    print(len(summ),'ledgers,',sum(v['matches'] for v in summ),'matched of',sum(v['orders'] for v in summ),times)
    print('Pair and Summit net gap',[(k,money(sum(v['delta']for v in summ if v['book']==k)))for k in ('conductor','trial_summit')])
if __name__=='__main__':run()
