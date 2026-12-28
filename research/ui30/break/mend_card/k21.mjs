// K2-1 on the page: the engine goes away 8 s after the page opened; the page is opened anew (F5) while it is away.
import {open} from './cdp.mjs';
const p=await open([1366,768]),tag=process.argv[2]||'new';
await p.go('http://127.0.0.1:8871/?scenario=held_win&warm=60&fault=engine&secs=70&after=8');
await p.sleep(16000);console.log('before F5',JSON.stringify(await p.card()));
await p.go('http://127.0.0.1:8871/',{now:true,keep:true});await p.sleep(6000);
console.log('after F5',JSON.stringify(await p.card(),null,1));await p.pic(`pics/k21_${tag}.png`);
console.log('errors',p.errors.slice(0,5));p.close();
