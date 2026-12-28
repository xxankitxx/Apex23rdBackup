# lag_s as the page sees it: last NIFTY 50 packet each second, recv - exchange stamp (from the tapes)
import gzip,json,datetime as D,collections
h=lambda t:D.datetime.fromtimestamp(t).strftime('%H:%M:%S')
P=[]
last=None;sil=[]
for f in ('2026-12-24','2026-12-24.p2'):
    try:
        for l in gzip.open(f'D:/ApexOptions/data/ticks/{f}.jsonl.gz','rt',encoding='utf-8',errors='replace'):
            if l.startswith('{"k":"p"'):
                t=int(l[13:32])/1e9
                if last and t-last>3:sil.append((h(last),round(t-last,1)))
                last=t
                if '"4.1!NIFTY 50"' in l[:60]:
                    try:x=json.loads(l)
                    except Exception:continue
                    v=[y for y in x['d'] if isinstance(y,(int,float)) and y>1.7e9]
                    if v:P.append((t,round(t-v[0],2)))
    except (EOFError,OSError) as e:print(f,'ended',e)
o=D.datetime(2026,12,24,9,15).timestamp();c=D.datetime(2026,12,24,15,30).timestamp()
print('silences >3s on any instrument',sil)
sec={}
for t,g in P:
    if o<=t<c:sec[int(t)]=g
z=collections.defaultdict(list)
for t,g in sec.items():z[h(t)[:4]+'0'].append(g)
print('time    secs  min   p10   med   p90   max | <-1  <-5  >5')
for k in sorted(z):
    v=sorted(z[k]);n=len(v)
    print(k,n,v[0],v[n//10],v[n//2],v[n*9//10],v[-1],'|',sum(x<-1.05 for x in v),sum(x<-5 for x in v),sum(x>5 for x in v))
gap=[(h(a),b-a) for a,b in zip(sorted(sec),sorted(sec)[1:]) if b-a>4];print('index quiet >4s',gap)
hi=[(h(t),g) for t,g in sorted(sec.items()) if g>3];print('lag>3',len(hi),hi[:20])
json.dump(sorted(sec.items()),open('D:/ApexOptions/research/live24dec/agents/04_work/lag_series.json','w'))
