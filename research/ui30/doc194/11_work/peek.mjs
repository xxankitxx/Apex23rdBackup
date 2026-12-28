import {tape} from './fields.mjs';
const T=tape(process.argv[2]);const r=T.rows.findLast(x=>x.s.pos),s=r.s,c=x=>JSON.stringify(x)?.slice(0,900);
console.log('voice',Object.keys(s.voice),s.voice.t);console.log('now',c(s.voice.now));console.log('hold',Object.keys(s.voice.hold||{}),c(s.voice.hold?.cond));
console.log('win',c(s.pos.win_chance));console.log('conv',c(s.pos.conviction));console.log('fc',c({...s.forecast,rows:0}),c(s.forecast.rows));
console.log('card',Object.keys(r.f.trade_card),r.f.trade_card.made,'agree',Object.keys(r.f.agree),r.f.agree.made);console.log('hero',c(s.heroes[0]));
