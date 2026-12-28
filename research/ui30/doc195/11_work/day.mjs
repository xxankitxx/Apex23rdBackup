// One recorded day through the page's own level code, with EVERY input it had: trades of the future, AVWAP lines, OI walls, the futures
// book, volume, and the eight option prices. Publication times and pauses: agent 09's rebuild (it reproduces the saved watch on 14,219 of 14,220 rows).
import fs from 'node:fs'; import path from 'node:path';
import {HERE,ist,at,gz} from './lib.mjs';
const last=(a,x,k=0)=>{let i=0,j=a.length;while(i<j){const m=(i+j)>>1;if(a[m][k]<=x)i=m+1;else j=m;}return i-1;};
export class Day{
  constructor(dd,{futureOnly=false}={}){
    this.dd=dd;this.day='2026-12-'+dd;this.open=at(this.day,'09:15:00');this.futureOnly=futureOnly;
    this.PUB=JSON.parse(gz(`pubs_${dd}.json.gz`)[0]);
    const PK=gz(`fut_${dd}.jsonl.gz`).map(JSON.parse), EV=this.EV=gz(`ev_${dd}.jsonl.gz`).map(JSON.parse);
    // the feed's own table of the future (feed_core.py px_ok), one entry for each packet
    const D=x=>Math.floor((x+19800)/86400);let ltt=null,px=null,hi=0,lo=0,prev=0,ttq=0;this.st=[];
    for(const r of PK){const l=r[6];let ok=true;
      if(ltt!==null){if(D(l)<D(ltt))continue;ok=!(D(l)===D(ltt)&&l<ltt-2);}
      if(ok){if(r[2]>0)px=r[2];ltt=l;hi=r[3];lo=r[4];prev=r[7];}ttq=Math.max(D(l)===D(this.open)?ttq:0,r[5]);this.st.push([r[1],ltt,px,hi,lo,prev,ttq]);}
    this.SIG=EV.filter(r=>r[13]?.sigma15).map(r=>[r[1],r[13].sigma15]);
    this.byPub=new Map(EV.map(r=>[r[1],r]));
    const F=gz(`full_${dd}.jsonl.gz`).map(JSON.parse);
    this.lines=F.filter(r=>r[0]==='a');this.polls=F.filter(r=>r[0]==='c').map(r=>[r[0],r[1],Object.entries(r[3]).map(([k,v])=>[+k,v[0]||0,v[1]||0]).sort((a,b)=>a[0]-b[0])]);this.books=F.filter(r=>r[0]==='d');
    const H=JSON.parse(fs.readFileSync(path.join(HERE,'data',`opt_${dd}.json`),'utf8')), B=fs.readFileSync(path.join(HERE,'data',`opt_${dd}.bin`)), n=H.keys.length*H.seconds;
    const buf=B.buffer.slice(B.byteOffset,B.byteOffset+B.length);this.opt={keys:H.keys,sec:H.seconds,base:H.base,px:new Float32Array(buf,0,n),age:new Uint16Array(buf,n*4,n)};
    this.row=new Map(H.keys.map((k,i)=>[k==='NIFTY|SPOT'?k:k.split('|').slice(3).join('|'),i]));
    // where the observer program was started again: everything in memory was lost there
    this.starts=[];let p=null;for(const r of EV){if(p!==null&&r[4]!==p)this.starts.push(r[1]);p=r[4];}
  }
  sigma(t){const i=last(this.SIG,t);return i<0?undefined:this.SIG[i][1];}
  price(key,t){const i=this.row.get(key),s=Math.floor(t-this.opt.base)-1;if(i===undefined||s<0||s>=this.opt.sec)return null;const k=i*this.opt.sec+s,px=this.opt.px[k];return px>0&&this.opt.age[k]<60000?[Math.round(px*100)/100,this.opt.base+s+1-this.opt.age[k]-.01,this.opt.age[k]]:null;}
  // apex/engine/levels.py _walls: open interest in the top quarter of the 21 strikes and at least twice its neighbours
  walls(rows,spot,col){
    const atm=Math.round(spot/50)*50, near=rows.map(r=>Math.abs(r[0]-atm)<=500), loc=rows.filter((r,i)=>near[i]).map(r=>r[col]).sort((a,b)=>a-b);
    if(!loc.length)return [];const h=(loc.length-1)*.75,q=loc[Math.floor(h)]+(loc[Math.ceil(h)]-loc[Math.floor(h)])*(h%1),out=[];
    rows.forEach((r,j)=>{if(!near[j]||!(col===1?r[0]>spot:r[0]<spot)||!(r[col]>0&&r[col]>=q))return;
      const nb=rows.slice(Math.max(0,j-3),j).concat(rows.slice(j+1,j+4)).map(x=>x[col]);if(nb.length&&r[col]>=2*nb.reduce((a,b)=>a+b,0)/nb.length)out.push([r[0],r[col]]);});
    return out;
  }
  // the publication as the page got it, and the observer's packet
  state(t,race,key){
    const mid=race!==null&&race!==undefined, j=mid?race:last(this.st,t);if(j<0)return null;
    const [rc,ltt,px,hi,lo,prev,ttq]=this.st[j],qa=t-rc,ta=t-ltt,sp=this.price('NIFTY|SPOT',t),spot=sp?sp[0]:null,atm=Math.round(px/50)*50;
    const s={mode:'live',feed:'LIVE',now:ist(t),published_s:t,w0:'2026-12-29',reconnects:key[0],blackout:{on:false,gaps_today:key[1]},health:{lag_s:.2},eq:[],fo_close:'15:45',pos:null,
      domino:{sigma15:this.sigma(t)},fut_ltp:px,fut:px,fut_hi:hi||undefined,fut_lo:lo||undefined,fut_prev:prev,fut_age:mid||qa<-1e-9?null:qa,fut_trade_stamp_s:ltt,
      fut_trade_age_s:ltt>t||ltt<this.open?null:+ta.toFixed(3),fut_book:{ttq},atm};
    let pack=[];
    if(!this.futureOnly){
      const c=last(this.polls,t,1);
      if(c>=0&&spot){const rows=this.polls[c][2];Object.assign(s,{spot,spot_range:{age:sp[2]},chain_expiry:'2026-12-29',chain:rows.filter(r=>Math.abs(r[0]-atm)<=500),
        pressure:{walls_up:this.walls(rows,spot,1).slice(0,4),walls_dn:this.walls(rows,spot,2).reverse().slice(0,4),chain_age:t-this.polls[c][1],chain_rejected:null}});}
      const a=last(this.lines,t,1),b=last(this.books,t,1),L=a>=0&&t-this.lines[a][1]<=5?this.lines[a]:null,K=b>=0&&t-this.books[b][1]<=3?this.books[b]:null,made=t-.05,marks={};
      if(px&&ltt<=made&&t-ltt<=5)marks.FUT=[px,ltt];
      for(const n of [0,1,2,-1])for(const rr of ['CE','PE']){const k=(atm+(rr==='CE'?-50:50)*n)+'|'+rr,q=this.price(k,t);if(q&&q[2]<=4&&q[1]>=this.open)marks[k]=[q[0],Math.min(q[1],made)];}
      const prevD=this.dd==='23'?'2026-12-22':'2026-12-23',second=this.dd==='23'?'2026-12-21':'2026-12-22';
      pack=[{day:this.day,made,stream:'cash',anchors:{day:this.day,made,generation:key[0],expiry:'2026-12-29',previous:prevD,second,marks,options:{},
        context:{depth:K?{'NIFTY|FUT':{stamp:K[1],bids:K[2],asks:K[3]}}:{}},
        future:{expiry:'2026-12-29',today:L?.[2]??null,previous:L?.[3]??null,second:L?.[4]??null,pivots:(L?.[5]||[]).map(([kind,start,known,line,rank])=>({kind,start,known,line,rank})),
          earlier:(L?.[6]||[]).map(([kind,d,start,line,rank])=>({kind,day:d,start,line,rank}))}}}];
    }
    return {s,pack};
  }
  // play the day. make(): a fresh page. look(result,s,page,t,row): called after each publication that was calculated.
  play(make,look,{side='CE',from=null,to=null,quick=true}={}){
    let page=make(),seen=0,stream='';const starts=this.starts.slice();
    for(const [i,t,race,halted,guard,key] of this.PUB){
      if(to&&t>=to)break;
      if(starts.length&&t>=starts[0]-.001){starts.shift();page=make('restart',t);seen=0;stream='';}
      const k=key.join('/');
      if(guard){if(seen)page.L.interrupt();seen=0;stream='';look(null,null,page,t,null,'guard');continue;}
      if(seen&&t-seen>4.5)page.L.interrupt();else if(stream&&k!==stream)page.L.interrupt();
      stream=k;seen=t;
      const x=this.state(t,race,key);if(!x)continue;
      if(!(t>=this.open))continue;
      page.w.niftyBreadth=x.pack;
      // the same second with the same trade changes nothing in the charts: not calculated twice
      const sig=[Math.floor(t),Math.floor(x.s.fut_trade_stamp_s),x.s.fut_ltp,x.s.fut_age===null,x.s.fut_age>5,x.s.fut_trade_age_s===null,x.s.fut_trade_age_s>5,k].join();
      if(quick&&sig===this.sig&&page===this.sigPage){look(this.lastR,x.s,page,t,this.byPub.get(t)||null,'same');continue;}
      this.sig=sig;this.sigPage=page;
      const r=this.lastR=quick?page.L.__row(x.s,side):page.L(x.s,side,{brief:true}).structure;
      if(!from||t>=from)look(r,x.s,page,t,this.byPub.get(t)||null,'');
    }
    return page;
  }
}
