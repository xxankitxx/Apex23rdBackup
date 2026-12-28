'use strict';
// A total must never print a border figure while showing the state of the other side of it.
const assert=require('node:assert/strict'),fs=require('node:fs'),path=require('node:path');
const file=process.argv[2]||path.join(__dirname,'..','apex','static','insights.js');
const js=fs.readFileSync(file,'utf8');
const grab=n=>{const i=js.indexOf('const '+n+'=');if(i<0)return '';let j=js.indexOf(';\n',i);while(n==='totalText'&&!js.slice(i,j+1).endsWith('};'))j=js.indexOf(';\n',j+1);return js.slice(i,j+1);};
const line=js.split('\n').find(l=>l.includes('const pos=')===false&&l.includes('ins-call-total'));
const fn=/'—':(\w+)\(c\.total\)/.exec(line)[1];
const text=new Function('callCfg',grab('whole')+grab('totalText')+';return '+fn)({take:20,away:-20});
for(let i=-1000;i<=1000;i++){const t=i/10,p=Number(text(t).replace('−','-').replace('+',''));
  assert.equal(p>=20,t>=20,'total '+t+' prints '+text(t));assert.equal(p<=-20,t<=-20,'total '+t+' prints '+text(t));}
assert.equal(text(19.6),'+19.6');assert.equal(text(19.97),'+19.9');assert.equal(text(-19.6),'−19.6');assert.equal(text(39.1),'+39');
console.log('PASS rounding near a border');
