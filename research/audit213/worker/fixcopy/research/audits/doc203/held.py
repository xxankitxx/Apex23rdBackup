"""Use the independent post-step observations of closed accounts. No trade or exit decisions."""
from current import *
from integrity import readcsv
def bid_without_top_size(t,opened,n,obs):
    if not obs:return None
    bid,ask,ltp,age,delta,theta,iv,gamma,stamp,bpx,bq,apx,aq=obs
    if not bid or not ask or not 0<bid<=ask or age is None or not 0<=age<=5:return None
    if t-age<opened or not ns(opened)<=stamp<=ns(t) or ns(t)-stamp>5e9:return None
    if not bpx or bpx[0] is None or abs(bpx[0]-bid)>.011:return None
    got=0;value=0;prev=None
    for px,count in list(zip(bpx,bq))[:5]:
        if not px or px<=0 or not count or count<=0 or int(count)!=count or prev is not None and px>=prev:return None
        take=min(count,n-got);got+=take;value+=take*px;prev=px
        if got==n:return value/n
    return None
def analyze(d,r,entries):
    paths=defaultdict(list);miss=Counter()
    with (r/'observations.jsonl').open('rb')as f:
        for line in f:
            if not line.endswith(b'\n'):break
            try:t,spot,future,regime,active,quotes,black=orjson.loads(line)
            except orjson.JSONDecodeError:
                t,spot,future,regime,active,quotes,black=json.loads(line)
            for k,(key,start,src)in active.items():
                tag=(k,key,float(start))
                a=entries.get(tag)
                if not a or float(a['tOut'])<=t or t<start:continue
                px=float(a['buy']);n=int(a['qty'])
                exit_px=bid_without_top_size(t,start,n,quotes.get(key)) if not black else None
                if not exit_px:
                    miss[tag]+=1;continue
                gross=net(n,px,exit_px,d);pct=100*gross/(px*n)
                paths[tag].append((t-start,pct,spot,future,exit_px))
    for tag,x in entries.items():
        seq=paths[tag];hold=float(x['hold'])
        high=max(seq,key=lambda z:z[1])if seq else None
        low=min(seq,key=lambda z:z[1])if seq else None
        out={k:x[k]for k in ['day','account','id','book','key','regime','start','end','hold','basis','net','returnPct','reason']}
        value=float(out['returnPct'])
        out.update(diagnostic='post-entry 5-level depth; separate top size unavailable',samples=len(seq),rejected=miss[tag],
            adequate=bool(seq and len(seq)>=.8*max(hold,1)),firstPositive=next((round(z[0],2)for z in seq if z[1]>0),None),
            highPct=round(high[1],3)if high else None,lowPct=round(low[1],3)if low else None,
            peakSec=round(high[0],2)if high else None,highSpot=high[2]if high else None,highFut=high[3]if high else None,
            dropFromObservedPeakPct=max(0,round(high[1]-value,3))if high else None)
        for s in (60,300,600,900):
            hit=next((z for z in reversed(seq)if s-1<z[0]<=s),None)
            out['netPct'+str(s)]=round(hit[1],3) if hit else None
        yield out
def main():
    psutil.Process().nice(psutil.BELOW_NORMAL_PRIORITY_CLASS)
    interim='--interim' in sys.argv
    rows=[];fills=readcsv('current_fills')
    for m in readcsv('current_inputs'):
        if m['verified']!='True' and not interim:continue
        d=m['day'];run=B/'sessions'/m['run'];items=[x for x in fills if x['day']==d]
        lookup={(x['account'],x['key'],float(x['entry'])):x for x in items}
        assert len(lookup)==len(items)
        rows.extend(dict(x,dayVerified=m['verified'],asOf=m['marketAsOf']) for x in analyze(d,run,lookup))
    table('interim_held' if interim else 'current_held',rows)
    print(len(rows),'closed trades;',sum(r['adequate']for r in rows),'with 80% diagnostic coverage')
if __name__=='__main__':main()
