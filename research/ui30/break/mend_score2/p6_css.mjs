// Item 6: at each width, a fresh page; the three rules taken out of the loaded sheet; is anything different?
import fs from 'node:fs';
const code=fs.readFileSync(new URL('./css_eval2.js',import.meta.url),'utf8');
export default async ({js,shot,size,sleep,nav,log})=>{
  for(const [w,h] of [[1920,1080],[1366,768],[1280,720],[1024,768],[820,900],[600,900],[390,800]]){
    await size(w,h);await nav('http://127.0.0.1:8872/?scenario=held_win&warm=60',true);await sleep(1800);
    log(await js(code));
  }
};
