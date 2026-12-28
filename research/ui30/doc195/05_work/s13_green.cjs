'use strict';
// When does the card stand green while selling everything would lose, and the other way round? Three lines compared on the same seconds.
const fs=require('fs'),src=fs.readFileSync(__dirname+'/s11_page.cjs','utf8').split("const both=")[0].replace("const out=[];","const out=[],ALL=[];").replace(/for\(const t of eight\)\{/,"for(const t of eight){")+
`const even=(hb.debit+R.fees(t.qty,0,false,SL))/(t.qty*(1-1.18*.0003563-.0015));
 for(const x of L){const p=last.get(Math.floor(x.at))||last.get(Math.floor(x.at)+1);if(x.said==null||!p)continue;ALL.push({t:t.time_in,at:x.at-t.t_in,px:p[1],bid:p[2],bidq:p[3],paid:t.fill_entry,even,qty:t.qty,said:x.said,now:x.now,sale:(x.said+hb.debit),cost:x.cost});}
}
return ALL;`;
const A=new Function('require','__dirname','console',src.replace("'use strict';",''))(require,__dirname,console);
const cnt=(f)=>A.filter(f).length,pc=(a,b)=>a+' of '+b+' ('+(100*a/b).toFixed(1)+' %)';
console.log('seconds with a full-quantity sale figure',A.length,' a sale would gain',cnt(x=>x.said>0),' lose',cnt(x=>x.said<0));
const rules={'bar on the card, last price at or over PAID':x=>x.px>=x.paid,'PROFIT NOW over zero':x=>x.now>0,'last price at or over EVEN':x=>x.px>=x.even,'whole-quantity sale over zero':x=>x.said>0};
for(const [k,f] of Object.entries(rules))console.log(k.padEnd(46),'green',cnt(f),'| green but a sale loses',pc(cnt(x=>f(x)&&x.said<0),cnt(f)),'| red but a sale gains',pc(cnt(x=>!f(x)&&x.said>0),cnt(x=>!f(x))));
const near=x=>Math.abs(x.said)<=1000;console.log('seconds within Rs 1,000 of break-even',cnt(near));
for(const [k,f] of Object.entries(rules))console.log('   near break-even: '+k.padEnd(46),'wrong colour',pc(cnt(x=>near(x)&&f(x)!==(x.said>0)),cnt(near)));
const g=A.map(x=>x.now-x.said).sort((a,b)=>a-b),q=p=>Math.round(g[Math.floor(p*(g.length-1))]);console.log('PROFIT NOW minus what a sale would bring: usual',q(.5),'nine in ten',q(.05),'to',q(.95),'| too high in',pc(g.filter(x=>x>0).length,g.length));
const by={};for(const x of A){(by[x.t]??=[]).push(x);}for(const [k,v] of Object.entries(by))console.log(k,'green on the bar but a sale loses',v.filter(x=>x.px>=x.paid&&x.said<0).length,'s; longest run',(()=>{let m=0,c=0,p=null;for(const x of v){if(x.px>=x.paid&&x.said<0){c=p!=null&&x.at-p<3?c+1:1;m=Math.max(m,c);p=x.at;}else{c=0;p=null;}}return m;})());
