"""Attribute every slow matched update, without subtracting collection intervals."""
import json, statistics, collections
from pathlib import Path
base=Path(__file__).resolve().parents[2]/'docs'
names='concurrent swap sustained normal opposite exit8 loadA loadB rich packed packedflat'.split()
def examine(dir):
 out=[]; by=collections.defaultdict(lambda:[0,0]);n=pairs=0
 for name in names:
  data=json.loads((dir/(name+'.json')).read_bytes())
  host=json.loads((dir/('host-'+name+'.json')).read_bytes())['rows']
  for j,run in enumerate(data['runs']):
   hz=run['hz']
   for r in run['rows'][10*hz:]:
    n+=1; pairs+=int(min(r[k]['elapsed'] for k in ('before','after'))>100)
    for bi,b in enumerate(('before','after')):
     a=r[b]
     if a['elapsed']<=100:continue
     by[name][bi]+=1
     t=a['at']+a['pre']/1000
     intervals=[y for y in host if y['start']<t+a['elapsed'] and y['end']>t and y['actual_mhz'] is not None]
     windows=[y['actual_mhz'] for y in intervals]
     k=max(('parse','files','calc','sample','row','snapshot'),key=lambda k:a[k] or 0)
     i=r['i']
     out.append(dict(name=name,trial=j+1,shape=run['spec'],i=i,side=b,first=r['first']==b,phase='flat' if i<40*hz else 'entry' if i==40*hz else 'held' if i<130*hz else 'sale' if i==130*hz else 'after',ms=a['elapsed'],peer=r[('after','before')[bi]]['elapsed'],gc=a['gc'],largest=k,biggestMs=a[k],pre=a['pre'],post=a['post'],mhz=round(statistics.median(windows)) if windows else None,raw=a))
 return dict(n=n,both=pairs,by=by,rows=out)


def distributions(where):
 # Each call gets one vote in the pooled tables. Also retain trial counts
 # because a shared heap couples neighbors. No independent-sample assumption.
 from math import ceil
 buckets=collections.defaultdict(list)
 trials=[]
 for name in names:
  for index,r in enumerate(json.loads((where/(name+'.json')).read_bytes())['runs']):
   hz=r['hz']
   pairs=r['rows'][10*hz:]
   trial=dict(name=name,trial=index+1,spec=r['spec'])
   for k in ('before','after'):
    trial[k]=sum(row[k]['elapsed']>100 for row in pairs)
   trials.append(trial)
   for row in pairs:
    i=row['i']
    stage='pre' if i<40*hz else 'entry' if i==40*hz else 'held' if i<130*hz else 'sale' if i==130*hz else 'post'
    for group in ('all',stage,str(r['width'])+'options',name):
     buckets[group].append(row)
 def summary(rows,side):
  allv=[x[side] for x in rows]
  times=sorted(x['elapsed'] for x in allv)
  overlap=[x['gc'] for x in allv]
  return dict(n=len(rows),median=round(statistics.median(times),4),
       p95=times[ceil(len(times)*.95)-1],p99=times[ceil(len(times)*.99)-1],
       peak=times[-1],over40=sum(x>40 for x in times),
       over100=sum(x>100 for x in times),over200=sum(x>200 for x in times),
       anyGc=sum(x>0 for x in overlap),overlapMs=round(sum(overlap),4),longestOverlap=max(overlap))
 return dict(buckets={key:{k:summary(rows,k) for k in ('before','after')}
                      for key,rows in buckets.items()},trials=trials)

def report(where):
 data=examine(where)
 assert data['n']==14652
 def metrics(side):
  rows=[r for r in data['rows'] if r['side']==side]
  return dict(count=len(rows),gcOverlap=sum(r['gc']>0 for r in rows),
        excessWithinOverlap=sum(r['ms']-r['gc']<=100 for r in rows),
        phase=collections.Counter(r['phase'] for r in rows))
 return dict(before=metrics('before'),after=metrics('after'),**distributions(where),**data)

def main(save=False):
 a,b=[report(base/('evidence'+n)) for n in ['266','267']]
 assert [a['before']['count'],a['after']['count'],a['both']]==[16,11,2]
 assert [a['before']['gcOverlap'],a['after']['gcOverlap']]==[13,11]
 path=base/'evidence267'/'tails.json'
 out=dict(original=a,current=b)
 if save:path.write_bytes((json.dumps(out,indent=1)+'\n').encode())
 else:assert json.loads(path.read_bytes())==out
 for r in (a,b): print(r['n'],r['both'],r['before'],r['after'])

if __name__=='__main__':
 import sys
 main('--save' in sys.argv)
