"""Row 78: the call's own record also says how many trades of each word lost, their average and the worst one. py -3.13 m2_record.py ROOT"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sub import sub
S = sys.argv[1].rstrip('/') + '/apex/static/'
sub(S + 'insights.js', [
 ("    const cash=['take','cheaper','away'].map(b=>{\n"
  "      const x=Object.values(rows).filter(r=>r.b===b && !r.k && r.v===callVersion);\n"
  "      return x.length && x.every(r=>Number.isFinite(r.m)) ? {take:'TAKE',cheaper:'NO CLEAR LEAD',away:'STAY AWAY'}[b]+' '+rupees(x.reduce((n,r)=>n+r.m,0)) : '';\n"
  "    }).filter(Boolean).join(' · ');\n",
  "    const WORD={take:'TAKE',cheaper:'NO CLEAR LEAD',away:'STAY AWAY'}, paid=['take','cheaper','away'].map(b=>{\n"
  "      const x=Object.values(rows).filter(r=>r.b===b && !r.k && r.v===callVersion);\n"
  "      return [b,x.length && x.every(r=>Number.isFinite(r.m)) ? x.map(r=>r.m) : null];\n"
  "    }).filter(q=>q[1]);\n"
  "    const cash=paid.map(([b,x])=>WORD[b]+' '+rupees(x.reduce((n,m)=>n+m,0))).join(' · ');\n"
  "    // docs/194 row 78: a sum hides its losses. How many trades of each word lost, their average and the worst one.\n"
  "    const lost=paid.map(([b,x])=>[b,x.filter(m=>m<0)]).filter(q=>q[1].length).map(([b,l])=>WORD[b]+' '+l.length+', '+\n"
  "      (l.length>1?'average '+rupees(l.reduce((n,m)=>n+m,0)/l.length)+', worst '+rupees(Math.min(...l)):rupees(l[0]))).join(' · ');\n", 1),
 ("${cash?`<span>after charges · ${cash}</span>`:''}<span class=\"ins-call-today\">today · ${say(today)}</span>`+",
  "${cash?`<span>after charges · ${cash}</span>`:''}${lost?`<span>losing trades · ${lost}</span>`:''}<span class=\"ins-call-today\">today · ${say(today)}</span>`+", 1),
])
print('m2 ok')
