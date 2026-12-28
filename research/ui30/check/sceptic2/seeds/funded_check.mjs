import fs from 'node:fs';import {allIn,walk,charge} from '../../oracle.mjs';let bad=0,n=0;const ex=[];
for(const [cash,top,lv,first,r,q0] of JSON.parse(fs.readFileSync('funded_cases.json','utf8'))){n++;const q=allIn(cash,top,undefined,lv,first),want=r?r[0]:q0;const w=walk(lv,q,true,top,first);if(q!==want||r&&(Math.abs(w.average-r[1])>1e-9||Math.abs(charge(q,w.value,true)-r[2])>1e-6)){bad++;ex.push([cash,top,JSON.stringify(lv),first,JSON.stringify(r),q0,'calculator',q].join(' '));}}
console.log(n,'cases,',bad,'different');console.log(ex.slice(0,4).join('\n'));
