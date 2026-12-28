// The chance chance.mjs works out for every held publication, with what it was worked out from.   node chance_dump.mjs [folder of minute.mjs] TAPE [FROM TO]
import fs from 'node:fs';import path from 'node:path';import {pathToFileURL} from 'node:url';import {raw,hms,ROOT,DAY} from '../sceptic/feed.mjs';
const [dir='../../rig',tape='loss',a='00:00:00',b='23:59:59']=process.argv.slice(2),{Minutes}=await import(pathToFileURL(path.resolve(dir,'minute.mjs')).href),M=new Minutes(ROOT,DAY,{}),out=[];let n=0,absent=0;
for(const {t,s} of raw(tape,hms(a),hms(b))){n++;const p=s.pos;if(!p)continue;const x=M.publication(s,t),h=s.heroes.find(q=>q.id===p.id);if(!h)absent++;
  out.push(JSON.stringify({t,src:p.src,key:p.key,expiry:p.expiry,t_in:p.t_in,entry_ask:p.entry_ask,q:h?[h.bid,h.ask,h.age_s,h.strike,h.rr]:null,bl:!!x.blackout?.on,w:x.pos.win_chance,old:[p.win_chance?.p_show,p.win_chance?.book_won,p.win_chance?.book_n]}));}
fs.appendFileSync('chance.jsonl',out.join('\n')+'\n');console.log(tape,n,'publications',out.length,'held; without a quote on the tape',absent);
