import fs from 'node:fs';import {nearSignal,expected} from '../../oracle.mjs';
const bad={},ex={},miss=(k,...a)=>{bad[k]=(bad[k]||0)+1;if((ex[k]||=[]).length<3)ex[k].push(a.join(' '));},clock=t=>new Date((t+19800)*1000).toISOString().slice(11,19);let n=0,both=0,none=0,taken=0,alarms=0;const pairs={};
for(const c of JSON.parse(fs.readFileSync('waits_cases.json','utf8'))){n++;const files={pullback:c.pullback,openingRange:c.openingRange},mine=nearSignal(c.spot,c.t,files,c.day,c.day==='2026-12-29');
  for(const src of ['apex_edge','spot_orb45']){const a=c.waits.filter(w=>w.src===src),b=mine.filter(w=>w.src===src),said=c.said.find(s=>s[0]===src);
    const A=a.filter(w=>w.points!==null).map(w=>[w.side,w.points]).sort(),B=b.filter(w=>w.points!==null).map(w=>[w.side,w.points]).sort(),key=src+' engine '+(a[0]?.kind??a[0]?.state)+(A.length?'':' (no points)')+' / calculator '+(b[0]?.kind)+(B.length?'':' (no points)');pairs[key]=(pairs[key]||0)+1;
    if(A.length&&B.length){both++;if(A.length!==B.length||A.some((x,i)=>x[0]!==B[i][0]||Math.abs(x[1]-B[i][1])>.0501))miss(src+' distance',clock(c.t),JSON.stringify(A),JSON.stringify(B),said[2].slice(0,120));}else if(!A.length&&!B.length)none++;else miss(src+(A.length?' only the engine has points':' only the calculator has points'),clock(c.t),JSON.stringify(A),JSON.stringify(B),b[0]?.kind,'|',said[1],said[2].slice(0,150));}
  // the engine's rows as published (voice.waits): the calculator must take them over and raise no alarm
  const s={mode:'live',now:c.day+' '+clock(c.t),published_s:c.t,phase:'CTS',feed:'LIVE',health:{lag_s:.2},w0:'2026-12-29',spot:c.spot,atm:25400,lot_size:65,pos:null,trades:[],heroes:[],voice:{t:c.t,waits:c.waits,buys_until:'14:45'}},e=expected(s,files,null,null),p=expected(s,{},null,null);
  if(e.checks.length){alarms++;if((ex.alarm||=[]).length<4)ex.alarm.push(clock(c.t)+' '+e.checks[0]);}
  const got=p.trade.waits.filter(w=>num(w.points)).map(w=>[w.src,w.side,w.points]).sort(),want=c.waits.filter(w=>num(w.points)).map(w=>[w.src,w.side,w.points]).sort();if(JSON.stringify(got)!==JSON.stringify(want))miss('published distances not taken over',clock(c.t),JSON.stringify(want),JSON.stringify(got));else taken++;
}
function num(x){return typeof x==='number'&&Number.isFinite(x);}
console.log(n,'states; both give a distance',both,'; neither',none,'; published ones taken over',taken,'; false alarms',alarms,'; different',JSON.stringify(bad));for(const k in ex)console.log('  ',k,'\n     '+ex[k].join('\n     '));console.log(pairs);
