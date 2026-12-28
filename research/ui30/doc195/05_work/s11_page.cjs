'use strict';
// The page's own functions (copies of today's files in page_now/) on the eight real-price trades of 23 and 24 December. No browser, no server.
const fs=require('fs'),path=require('path'),vm=require('vm'),W=__dirname,D=path.join(W,'page_now');
const window={ApexLevels:{cross:()=>null,source:()=>({a:null,b:null})},evidenceObserver:false};
for(const n of ['insight-research.js','insight-model.js'])vm.runInNewContext(fs.readFileSync(path.join(D,n),'utf8'),{window,console,Intl,Math,Number,JSON,Date},{filename:n});
const R=window.ApexResearch,E=window.ApexEvidence,SL=1755;
const csv=f=>{const [h,...b]=fs.readFileSync(path.join(W,f),'utf8').trim().split(/\r?\n/);const cut=l=>{const o=[];let q=false,s='';for(const c of l){if(c==='"')q=!q;else if(c===','&&!q){o.push(s);s='';}else s+=c;}o.push(s);return o;};const k=cut(h);return b.map(l=>Object.fromEntries(cut(l).map((v,i)=>[k[i],v])));};
const rows=[...csv('held_2026-12-23.csv'),...csv('held_2026-12-24.csv')],eight=JSON.parse(fs.readFileSync(path.join(W,'eight.json'),'utf8'));
const n2=x=>x===''||x==null?null:+x,r0=x=>x==null?'   -   ':(x>=0?'+':'')+Math.round(x).toLocaleString('en-IN'),med=a=>{a=a.filter(Number.isFinite).sort((x,y)=>x-y);return a.length?a[a.length>>1]:null;};
const out=[];
for(const t of eight){
  const pos={key:t.key,t_in:t.t_in,qty:t.qty,strike:t.strike,rr:t.rr,true_fill:true,entry:t.entry,fill_entry:t.fill_entry,buy_fee:t.buy_fee,fill_in:t.fill_in},hb=R.heldBasis(pos,t.qty,SL);
  const last=new Map(t.px.map(x=>[x[0],x])),mine=rows.filter(r=>r.key===t.key&&Math.abs(+r.t_in-t.t_in)<.01);
  let keep=null;const S=[];
  for(const r of mine){
    const at=+r.at,v=r.exit_verdict,leg=v==='top'?{gross:n2(r.top_gross),units:n2(r.top_units)}:v==='sweep'?{gross:n2(r.sweep_gross),units:n2(r.sweep_units)}:null;
    const fee=leg?R.fees(t.qty,leg.gross,false,SL):null,res=R.heldResult(hb,t.qty,leg?leg.gross:null,fee);
    const pack={analysis:{queue:{k:t.strike+'|'+t.rr,held:true,qty:t.qty,exit:{verdict:v||'unknown',quoteAt:n2(r.h_quoteAt),depthAt:n2(r.h_depthAt),top:{units:n2(r.top_units)},sweep:n2(r.sweep_units)==null?null:{units:n2(r.sweep_units)}},result:res}}};
    const line=E.saleLine(keep,{pos},pack,at);keep=line.keep;
    const p=last.get(Math.floor(at))||last.get(Math.floor(at)+1),now=p?p[1]*t.qty-hb.debit:null;     // PROFIT NOW: last price, after the purchase charge only
    S.push({at,said:line.state==='unknown'?null:keep.net,net:res.netRs,old:n2(r.h_netRs),now,cost:res.sellFees==null?null:Math.round((res.buyFee+res.sellFees)*100)/100,units:keep?keep.units:null});
  }
  const L=S.filter(x=>x.at<=t.t_out),z=[...L].reverse().find(x=>x.said!=null),zo=[...L].reverse().find(x=>x.old!=null),zn=[...L].reverse().find(x=>x.now!=null),f=L.find(x=>x.net!=null);
  const both=L.filter(x=>x.said!=null&&x.now!=null),wrong=both.filter(x=>x.now>0&&x.said<0),gap=both.map(x=>x.now-x.said);
  const even=(hb.debit+R.fees(t.qty,0,false,SL))/(t.qty*(1-1.18*.0003563-.0015));
  const o={day:t.day,in:t.time_in,book:t.src,qty:t.qty,booked:t.net_rs,seconds:L.length,known:L.filter(x=>x.said!=null).length,saidLast:z?.said,saidAgo:z?t.t_out-z.at:null,errSaid:z?z.said-t.net_rs:null,oldLast:zo?.old,errOld:zo?zo.old-t.net_rs:null,nowLast:zn?.now,errNow:zn?zn.now-t.net_rs:null,
    firstNet:f?.net,firstCost:f?.cost,firstS:f?f.at-t.t_in:null,booked_fees:t.fees_rs,gapMed:med(gap),gapMax:Math.max(...gap),wrong:wrong.length,both:both.length,paid:t.fill_entry,even:Math.round(even*1e4)/1e4,sellAtPaid:t.fill_entry*t.qty-R.fees(t.qty,t.fill_entry*t.qty,false,SL)-hb.debit,exactAtExit:t.fill_exit*t.qty-R.fees(t.qty,t.fill_exit*t.qty,false,SL)-hb.debit,ruleGap:(t.entry-t.fill_entry)*t.qty};
  out.push(o);
  console.log(`${o.day.slice(8)} ${o.in} ${o.book.padEnd(10)} ${o.qty} booked ${r0(o.booked).padStart(8)} | 'if sold now' ${r0(o.saidLast).padStart(8)} ${o.saidAgo?.toFixed(1)}s before, error ${r0(o.errSaid).padStart(6)} | shown on the day ${r0(o.oldLast).padStart(8)} error ${r0(o.errOld).padStart(6)} | PROFIT NOW ${r0(o.nowLast).padStart(8)} error ${r0(o.errNow).padStart(6)} | known ${o.known}/${o.seconds} s | first: cost in and out ${o.firstCost} real loss if sold at once ${r0(o.firstNet)} (${o.firstS?.toFixed(1)} s) | profit-now minus if-sold: usual ${r0(o.gapMed)} most ${r0(o.gapMax)} | green while a sale loses ${o.wrong}/${o.both} s | sold at PAID ${r0(o.sellAtPaid)} | formula at the real sale price ${(o.exactAtExit-o.booked).toFixed(2)}`);
}
fs.writeFileSync(path.join(W,'eight_page.json'),JSON.stringify(out,null,1));
const abs=k=>out.map(o=>Math.abs(o[k]));for(const k of ['errSaid','errOld','errNow'])console.log(k,'usual',Math.round(med(abs(k))),'largest',Math.round(Math.max(...abs(k))),'sum',Math.round(out.reduce((s,o)=>s+o[k],0)));
console.log('green while a sale loses',out.reduce((s,o)=>s+o.wrong,0),'of',out.reduce((s,o)=>s+o.both,0),'seconds; known',out.reduce((s,o)=>s+o.known,0),'of',out.reduce((s,o)=>s+o.seconds,0));
