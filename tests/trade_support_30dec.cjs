// 30 Dec: what the live card says about Side watch and pin risk, and the Side watch drawing. Run: node tests/trade_support_30dec.cjs
const A=require('node:assert/strict'), path=require('node:path'), dir=path.join(__dirname,'../apex/static/');
require(dir+'trade-support.js'); require(dir+'side-view.js');
const {side,pin,both}=globalThis.ApexSupport, V=globalThis.ApexSideView, now=1798602600;
const leg=(strike,s,state,px,line)=>({strike,side:s,state,px,line,gap_pct:100*(px/line-1),since:'11:30'});
const v=(calls,puts,more={})=>({ok:true,day:'2026-12-30',expiry:'2027-01-05',made:now-30,t:'09:19',calls,puts,call:leg(25050,'CE',0,213.2,210.9),put:leg(25300,'PE',1,226.1,135.6),...more});
const put={side:'PUT',expiry:'2027-01-05'}, call={side:'CALL',expiry:'2027-01-05'};
const p=(near,more={})=>({ok:true,at:now-1,spot:25404.55,upper:25435,lower:25305,to_upper:30.45,to_lower:99.55,near,...more});
// Side watch
A.equal(side(v('away','clear'),put,now).title,'Side watch supports this PUT'); A.equal(side(v('away','clear'),put,now).tone,'for');
A.equal(side(v('away','clear'),call,now).tone,'against'); A.match(side(v('away','clear'),call,now).title,/does not support this CALL/);
A.equal(side(v('unsettled','unsettled'),call,now).tone,'mixed');
A.equal(side(v('away','clear',{made:now-201}),put,now).tone,'none'); A.equal(side(v('away','clear',{day:'2026-12-29'}),put,now).tone,'none');
A.equal(side(v('away','clear',{expiry:'2027-01-12'}),put,now).tone,'none'); A.equal(side(null,put,now).tone,'none'); A.equal(side({ok:false,why:'x'},put,now).why,'x');
// Pin risk: lower for a PUT, upper for a CALL, anything else red; no reading is never green or red
A.equal(pin(p('lower'),put,now).tone,'for'); A.equal(pin(p('upper'),call,now).tone,'for'); A.equal(pin(p('upper'),put,now).tone,'against');
A.equal(pin(p('lower'),call,now).tone,'against'); A.equal(pin(p(null),call,now).tone,'against');
A.match(pin(p('upper'),put,now).title,/not supportive/); A.match(pin(p('upper'),call,now).why,/30 from upper 25,435/);
A.match(pin(p('upper',{to_upper:-12}),call,now).why,/12 beyond upper/);
for(const q of [null,{ok:false},p('upper',{at:now-13})]) A.equal(pin(q,call,now).tone,'none');
A.equal(both(v('clear','away'),p('upper'),call,now)[1].title,'PIN risk also supports this trade');
A.equal(both(v('away','clear'),p('upper'),call,now)[1].title,'PIN risk supports this trade');
A.deepEqual(both(v('away','clear'),p('upper'),null,now).map(x=>x.tone),['none','none']);          // no trade: no colour
// The panel
const bar=(n,l,h,ln)=>[n,l,h,l,h,ln], w=v('away','clear',{story:{put:{bars:[bar(0,150,160,130),bar(1,125,140,131)],now:bar(2,140,150,132),above:13,below:0,of:13},call:{bars:[],now:null,above:0,below:12,of:13},next:'10:00',turns:[['09:16','unsettled','unsettled'],['09:30','away','clear']]}});
const h=V.html(w); A.match(h.head,/Stay away from CALLS · charts favour PUTS/); A.match(h.body,/<g class="sv-touch">/); A.match(h.body,/sv-over forming/);
A.match(h.body,/13 above · 0 below/); A.match(h.body,/1 undecided/); A.match(h.body,/next candle closes 10:00/); A.doesNotMatch(h.body,/NaN|undefined|null/);
A.equal(V.missing(w,'PE').length,0); A.equal(V.missing(w,'CE').length,2); A.match(V.missing(w,'CE')[0],/under ₹135\.6 on the 25300 PUT/);
A.equal(V.html(v('away','clear')).body,''); A.match(V.html({...w,put:{strike:'<b>',side:'PE',state:-1}}).body,/&lt;b&gt;/);
console.log('PASS · side watch and pin risk answers, and the side watch drawing');
// 31 Dec: the state is the last whole candle, not the price now; the words must not say "is below its line" beside a price above it.
{ const fs2=require('fs'),p2=require('path');const s2=fs2.readFileSync(p2.join(__dirname,'../apex/static/trade-support.js'),'utf8'),v2=fs2.readFileSync(p2.join(__dirname,'../apex/static/side-view.js'),'utf8');
  require('assert')(s2.includes('last whole candle ')&&!s2.includes('} its line` :'));require('assert')(v2.includes('Last whole candle ')); }
