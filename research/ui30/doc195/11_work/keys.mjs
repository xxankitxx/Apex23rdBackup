// How many fields does the saved record of this row hold, and does the recorder's limit of 40 already bite?
import fs from 'node:fs'; import {input,play} from './lean.mjs'; import {HERE,put} from './lib.mjs'; import path from 'node:path';
const file=process.argv[2]||'orig/insight-levels.js';
const full=()=>{let c=fs.readFileSync(path.join(HERE,file),'utf8');c=put(c,'levels.interrupt = pause;','levels.interrupt = pause; levels.__desks=desks; levels.__structure=structure;');const w={niftyBreadth:[],ApexSwitches:{LEVEL_HISTORY_REPAIR:true}};new Function('window',c)(w);return {w,L:w.ApexLevels,desk:(id='FUT')=>w.ApexLevels.__desks.get(id)||null};};
const I=input('24'); let max=0,keys=null,badges=new Map(),n=0; const T=Date.parse('2026-12-24T09:30:00+05:30')/1000;
play(I,full,(r,p,t,why)=>{if(why||!r?.facts)return;n++;const k=Object.keys(r.facts.record);if(k.length>max){max=k.length;keys=k;}badges.set(r.facts.badges.length,(badges.get(r.facts.badges.length)||0)+1);},{to:T});
console.log('rows',n,'fields',max,'last five',keys.slice(-5).join(', ')); console.log('badges per row',JSON.stringify([...badges].sort((a,b)=>a[0]-b[0])));
console.log('recorder:',fs.readFileSync('D:/ApexOptions/apex/session_evidence.cjs','utf8').split('\n').map((l,i)=>[i+1,l]).filter(([,l])=>/slice\(0,40\)/.test(l)).map(([i,l])=>i+': '+l.trim()).join('\n'));
