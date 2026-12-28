import {feed,hms} from './feed.mjs';import {expected} from '../oracle.mjs';
const c=()=>{const u=process.cpuUsage();return (u.user+u.system)/1e3;};let a=c(),n=0;const rows=[];for(const r of feed('loss',hms('11:07:00'),hms('11:07:10'))){rows.push(r);n++;}
console.log('feed',n,'publications',(c()-a).toFixed(0),'ms of processor');a=c();let m=null;for(const r of rows)m=expected(r.s,r.files,r.t*1000,m).memory;console.log('calculator',((c()-a)/n).toFixed(1),'ms each');
