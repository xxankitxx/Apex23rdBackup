import {row} from './edge.mjs';const r=row('orb','10:14:00'),f=r.files,J=(x,n=700)=>JSON.stringify(x)?.slice(0,n);
console.log('agree',Object.keys(f.agree).join(' '),J(f.agree.trade),J(f.agree.agree?.[0]),J(f.agree.disagree?.[0]),f.agree.agree.length,f.agree.disagree.length,f.agree.made,f.agree.day);
console.log('card',Object.keys(f.trade_card).join(' '),J(f.trade_card.trade),J(f.trade_card.desks?.[0]),f.trade_card.made,f.trade_card.t,f.trade_card.held);
console.log('side',J(f.side_watch));console.log('hold',J(f.premium_hold,900));console.log('lab',J(f.forecast_lab,900));console.log('forecast',J(r.s.forecast,900));console.log('voice.now',J(r.s.voice.now),'cond',J(r.s.voice.hold?.cond,900));
console.log('breadth',f.nifty_breadth&&Object.keys(f.nifty_breadth).join(' '));console.log('trades',J(r.s.trades,1500));console.log('events',J(r.s.events,400));console.log('parallel',J(r.s.conductor.parallel,1200));process.exit(0);
