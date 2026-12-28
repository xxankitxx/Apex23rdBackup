// The held trade's chance as the live engine publishes it while the pair is the account: apex/engine/summit_odds.py `chance`, worked out for
// each publication from the option's own quote on the tape and the engine's own two tables. The tapes were built without the launcher's switch
// (APEX_SUMMIT_LIVE), so what they carry is the older count of another account (Pullback 67 of 123 won, where the live page said 36 of 69).
// Checked against the Python function on every held publication and against the recorded minutes: ../check/sceptic2/chance_check.py.
// If summit_odds.py is changed, run that check again.
import fs from 'node:fs';import path from 'node:path';
const num=x=>typeof x==='number'&&Number.isFinite(x),round=(x,n)=>+x.toFixed(n);
const PAIR_FROM='2026-12-24';                          // apex/config.py: the pair is the live account from this day
export class Chance{
  constructor(root,day){
    this.day=day;
    const get=n=>{try{return JSON.parse(fs.readFileSync(path.join(root,'apex/engine',n),'utf8'));}catch{return null;}};
    this.model=get('summit_odds.json');this.pair=get('summit_odds_pair.json');this.cards=new WeakMap();
  }
  // p = the position, q = the option's quote {bid, ask, age_s} or null, paused = the data guard is on
  read(p,q,now,paused){
    const out={method:'summit_net_v1',p:null,p_show:null,source:'unavailable'},m=this.model,own=this.pair,book=own?.books?.[p.src];
    if(!m||!book)return {...out,basis:'pair',reason:"The pair's own record is not available"};
    const rate=round(100*book.won/book.n,1),held=now-p.t_in,mine={basis:'pair',earlier:book.earlier,book_n:book.n,book_won:book.won,book_p:rate,trades:own.trades,days:own.days,first:own.first,last:own.last};
    if(!(held>=0))return {...out,...mine,reason:'Invalid holding time'};
    mine.held_s=Math.floor(held);
    const none=(reason,more)=>({...out,...mine,...more,reason});
    if(paused)return none('Feed paused during a data gap');
    if(held<60)return {...out,...mine,source:'entry reference',p:rate,p_show:rate,price_basis:'historical source rate',full_quantity:false};
    if(held>1800)return none('Beyond the 30-minute validation window');
    if(!q)return none('Waiting for a fresh two-sided quote');
    const {bid,ask,age_s:age}=q,paid=p.entry_ask;
    if(![bid,ask,age,paid].every(num))return none('Missing entry ask or current quote');
    if(!(bid>0&&bid<=ask&&age>=0&&age<=5&&paid>0))return none('Stale or crossed quote');
    const gain=100*(bid/paid-1),t=Math.log(Math.max(1,Math.min(held/60,30))),g=Math.min(20,Math.max(-12,gain))/5;
    const x=[1,...m.sources.map(b=>+(b===p.src)),+(p.expiry===this.day),t,g,g*t],score=x.reduce((n,v,i)=>n+v*m.weights[i],0);
    const said=round(100/(1+Math.exp(-Math.min(30,Math.max(-30,score)))),1),band=own.bands[Math.min(4,Math.floor(said/20))];
    const more={gain_pct:round(gain,2),price_basis:'top bid versus entry ask',full_quantity:false,bid,age:round(age,2),paid,clipped:!(gain>=-12&&gain<=20),model_p:said};
    if(band.n<25||band.days<15)return none(`Only ${band.n} past trades like this, too few to count`,{...more,band:null});
    return {...out,...mine,...more,source:'held estimate',p:band.happened,p_show:band.happened,band};
  }
  of(s,t){                                            // for a whole publication: the position with its chance
    if(!(this.day>=PAIR_FROM))return s.pos;const p=s.pos,h=(s.heroes||[]).find(x=>x.id===p.id&&x.strike===p.strike&&x.rr===p.rr);
    return {...p,win_chance:this.read(p,h||null,t,s.blackout?.on===true)};
  }
  card(v,w,t_in){                                     // apex/engine/tradecard/__init__.py headline(): the card's first lines for this kind of chance, as of the second the card came
    if(!v?.headline||w?.method!=='summit_net_v1')return v;
    let x=this.cards.get(v);if(x)return x;
    const held=Math.max(0,(v.made??t_in)-t_in);
    this.cards.set(v,x={...v,headline:{...v.headline,big:'See the position above for the current estimate after costs.',lines:['The desk readings below are separate observations.'],
      chance:w,net_odds:w,run:null,chance_source:w.source,gain_pct:w.gain_pct??v.headline.gain_pct,held_min:Math.floor(held/60),band:held>=60?w.band??null:null}});
    return x;
  }
}
