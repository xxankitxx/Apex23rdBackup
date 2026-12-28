"""Personal research report only. Explain changes without attributing later sizing effects to exits."""
from collections import defaultdict
from decimal import Decimal
from evidence import rows
from report205 import write, PRIMARY, PAIR, SUMMIT

def currency(v):
    return Decimal(str(v or 0)).quantize(Decimal('.01'))

def run():
    daily={(r['day'],r['account']):r for r in rows('daily')}
    baseline=defaultdict(dict)
    legs=('qty','buy','buyFee')
    for t in rows('fills'):
        key=(t['book'],t['key'],t['entry'])
        book=baseline[t['day'],t['account']]
        assert key not in book
        book[key]=t
    refusals={(x['day'],x['account'],x['book'],x['key'],x['clock']):x['decision'] for x in rows('refusals')}
    events=[];profits=[];ledger=[];summary=defaultdict(list)
    for day in rows('daywise'):
        d=day['day']
        rec=dict(day=d,state=day['state'],balanced=day['balanced'],whole=day['whole'],knownDefect=day['knownDefect'])
        for account in PRIMARY+('combined_plus',):
            x=daily.get((d,account))
            if not x or x['valid']!='True':
                rec[account+'_excluded']=x['exclusion'] if x else day['state']
                continue
            trades=baseline[d,account]
            net=[currency(r['net']) for r in trades.values()]
            pos=sum(v for v in net if v>0)
            neg=sum(v for v in net if v<0)
            assert pos+neg==currency(x['profit']) and len(net)==int(x['trades'])
            cash=currency(0);peak=cash;dd=cash
            for amount in net:
                cash+=amount;peak=max(peak,cash);dd=min(dd,cash-peak)
            for k in ('profit','trades','wins','losses','fees','runners20','deltaPair','deltaSummit'):
                rec[account+'_'+k]=x[k]
            profits.append(dict(day=d,account=account,balanced=day['balanced'],whole=day['whole'],positiveNet=pos,negativeNet=neg,
                worstTrade=min(net) if net else None,bestTrade=max(net) if net else None,bookedDrawdown=dd,
                surrenderedFromPositivePeak=currency(peak-max(0,cash)),peakBooked=peak,peakToClose=peak-cash,net=cash,
                fees=x['fees'],trades=len(net),wins=x['wins'],losses=x['losses']))
            if account in (PAIR,SUMMIT) or not x['deltaPair']:continue
            a=baseline[d,PAIR];check=currency(0)
            for key in sorted(a.keys()|trades.keys(),key=lambda k:float(k[2])):
                old=a.get(key,{});new=trades.get(key,{})
                diff=currency(new.get('net'))-currency(old.get('net'))
                check+=diff
                decline=refusals.get((d,account,key[0],key[1],old.get('trigger')))
                if not old:kind='new entry'
                elif not new:kind='explicit refusal' if decline else 'absent from variant'
                elif any(Decimal(old[k])!=Decimal(new[k]) for k in legs):kind='changed exposure'
                elif Decimal(new['tOut'])<Decimal(old['tOut']):kind='earlier exit'
                elif Decimal(new['tOut'])>Decimal(old['tOut']):kind='later exit'
                elif diff:kind='different proceeds'
                else:kind='same net'
                record=dict(day=d,whole=day['whole'],balanced=day['balanced'],account=account,kind=kind,
                    trigger=(old or new)['trigger'],book=key[0],key=key[1],regime=(old or new)['regime'],start=(old or new)['start'],
                    policyRefusal=decline,delta=diff)
                for prefix,trade in (('pair',old),('policy',new)):
                    for field in ('qty','end','net','buy','sell','reason','fees','runner20','basis'):
                        record[prefix+'_'+field]=trade.get(field)
                events.append(record)
                if day['balanced']=='True':summary[account,kind].append(record)
            assert check==currency(x['deltaPair']), (account,d)
        ledger.append(rec)
    effects=[]
    for (account,kind),items in sorted(summary.items()):
        net=[r['delta'] for r in items]
        effects.append(dict(account=account,kind=kind,count=len(items),helped=sum(x>0 for x in net),
             hurt=sum(x<0 for x in net),help=sum(x for x in net if x>0),cost=sum(x for x in net if x<0),
             net=sum(net),lost20=sum(t['pair_runner20']=='True' and t['policy_runner20']!='True' for t in items),
             gained20=sum(t['pair_runner20']!='True' and t['policy_runner20']=='True' for t in items)))
    write('by_date',ledger,'day state balanced whole knownDefect')
    write('gains_losses',profits,'day account balanced whole')
    write('order_changes',events,'day account balanced kind')
    write('effects',effects,'account kind count net')
    print(len(ledger),'calendar rows,',len(profits),'priced daily summaries,',len(events),'order comparisons')
if __name__=='__main__':run()
