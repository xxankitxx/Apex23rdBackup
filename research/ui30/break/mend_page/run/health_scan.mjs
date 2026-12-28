import zlib from 'node:zlib';import fs from 'node:fs';import {patch} from '../../../rig/patch.mjs';
const T='D:/ApexOptions/research/ui30/rig/tape/';
for(const d of fs.readdirSync(T)){let s,n=0,fz=0,cl=0,pl=0,ceMin=9,peMin=9,lagMin=9,lagMax=-9,slow=0,under1=0,first='',lastT='';
  for(const f of fs.readdirSync(T+d).filter(x=>x.endsWith('.gz')).sort()){
    for(const line of zlib.gunzipSync(fs.readFileSync(T+d+'/'+f)).toString('utf8').split('\n')){ if(!line)continue; const o=JSON.parse(line); if(!o.s)continue;
      s=patch(s,o.s); const h=s.health; if(!h)continue; n++; if(!first)first=s.now; lastT=s.now;
      if((h.frozen||[]).length)fz++; if(h.ce_live!=null){ceMin=Math.min(ceMin,h.ce_live);if(h.ce_live<.5)cl++;} if(h.pe_live!=null){peMin=Math.min(peMin,h.pe_live);if(h.pe_live<.5)pl++;}
      if(h.lag_s!=null){lagMin=Math.min(lagMin,h.lag_s);lagMax=Math.max(lagMax,h.lag_s);if(h.lag_s<-1)under1++;if(h.lag_s<-.5)slow++;}
    }}
  console.log(d,first,'to',lastT,{n,fz,ceUnderHalf:cl,peUnderHalf:pl,ceMin,peMin,lagMin,lagMax,slow,under1});}
