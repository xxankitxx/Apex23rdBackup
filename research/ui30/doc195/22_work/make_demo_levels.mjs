// Only for looking at the picture inside the real page on an overloaded laptop: the levels of 24 December (repair on), second by second,
// put into ApexInsights.view() of the TEST COPY of the page, because its own evidence packet never came in time. Everything else is the page's own.
import fs from 'node:fs';import {file,sod,hms} from './frames.mjs';
const o=file('on'),rows=o.secs.filter(r=>{const T=sod(r[0]);return T>=hms('10:07:00')&&T<=hms('10:27:00');}).map(r=>[Math.round(sod(r[0])*10)/10,r[1],r[2]]),ids=new Set(rows.flatMap(r=>r[2])),z={};
for(const id of ids){const x=o.zones[id];z[id]=[x.p,x.w,[...x.r.map(v=>[v[0],v[1],'held']),...x.f]];}
fs.writeFileSync('static/level-demo.js',`(()=>{const Z=${JSON.stringify(z)},R=${JSON.stringify(rows)};
const own=window.ApexInsights,sod=()=>{const m=/(\\d\\d):(\\d\\d):(\\d\\d)/.exec(document.querySelector('#clock')?.textContent||document.body.innerText)||[0,0,0,0];return +m[1]*3600+ +m[2]*60+ +m[3];};
window.ApexInsights={...own,view:(...a)=>{const v=own.view(...a),T=sod();let i=R.findLastIndex(r=>r[0]<=T);if(!v||i<0)return v;const r=R[i];
return {...v,levels:{price:r[1],now:r[0],ageMs:Math.round(1000*Math.max(0,T-r[0])),line:'',near:r[2].map(id=>({id,at:Z[id][0],w:Z[id][1],tests:Z[id][2]}))}};}};})();`);
const f='static/index.html';let s=fs.readFileSync(f,'utf8');if(!s.includes('level-demo.js'))s=s.replace('<script src="/static/level-live.js" defer></script>','<script src="/static/level-demo.js" defer></script><script src="/static/level-live.js" defer></script>');fs.writeFileSync(f,s);
console.log('rows',rows.length,'levels',ids.size,'bytes',fs.statSync('static/level-demo.js').size);
