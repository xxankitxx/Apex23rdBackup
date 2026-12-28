'use strict';
// Small real data file for the test: the eight account trades, and their recorded seconds near break-even (within Rs 1,500), from s13's own list.
const fs=require('fs'),src=fs.readFileSync(__dirname+'/s13_green.cjs','utf8').split("const cnt=")[0];
const ALL=new Function('require','__dirname','console',src.replace("'use strict';",'')+';return A;')(require,__dirname,{log(){}});
const E=JSON.parse(fs.readFileSync(__dirname+'/eight.json','utf8')),r2=x=>Math.round(x*100)/100;
const out=E.map(t=>({when:(+t.day.slice(8))+' Dec '+t.time_in,book:t.src,qty:t.qty,paid:t.fill_entry,buyFee:t.buy_fee,fillIn:t.fill_in,sold:t.fill_exit,booked:t.net_rs,seconds:ALL.filter(x=>x.t===t.time_in&&Math.abs(x.said)<=1500).map(x=>[x.px,r2(x.said)])}));
fs.writeFileSync(__dirname+'/even_price_195.json',JSON.stringify(out));console.log(out.map(t=>t.when+' '+t.seconds.length).join(' | '),fs.statSync(__dirname+'/even_price_195.json').size,'bytes, all seconds',ALL.length);
