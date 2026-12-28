// Shared: load a copy of the page's level module, with probes that do not change what it calculates.
import fs from 'node:fs'; import zlib from 'node:zlib'; import path from 'node:path'; import {fileURLToPath} from 'node:url';
export const HERE=path.dirname(fileURLToPath(import.meta.url));
export const ist=t=>new Date((t+19800)*1000).toISOString().slice(0,19).replace('T',' ');
export const at=(day,hms)=>Date.parse(day+'T'+hms+'+05:30')/1000;
export const gz=f=>zlib.gunzipSync(fs.readFileSync(path.join(HERE,'data',f))).toString('utf8').split('\n').filter(Boolean);
export const put=(code,a,b)=>{const n=code.split(a).length-1;if(n!==1)throw Error(n+' x '+a);return code.replace(a,()=>b);};
// `sw` = switches to turn; `shuffle` = function that re-orders the standing inputs of one second
export function load(file,{sw={},shuffle=null,probes=[]}={}){
  let code=fs.readFileSync(path.isAbsolute(file)?file:path.join(HERE,file),'utf8');
  code=put(code,'levels.interrupt = pause;','levels.interrupt = pause; levels.__desks=desks;');
  // the row alone, without the AVWAP reading beside it (same call as levels() makes)
  code=put(code,'levels.source=source;',"levels.source=source; levels.__row=(s,side)=>{const now=clock(s.now.slice(11,16))+Number(s.now.slice(-2)),first=extra(s,side,undefined,s.atm);return structure(s,side,now,first.source,first);};");
  if(shuffle)code=put(code,'for (const [name,level] of cur) add(level,name);','for (const [name,level] of levels.__shuffle(cur,id)) add(level,name);');
  for(const [a,b] of probes)code=put(code,a,b);
  const w={niftyBreadth:[],ApexSwitches:{LEVEL_HISTORY_REPAIR:false,...sw}};
  new Function('window',code)(w);
  if(shuffle)w.ApexLevels.__shuffle=shuffle;
  return {w,L:w.ApexLevels,desk:(id='FUT')=>w.ApexLevels.__desks.get(id)||null};
}
export function rng(seed){let a=seed>>>0;return ()=>{a=a+0x6D2B79F5|0;let t=Math.imul(a^a>>>15,1|a);t=t+Math.imul(t^t>>>7,61|t)^t;return ((t^t>>>14)>>>0)/4294967296;};}
export function shuffled(list,r){const a=list.slice();for(let i=a.length-1;i>0;i--){const j=Math.floor(r()*(i+1));[a[i],a[j]]=[a[j],a[i]];}return a;}
export const quant=(a,p)=>{if(!a.length)return null;const s=[...a].sort((x,y)=>x-y);return s[Math.min(s.length-1,Math.floor(p*s.length))];};
