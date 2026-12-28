// My inputs beside the ones the rig made with the project's own code, a few moments of 24 December.
import fs from 'node:fs'; import zlib from 'node:zlib'; import {patch} from '../../rig/patch.mjs'; import {Day} from './day.mjs'; import {ist} from './lib.mjs';
const D=new Day('24');
for(const [tape,min] of [['orb','1005'],['ce','1210']]){
  const raw=zlib.gunzipSync(fs.readFileSync(`D:/ApexOptions/research/ui30/rig/tape/${tape}/${min}.gz`)).toString('utf8').split('\n'); let s=null,f={},r;
  for(let i=0;i<30;i++){r=JSON.parse(raw[i]);if(r.s)s=patch(s,r.s);if(r.f){f={...f};for(const k in r.f)f[k]=patch(f[k],r.f[k]);}}
  const me=D.state(r.t,null,[0,0]), a=f.nifty_breadth.anchors, b=me.pack[0].anchors;
  console.log('\n',tape,ist(r.t),'fut',s.fut_ltp,me.s.fut_ltp,'spot',s.spot,me.s.spot,'atm',s.atm,me.s.atm,'hi/lo',s.fut_hi,me.s.fut_hi,s.fut_lo,me.s.fut_lo,'prev',s.fut_prev,me.s.fut_prev,'sigma',s.domino?.sigma15,me.s.domino.sigma15,'spot_range',JSON.stringify(s.spot_range));
  console.log(' walls up',JSON.stringify(s.pressure.walls_up),'mine',JSON.stringify(me.s.pressure.walls_up)); console.log(' walls dn',JSON.stringify(s.pressure.walls_dn),'mine',JSON.stringify(me.s.pressure.walls_dn),'age',s.pressure.chain_age,me.s.pressure.chain_age,s.pressure.chain_rejected);
  console.log(' chain',s.chain?.length,JSON.stringify(s.chain?.slice(0,2)),'mine',me.s.chain.length,JSON.stringify(me.s.chain.slice(0,2)),s.chain_expiry);
  console.log(' future',JSON.stringify(a.future).slice(0,900)); console.log(' mine  ',JSON.stringify(b.future).slice(0,900));
  console.log(' depth',JSON.stringify(a.context?.depth?.['NIFTY|FUT'])); console.log(' mine ',JSON.stringify(b.context.depth['NIFTY|FUT']));
  console.log(' marks',JSON.stringify(a.marks).slice(0,700)); console.log(' mine ',JSON.stringify(b.marks).slice(0,700));
  console.log(' day',JSON.stringify(s.day)?.slice(0,200),'fut_book',JSON.stringify(s.fut_book)?.slice(0,120),'fut_age',s.fut_age,'trade age',s.fut_trade_age_s,'published',s.published_s,'gen',a.generation,s.reconnects);
}
