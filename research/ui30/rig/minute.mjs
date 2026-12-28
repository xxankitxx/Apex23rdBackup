// What the engine and the Forecast Lab showed on the day itself, as far as it was written down: one row a minute
// (apex/readings_log.py -> data/paper/readings_<day>.jsonl). This gives the last recorded minute back in the shape the engine
// and the Lab publish. A value is used for 60 s, then it is gone. What a row does not carry (sentences, counted records,
// strikes, prices, the indicators) stays absent: nothing here is guessed or carried from another minute. One thing is worked out, by the
// engine's own rule: the held trade's chance (chance.mjs).
import fs from 'node:fs';import path from 'node:path';import {Chance} from './chance.mjs';
const MAX_S=60,num=x=>typeof x==='number'&&Number.isFinite(x),clock=t=>new Date((t+19800)*1000).toISOString().slice(11,19);
// the fixed titles of the readings: apex/engine/sidenow.py and conditions.py, NAMES
const NOW={band:'Usual range for this time of day',range:"First 45 minutes' range",move:'Last 20 minutes',avg:"Against today's average"};
const COND={hw:'Heavyweight stocks, 5 min',breadth:'How many heavyweights agree',bank:'Bank Nifty, 5 min',nifty:'Nifty, 5 min',avg:"Against today's average"};
// The seconds at which the day's forecaster wrote something down (every 15 s, and when a book asked). After a gap in the feed it was silent
// for minutes: 09:45:05 to 09:50:21 on 24 Dec. The tape keeps a contract's last numbers for 35 s, the minute row for 60.
const TIMES=new Map(),QUIET_S=15.5;
function issued(root,day){
  const k=root+'|'+day;if(TIMES.has(k))return TIMES.get(k);
  let v=null;try{v=[];for(const l of fs.readFileSync(path.join(root,'data/paper',`forecasts_${day}.jsonl`),'latin1').split('\n')){const m=/"issued_t": ?([\d.]+)/.exec(l);if(m)v.push(+m[1]);}v.sort((a,b)=>a-b);}catch{v=null;}
  TIMES.set(k,v);return v;
}
const quoted=s=>{const p=s.pos,h=(s.heroes||[]).find(x=>x.id===p.id&&x.strike===p.strike&&x.rr===p.rr);return !!h&&num(h.age_s)&&h.age_s>=0&&h.age_s<=5;};   // config.EXIT_QUOTE_STALE_S
const readings=(list,names)=>(list||[]).map(([key,dir])=>({key,name:names[key]||key,dir,text:''}));

export class Minutes{
  // closing: the day's last side files (15:44). Only what stands for the whole day is taken from them, and only on their own day.
  constructor(root,day,closing){
    this.day=day;this.closing=closing;this.kept={};this.chance=new Chance(root,day);this.asked=issued(root,day);let text='';
    try{text=fs.readFileSync(path.join(root,'data/paper',`readings_${day}.jsonl`),'utf8');}catch{}
    this.rows=text.split('\n').filter(Boolean).map(x=>JSON.parse(x)).filter(r=>num(r.ts)&&r.mode==='live').sort((a,b)=>a.ts-b.ts);
  }
  at(t){                                              // the last row at or before t, at most 60 whole seconds old (rows are 60.0 to 60.8 s apart)
    let lo=0,hi=this.rows.length;
    while(lo<hi){const m=(lo+hi)>>1;if(this.rows[m].ts<=t)lo=m+1;else hi=m;}
    const r=this.rows[lo-1];return r&&Math.floor(t-r.ts)<=MAX_S?r:null;
  }
  silent(t){                                          // the forecaster gave nothing at this second
    const v=this.asked;if(!v?.length)return false;let lo=0,hi=v.length;while(lo<hi){const m=(lo+hi)>>1;if(v[m]<=t)lo=m+1;else hi=m;}
    return !lo||t-v[lo-1]>QUIET_S;
  }
  once(what,key,make){const k=this.kept[what];return k&&k.key===key?k.v:(this.kept[what]={key,v:make()}).v;}   // the same object while the minute lasts
  constant(name){const v=this.closing[name];return v?.day===this.day?v:null;}

  // ---- inside the publication
  publication(s,t){
    if(!this.rows.length)return s;                    // a day without minute rows stays as taped
    const m=this.at(t),v=s.voice,out={...s};
    // the tape's own data guard begins afresh with the tape ("starting", its first 20 s); the engine of that day had been running for minutes
    if(s.blackout?.why==='starting')out.blackout={...s.blackout,on:false,why:'',for_s:0,resume_in:null,exits_ok:true};
    // The held price by the engine's rule since 25 Dec 19:57 (engine_main.publish): old when its quote is over 5 s old, or when the guard stops
    // the exits too. The tapes were built by the rule before it: old as long as the guard was on, their own first 20 s included.
    if(s.pos?.mark_stale&&s.blackout?.on&&quoted(s)&&(!out.blackout.on||out.blackout.exits_ok))out.pos={...s.pos,mark_stale:false};
    if(v)out.voice={...v,now:this.now(m),...(v.hold?{hold:{...v.hold,cond:this.cond(m,s.pos)}}:{})};
    if(s.forecast?.rows)out.forecast=out.blackout?.on||this.silent(t)?{...s.forecast,ready:false,why:'no forecast at this second of the day',rows:[],near:[]}:this.forecast(s.forecast,m);
    if(s.pos)out.pos=this.chance.of(out,t);
    return out;
  }
  now(m){                                             // voice.py _side_now
    return m?.now?this.once('now',m,()=>({score:m.now.score,side:m.now.side,readings:readings(m.now.readings,NOW),expiry:m.expiry===this.day,record:null,buy:null})):null;
  }
  cond(m,p){                                          // voice.py _conditions. A row of another trade, or of no trade, says nothing about this one
    const h=m?.held;if(!p||!h?.conditions||h.key!==p.key||Math.abs(h.t_in-p.t_in)>.001)return null;
    return this.once('cond',m,()=>{const list=readings(h.conditions,COND),score=list.reduce((n,r)=>n+r.dir,0);
      return {score,state:score>=3?'FAVOUR':score<=-3?'AGAINST':'MIXED',readings:list,first:{},record:null};});
  }
  // pred.py panel(). The numbers are the tape's own (each contract was recorded every 15 s); the tape did not keep WHICH contract the
  // engine would buy, and calls them all "exe". The minute row says it: one call, one put. The others go to `near`, as pred.py has it.
  forecast(f,m){
    const want=m?.forecast||{},rows=[],near=[],seen=new Set();
    for(const r of f.rows){
      // The day's record spells one contract in two ways, so for up to 35 s the tape can hold it twice, with two sets of numbers (45 `p01_select`
      // records). The engine has one line for each contract: the first is the regular 15 s record, the second is left out.
      if(seen.has(r.strike+r.side))continue;seen.add(r.strike+r.side);
      if(want[r.side]?.strike===r.strike)rows.push({...r,tag:'exe'});
      else if(r.tag==='held')rows.push(r);
      else near.push({strike:r.strike,side:r.side,tag:'near',up:r.up,down:r.down});
    }
    for(const side of ['CE','PE']){                   // the tape has no line for it in this second: the minute's own numbers
      const w=want[side];
      if(num(w?.strike)&&num(w.up)&&num(w.down)&&!rows.some(r=>r.side===side&&r.strike===w.strike))rows.push({strike:w.strike,side,tag:'exe',ask:w.ask,up:w.up,down:w.down,
        flat:+Math.max(0,1-w.up-w.down).toFixed(4),up60:null,down60:null,edge:w.edge,above_line:false,rng60:null,rng300:null});
    }
    const order=r=>(r.tag==='exe'?'0':'1')+r.side;rows.sort((a,b)=>order(a)<order(b)?-1:order(a)>order(b)?1:a.strike-b.strike);
    return {...f,rows,near};
  }

  // ---- the files beside it. `shift`: how far the scenario's laptop clock is off. null = nothing was recorded, so there is no file.
  side_watch(t,shift){                                // apex/engine/sidewatch.py
    const m=this.at(t);if(!m?.watch)return null;
    return this.once('side_watch',m,()=>{const none=side=>({strike:null,side,state:-1,word:'no reading'});
      return {day:this.day,expiry:m.expiry,t:clock(m.ts+shift).slice(0,5),ok:true,call:none('CE'),put:none('PE'),calls:m.watch.CE,puts:m.watch.PE,made:m.ts+shift};});
  }
  premium_hold(t,shift){                              // apex/engine/revisit.py view(): the row says how many are active on each side
    const m=this.at(t);if(!m?.premium)return null;
    return this.once('premium_hold',m,()=>{
      const c=this.constant('premium_hold'),no='\u2013',one=side=>({side,strike:no,active:true,start:no,mins:no,cur_then_t:no,cur:{gap:no,beats:no,refs:no}});      // a dash = not recorded
      const events=['CE','PE'].flatMap(side=>Array.from({length:m.premium[side]||0},()=>one(side)));
      return {ok:true,day:this.day,expiry:m.expiry,t:clock(m.ts+shift).slice(0,5),events,n_active:events.length,err:null,record:c?.record??null,prob_model:c?.prob_model??null,rule:c?.rule??null};});
  }
  forecast_lab(t,shift){                              // apex/forecast_lab/core.py plain(): the row keeps the sentence "which way", not the numbers behind it
    const m=this.at(t);if(!m)return null;
    return {ok:true,t:t+shift,now:clock(t+shift),day:this.day,last_ok_t:t+shift,errors:0,plain:{head:'',rows:m.lab?[{k:'way',title:'Which way',text:m.lab}]:[]}};
  }
}
