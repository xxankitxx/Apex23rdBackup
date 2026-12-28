import path from 'node:path';import {createRequire} from 'node:module';import {feed,hms,ROOT} from './feed.mjs';
const require=createRequire(import.meta.url),STATIC=path.join(ROOT,'research/ui30/build/static_before');
global.window={evidenceObserver:true};for(const n of ['levels','stocks','flows','model','research'])require(path.join(STATIC,'insight-'+n+'.js'));
const calc=window.ApexEvidence.create();window.niftyBreadth=[];let a=0,b=0,n=0,t0=performance.now();
for(const {t,s,files} of feed('orb',hms('10:05:00'),hms('10:06:30'))){let t1=performance.now();a+=t1-t0;window.niftyBreadth=[files.nifty_breadth,...window.niftyBreadth.filter(x=>x.made!==files.nifty_breadth.made)].slice(0,3);window.apexSideWatch=files.side_watch;calc.next(s,'CE',null,undefined,undefined,true);t0=performance.now();b+=t0-t1;n++;}
console.log(n,'publications: reading the tape',(a/n).toFixed(1),'ms each, the score',(b/n).toFixed(1),'ms each');
