// The card's line for a pair, printed by the changed live-card.js itself.
import fs from 'node:fs'; import path from 'node:path'; import {fileURLToPath} from 'node:url';
const HERE=path.dirname(fileURLToPath(import.meta.url)),cw={performance:{now:()=>0}},g={};
for(const f of [path.join('D:/ApexOptions/apex/static','score-trail.js'),path.join(HERE,'after/apex/static/live-card.js')])new Function('window',fs.readFileSync(f,'utf8'))(cw);
new Function('window',fs.readFileSync('D:/ApexOptions/tests/live_card_25dec_states.js','utf8'))(g);cw.ApexBooks={name:c=>c,short:c=>c};
const S=g.STATES.for;
export const card=pair=>cw.ApexLiveCard.control({store:{getItem:()=>null,setItem(){}},clock:()=>0,wall:()=>1766554614}).step({...S[0],levels:{...S[0].levels,pair}},S[1]).m.small[1].more;
