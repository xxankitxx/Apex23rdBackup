// K3: spells in which fewer answers were counted than the calculator counts, holding a trade: how long, what the total and the word did
import {load,hh} from './q.mjs';
for(const f of process.argv.slice(2)){const {Q}=load(f);let run=null;const runs=[];
  for(const q of Q){const h=q.near.at(-1),n=+/^(\d+) of/.exec(q.p['c.count']||'')?.[1],m=h?.f.answered;if(q.x.t?.status==='held'&&h?.status==='held'&&n<m){run??={from:q.T,n,m,tot:[],calc:[],word:new Set(),cw:new Set(),wait:[]};run.to=q.T;run.tot.push(q.p['c.total']);run.calc.push(h.f.printed);run.word.add(q.p['c.wtext']);run.cw.add(h.f.word);run.st=q.p['h.stale'];}else if(run){runs.push(run);run=null;}}
  console.log('\n'+f,runs.length,'spells');for(const r of runs)console.log('  ',hh(r.from/1000),((r.to-r.from)/1000+1).toFixed(1)+' s',r.n+' of 9 instead of '+r.m,'| page',[...new Set(r.tot)].join(' '),'| right',[...new Set(r.calc)].join(' '),'| word',[...r.word].join('/'),'right',[...r.cw].join('/'));}
