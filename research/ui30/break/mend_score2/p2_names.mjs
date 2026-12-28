// Item 2: the names of the list as the owner gets them when he opens it (focus), held and after "Use original view".
export default async ({js,shot,size,sleep,nav,log})=>{
  const read=`(()=>{const n=document.getElementById('liveJump');n.dispatchEvent(new Event('focus'));return [...n.options].map(o=>o.text+(o.disabled?' [off]':''));})()`;
  log((await js(read)).join(' | '));
  await js(`(()=>{const n=document.getElementById('liveJump');n.value='view';n.dispatchEvent(new Event('change'));})()`);await sleep(700);
  log('ORIGINAL VIEW: '+(await js(read)).filter(t=>/original view|Show market|Use original/.test(t)).join(' | '));
  await js(`(()=>{const n=document.getElementById('liveJump');n.value='view';n.dispatchEvent(new Event('change'));})()`);await sleep(500);
};
