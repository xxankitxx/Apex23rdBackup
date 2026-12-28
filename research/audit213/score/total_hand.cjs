'use strict';
// Audit 213 (score): the nine-reading total, worked by hand, on the scorer of 26 Dec 00:34 and the installed one.
const path=require('node:path');
function load(file){ global.window={}; delete require.cache[require.resolve(file)]; require(file); return global.window.ApexEvidence; }
const OLD=load(path.join(__dirname,'base','insight-model.js')), NEW=load('D:/ApexOptions/apex/static/insight-model.js');
const t=1798430000, s0={mode:'live',published_s:t,now:'2026-12-28 09:43:20',w0:'2026-12-29',pos:null,
  forecast:{t:t-1,expiry:'2026-12-29',rows:[{side:'CE',strike:25400,tag:'exe',up:.5,down:.375}]},voice:{t:t-1,now:{side:'PE',score:1}}};
const a={side:'CE',strike:25400,net:31,coverage:100};
const say=(label,s,a,x)=>{for(const [n,E] of [['26 Dec ',OLD],['installed',NEW]]){const c=E.callTotal(s,a,x||{}),p=E.callShares(c);
  console.log(n,label,'| total',c.total==null?null:c.total.toFixed(2),'printed',p.total,'|',c.n,'of',c.of,'|',c.badge,'|',c.rows.filter(r=>r.x!=null).map(r=>r.id+' '+r.x).join(', '));}};
// By hand, flat: evidence 31/100 = +0.31, forecast (0.5-0.375)/0.25 = +0.5, day direction PUT 1 of 4 = -0.25: 100 x 0.56/3 = +18.67, under +20: NO CLEAR LEAD
say('flat, 3 answers        ',s0,a);
// forecast 6 s old (limit 5): left out, 2 answers: TOO FEW ANSWERS
say('flat, forecast 6 s old ',{...s0,forecast:{...s0.forecast,t:t-6}},a);
// six rows under 25 covered: evidence left out
say('flat, 20 points covered',s0,{...a,net:15,coverage:20});
// held: 9 can answer. evidence +0.31, forecast +0.5, day direction -0.25, market push 2 for 1 against of 4 = +0.25: 100 x 0.81/4 = +20.25: HOLD
const held={...s0,pos:{key:'k',t_in:t-60,strike:25400,rr:'CE'},forecast:{t:t-1,expiry:'2026-12-29',rows:[{side:'CE',strike:25400,tag:'held',up:.5,down:.375}]},
  voice:{t:t-1,now:{side:'PE',score:1},hold:{cond:{readings:[{dir:1},{dir:1},{dir:-1},{dir:0}]}}}};
say('held, 4 answers        ',held,a);
console.log('words',JSON.stringify(['take','cheaper','away'].map(b=>[NEW.callState(b==='take'?25:b==='away'?-25:0,3,false).badge,NEW.callState(b==='take'?25:b==='away'?-25:0,3,true).badge])));
