'use strict';
// Auditor D · independent OI generator against the real ApexFlows module.
const assert=require('node:assert/strict'),fs=require('node:fs'),vm=require('node:vm');
let envelope=null;
const window={ApexLevels:{cross:()=>null,source:()=>({a:envelope,b:null,route:'independent'})}};
for(const name of ['flows','research'])
  vm.runInNewContext(fs.readFileSync('D:/ApexOptions/apex/static/insight-'+name+'.js','utf8'),{window},{filename:name});
const flow=window.ApexFlows;
const day='2026-12-22',T=Date.parse(day+'T10:00:00+05:30')/1000,K=25300;
// deterministic PRNG (mulberry32)
function rng(a){return()=>{a|=0;a=a+0x6D2B79F5|0;let t=Math.imul(a^a>>>15,1|a);t=t+Math.imul(t^t>>>7,61|t)^t;return((t^t>>>14)>>>0)/4294967296;};}
// chainAt(index) -> Map strike -> [c,p] or null ; ev[leg] in 'w','b',undefined ; gap = seconds between the two polls
function make(i,c){
  const t=T+i,at=i>=c.gap?c.gap:0,index=i>=c.gap?1:0;
  const heroes=[-100,-50,0,50,100].flatMap(n=>['CE','PE'].map(rr=>{
    const strike=K+n,e=i>=c.gap?c.ev[strike+rr]:null,bid=e==='w'?98:e==='b'?102:100,iv=e==='w'?14:e==='b'?16:15;
    return {rr,strike,id:2*strike+Number(rr==='CE'),ttq:1000+i+200,age_s:.2,depth_age_s:.2,bid,depth_bid:bid,ask:bid+.2,
      depth_bqty:200,bqty:200,aqty:200,sb:1000,ss:1000,sbo:4,sso:5,imb_q:0,imb_o:0,iv,vega:2,delta:rr==='CE'?.5:-.5,gamma:.001,theta:-.01};
  }));
  return {now:day+' 10:00:00',mode:'live',feed:'LIVE',published_s:t,atm:K,spot:K,w0:day,w1:'2026-12-29',heroes,
    reconnects:0,health:{lag_s:.1},blackout:{on:false,gaps_today:0},fut_age:.1,fut_bid:K,fut_ask:K+1,fut_depth_age_s:.2,
    fut_ltp:K+.5,fut_trade_age_s:.5,greek_age_s:.3,lot_size:65,slice_limit:1755,book:{capital:14000},
    chain_stamp_s:T+at,pressure:{chain_age:i-at,pair_skew_s:c.skew??2},chain_expiry:day,chain:c.chain[index]};
}
function position(c,side,upto){
  envelope=null;flow.reset();
  const end=upto??c.gap;
  for(let i=0;i<end;i++)flow.prepare(make(i,c));
  return flow(make(end,c),side,{qty:130}).position;
}
// my own arithmetic, from the inputs only
function expect(c){
  const out={};
  for(const [j,rr] of [[1,'CE'],[2,'PE']]){
    let R=0,W=0,base=0,up=0,down=0,conf=0,prox=0,aside=0,small=0;
    for(let n=-10;n<=10;n++){
      const k=K+50*n,a=c.chain[1].find(r=>r[0]===k),b=c.chain[0].find(r=>r[0]===k);
      const ok=r=>r&&Number.isSafeInteger(r[1])&&r[1]>0&&Number.isSafeInteger(r[2])&&r[2]>0;
      if(!ok(a)||!ok(b))continue;
      const d=a[j]-b[j];base+=b[j];R+=d;if(d>0)up+=d;else down-=d;
      if(!d)continue;
      const isSmall=1000*Math.abs(d)<b[j];                 // strictly under 0.1 %, in integers
      const e=Math.abs(n)<=2?c.ev[k+rr]:undefined;
      let w=.5;
      if(!isSmall&&e) w=(e==='w')===(d>0)?1:0;             // writing confirms a rise, buying confirms a fall
      W+=w*d;if(w===1)conf++;else if(w)prox++;else aside++;small+=Number(isSmall);
    }
    const counted=R*W>0?Math.sign(R)*Math.min(Math.abs(R),Math.abs(W)):0;
    out[rr]={R,W,base,gross:up+down,offset:Math.min(up,down),counted,residual:W-counted,conf,prox,aside,small};
  }
  return out;
}
const sc=(ce,pe,cb,pb,rr)=>{const a=ce/cb,b=pe/pb,g=Math.abs(a)+Math.abs(b);return g?(rr==='CE'?1:-1)*100*Math.tanh(10*g)*(b-a)/g:0;};
const R=rng(20261223);
const pick=a=>a[Math.floor(R()*a.length)];
let valued=0,n=0,bad=0,badge={proxy:0,aside:0,mix:0},notes=new Set();
const fail=(why,c,extra)=>{bad++;if(!notes.has(why)){notes.add(why);console.log('MISMATCH',why,JSON.stringify(extra).slice(0,600));}};
for(let trial=0;trial<200;trial++){
  const mag=pick([1,40,1000,47619,1e6,2.5e8,4e11]);
  const c0=[],c1=[],ev={};
  for(let k=K-500;k<=K+500;k+=50){
    const cb=Math.max(1,Math.round(mag*(.2+R()))),pb=Math.max(1,Math.round(mag*(.2+R())));
    const ch=b=>{const u=R();return u<.25?0:u<.35?Math.floor(b/1000)*pick([1,-1]):u<.45?Math.max(1,Math.ceil(b/1000)-1)*pick([1,-1]):
      Math.max(-b+1,Math.round((R()-.5)*b*pick([.001,.01,.2,1.5])));};
    let r0=[k,cb,pb],r1=[k,cb+ch(cb),pb+ch(pb)];
    const u=R();
    if(k!==K&&u<.04)r1=null;else if(k!==K&&u<.08)r0=null;else if(k!==K&&u<.10)r1=[k,0,r1[2]];
    if(r0)c0.push(r0);if(r1)c1.push(r1);
  }
  for(const n2 of [-100,-50,0,50,100])for(const rr of ['CE','PE']){const u=R();if(u<.3)ev[(K+n2)+rr]='w';else if(u<.6)ev[(K+n2)+rr]='b';}
  const mode=pick(['mixed','mixed','allproxy','allaside']);
  if(mode==='allproxy')for(const k of Object.keys(ev))delete ev[k];
  const c={gap:pick([90,97,135,180,200]),chain:[c0,c1],ev};
  if(mode==='allaside'){  // changes only on hero legs, each contradicted
    for(const r of c1){const b=c0.find(x=>x[0]===r[0]);if(!b)continue;r[1]=b[1];r[2]=b[2];
      if(Math.abs(r[0]-K)<=100){const d=Math.max(1,Math.ceil(b[1]/500));r[1]=b[1]+d;ev[r[0]+'CE']='b';delete ev[r[0]+'PE'];}}
  }
  const e=expect(c);
  for(const side of ['CE','PE']){
    let p;try{p=position(c,side);}catch(err){fail('throws: '+err.message,c,{trial});continue;}
    n++;
    if(p.value===null||p.value===undefined){ global.RS=global.RS||{};const kk=c.gap+" "+p.reason;RS[kk]=(RS[kk]||0)+1; if(!/Too few|One chain|unavailable/.test(p.reason||''))fail('no value: '+p.reason,c,{trial,gap:c.gap});continue;}
    valued++;const f=p.facts,recon=f.tables.find(t=>/How the OI score/.test(t.title)),detail=f.tables.find(t=>/OI change with premium/.test(t.title));
    const sums={CE:0,PE:0};
    for(const r of detail.rows){const m=/(CE|PE)( · held)?$/.exec(r[0]);sums[m[1]]+=r[9]??0;}
    for(const line of recon.rows){
      const [name,start,gross,offset,net,weighted,residual,counted]=line,x=e[name];
      const tol=1e-9*Math.max(1,Math.abs(x.R),Math.abs(x.W));
      if(start!==x.base||gross!==x.gross||offset!==x.offset||net!==x.R)fail('raw columns differ',c,{trial,line,x});
      if(Math.abs(weighted-x.W)>tol||Math.abs(counted-x.counted)>tol||Math.abs(residual-x.residual)>tol)fail('weights/counted differ from my arithmetic',c,{trial,line,x,ev:c.ev});
      if(gross-2*offset!==Math.abs(net))fail('gross-2*offset != |net|',c,{line});
      if(Math.abs(sums[name]-counted)>1e-6*Math.max(1,Math.abs(counted)))fail('detail rows do not add to counted',c,{trial,name,sum:sums[name],counted});
      if(Math.abs(counted)>Math.abs(net)+tol||counted*net<0)fail('counted exceeds raw net or flips',c,{line});
    }
    const v=sc(e.CE.counted,e.PE.counted,e.CE.base,e.PE.base,side);
    if(Math.abs(p.value-v)>1e-7)fail('score differs',c,{trial,got:p.value,want:v});
    const changed=e.CE.conf+e.PE.conf+e.CE.prox+e.PE.prox+e.CE.aside+e.PE.aside,prox=e.CE.prox+e.PE.prox,aside=e.CE.aside+e.PE.aside;
    const b=f.badges.find(b=>/^Corroborated|^No OI change/.test(b.text))?.text||'';
    const want=!changed?'none':prox===changed?'all proxy':aside===changed?'all set aside':'';
    const got=/all proxy/.test(b)?'all proxy':/all set aside/.test(b)?'all set aside':/^No OI/.test(b)?'none':'';
    if(want!==got)fail('badge wording',c,{trial,b,want,changed,prox,aside});
    if(want==='all proxy')badge.proxy++;else if(want==='all set aside')badge.aside++;else if(changed&&!(e.CE.conf+e.PE.conf))badge.mix++;
    if(f.record.oi_small!==e.CE.small+e.PE.small)fail('small count / exact 0.1% boundary',c,{trial,got:f.record.oi_small,want:e.CE.small+e.PE.small,mag});
  }
}
console.log("valued",valued,"readings checked",n,'mismatch kinds',notes.size,'total mismatches',bad,'badge cases',JSON.stringify(badge));
console.log(global.RS)
