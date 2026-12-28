// K3: bids for part of the quantity, a sale price that went missing, ages: through the page's own saleLine() and model()
import {row,openEdge} from './edge.mjs';import {expected} from '../../check/oracle.mjs';
const r=row('loss','11:08:30');const e=await openEdge({t:r.t,items:r.items,files:{...r.files,agree:null,trade_card:null}});
const pos=r.s.pos,h=r.s.heroes.find(h=>h.strike===pos.strike&&h.rr===pos.rr);console.log('pos',pos.src,pos.strike,pos.rr,pos.qty,pos.entry,pos.fill_entry,pos.buy_fee,pos.fill_in,'| hero',h.bid,h.ask,'voice hold near',JSON.stringify({near:r.s.voice?.hold?.near,...Object.fromEntries(Object.entries(r.s.voice?.hold||{}).filter(([k])=>/near|stop|gap/i.test(k)))}).slice(0,300));
for(let i=0;i<4;i++){await e.feed(r.s,{ticks:[[pos.id,pos.last,h.bid,h.ask,65,65,1,null,90]]});await e.sleep(400);}
console.log(await e.js(`(()=>{const s=${JSON.stringify({pos:r.s.pos})},now=1000,p=s.pos,E=ApexEvidence,out=[];
 const pack=(verdict,units,net,at=now-1,extra={})=>({analysis:{queue:{held:true,k:p.strike+'|'+p.rr,qty:p.qty,exit:{verdict,quoteAt:at,depthAt:at,top:{units},sweep:{units}},result:{basisKind:'account',unpriced:false,netRs:net,debit:p.fill_entry*p.qty+p.buy_fee,...extra}}}});
 s.pos={...p,t_in:900};const V=ApexInsights.view(),T=ApexTrade.view();
 const card=(k,age)=>{const v={...V,sale:k&&{net:k.net,units:k.units,of:k.qty,ageMs:age*1000,est:k.est}};const m=ApexLiveCard.model(v,T,{vAge:0,tAge:0,kept:null,points:{},names:window.ApexBooks,now:0});return m.money.c;};
 const go=(name,pk,age=1)=>{const x=E.saleLine(null,s,pk,now);out.push(name+' -> '+x.text+' | '+x.state+' | card: '+card(x.keep,age));};
 go('whole quantity',pack('sweep',p.qty,-5000));go('bids for 390 of '+p.qty,pack('short',390,null));go('bids for 0',pack('short',0,null));go('top only, 65 units',pack('top',65,null));
 go('whole, other quantity (two orders)',pack('sweep',p.qty,-123456.78));go('debit of another fill',pack('sweep',p.qty,-5000,now-1,{debit:1}));go('priced before the purchase',pack('sweep',p.qty,-5000,850));go('unpriced',pack('sweep',p.qty,-5000,now-1,{unpriced:true}));go('4 s old',pack('sweep',p.qty,-5000,now-4),4);go('12 s old',pack('sweep',p.qty,-5000,now-12),12);go('net exactly 0',pack('sweep',p.qty,0));go('net -0.4',pack('sweep',p.qty,-.4));go('no file',null);
 return out.join('\\n');})()`));
const p=await e.print();console.log(p.own,p.leg,p.near,'|',p.now,p.stop,'|',p.mc);console.log('voice panel',await e.js("[...document.querySelectorAll('.v-near,[class*=near]')].filter(x=>x.textContent.trim()).map(x=>x.className+': '+x.textContent.trim().slice(0,60)+' shown '+!!x.getClientRects().length).join(' || ')"));
await e.close();process.exit(0);
