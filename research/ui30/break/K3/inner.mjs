// K3: does the page agree with itself? Only the printed texts of one moment are used. node inner.mjs NAME...
import fs from 'node:fs';import zlib from 'node:zlib';
const OUT=process.env.K3OUT,hh=t=>new Date((t+19800)*1000).toISOString().slice(11,19);
const n=t=>{if(t==null)return NaN;const m=/([+−-]?)\s*₹?\s*([\d,]+(?:\.\d+)?)/.exec(t);return m?(/[−-]/.test(m[1])?-1:1)*Number(m[2].replace(/,/g,'')):NaN;};
const rsn=t=>{const m=/([+−]?)₹([\d,]+)/.exec(t||'');return m?(m[1]==='−'?-1:1)*Number(m[2].replace(/,/g,'')):NaN;};
for(const name of process.argv.slice(2)){
  const L=zlib.gunzipSync(fs.readFileSync(`${OUT}/${name}.jsonl.gz`)).toString().trim().split('\n').map(x=>JSON.parse(x)),P={},R={};let held=0,all=0;
  const chk=(k,ok,t,why)=>{const r=R[k]??={n:0,bad:[]};r.n++;if(!ok)r.bad.push([hh(t),why]);};
  for(const r of L){if(r[0]!=='P')continue;Object.assign(P,r[2]);const T=r[1]/1000,x=r[4],p=P;all++;if(Number(process.env.FROM||0)>T)continue;
    const tot=p['c.total']&&/\d/.test(p['c.total'])?n(p['c.total']):null;
    if(tot!=null&&p['c.sumv']){const a=n(p['c.plus']),b=n(p['c.minus']);chk('FOR - AGAINST = total',a-b===tot,T,[p['c.plus'],p['c.minus'],p['c.total']]);
      let s=0;for(let i=0;i<9;i++){const [,b1,,c]=(p['n.'+i]||'').split(' | ');if(b1&&/\d/.test(b1)&&!/k-wait/.test(c))s+=n(b1.replace(/[▲▼●]\s*/,''));}chk('tiles add up to the total',s===tot,T,[s,tot]);}
    if(tot!=null&&!p['c.sumv'])chk('sum line is shown beside a total',false,T,[p['c.total'],p['c.alt']]);
    const m=/^[▲▼●] (?:(\d+) (up|down)|No change).*\(was ([+−]?\d+)/.exec(p['t.since']||'');
    if(m&&tot!=null&&x.t?.status==='held'){const ch=(m[2]==='down'?-1:1)*(+m[1]||0),was=n(m[3]);chk('total - change = was',tot-ch===was,T,[p['c.total'],p['t.since']]);}
    const e=/^high ([+−]?\d+) · low ([+−]?\d+)/.exec(p['t.ends']||'');
    if(e&&tot!=null&&x.t?.status==='held')chk('low <= total <= high',n(e[2])<=tot&&tot<=n(e[1]),T,[p['c.total'],p['t.ends']]);
    if(x.t?.status!=='held')continue;held++;
    const net=rsn(p['c.rs']),units=x.units,now=n(p['c.now']),paid=n((p['c.labels']||'').replace(/^.*PAID /,'')),sold=/If sold now, after charges/.test(p['c.mc'])?rsn(p['c.mc']):NaN;
    if(Number.isFinite(sold))chk('if sold now <= profit now',sold<=net,T,[p['c.rs'],p['c.mc'],p['c.now']]);
    if(Number.isFinite(sold))chk('if sold now within 500 of profit less the sale charge',Math.abs(net-sold)<=1500,T,[p['c.rs'],p['c.mc']]);
    const lots=+/^(\d+) lots/.exec(p['c.lots'])?.[1]*65,fee=1.18*(20+lots*paid*.0003563)+lots*paid*.00003;chk('(NOW - PAID) x units - fee = profit',Math.abs((now-paid)*lots-fee-net)<=lots*.0051+1,T,[p['c.now'],p['c.labels'],p['c.rs'],((now-paid)*lots-fee).toFixed(0)]);
    chk('percent',Math.abs(net/(paid*lots)*100-n(p['c.ma']))<=.0501+.005,T,[p['c.rs'],p['c.ma'],(net/(paid*lots)*100).toFixed(3)]);
    const best=rsn(p['c.mb']);chk('best >= profit now',best>=net,T,[p['c.mb'],p['c.rs']]);
    const day=rsn(p['s.0']),hd=rsn(p['h.daypnl']);chk('header = today + profit',Math.abs(day+net-hd)<=1,T,[p['s.0'],p['c.rs'],p['h.daypnl']]);
    const cap=rsn(p['h.cap']);chk('capital = 1,00,000 + header profit',Math.abs(cap-1e5-hd)<=1,T,[p['h.cap'],p['h.daypnl']]);
    const lv=/NOW ([\d,]+) \| (.*?) \|/.exec(p['s.1']||'');if(lv){const px=n(lv[1]);for(const q of lv[2].split(' · ')){const z=/([▲▼]) (?:(\d+) to|at) ([\d,]+)/.exec(q);if(z){const at=n(z[3]),aw=+z[2]||0;chk('levels: NOW and distance give the level',px+(z[1]==='▲'?aw:-aw)===at,T,[p['s.1']]);chk('levels: on the right side',z[1]==='▲'?at>=px:at<=px,T,[p['s.1']]);}}}
    const st=/STOP (?:about )?([\d.]+)/.exec(p['c.stop']);if(st)chk('stop below now',+st[1]<now,T,[p['c.stop'],p['c.now']]);
    const tm=/Held (.*?) · leaves in (.*)/.exec(p['c.time']);
    if(tm){const sec=q=>{let a=0;for(const z of q.matchAll(/(\d+)([hms])/g))a+=z[1]*{h:3600,m:60,s:1}[z[2]];return a;};P._sum=sec(tm[1])+sec(tm[2]);const cap=/Pullback/.test(p['c.name'])?1800:null;if(cap)chk('held + leaves = 30 min',Math.abs(P._sum-cap)<=1,T,[p['c.time']]);}
  }
  console.log('\n== '+name,all,'samples,',held,'held');for(const k in R){const r=R[k];console.log((r.bad.length?'  >> ':'  ok ')+k.padEnd(48),String(r.n).padStart(5),String(r.bad.length).padStart(5),'wrong');for(const b of r.bad.filter((_,i)=>i%Math.ceil(r.bad.length/Number(process.env.SHOW||4))===0))console.log('        ',b[0],JSON.stringify(b[1]));}
}
