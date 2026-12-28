// K1: opens the test page in one headless Chrome (one or two windows, each with its own storage), records everything the in-page part sees, takes pictures.
//   node run.mjs --scenario full_loss --name full_loss --win "closed:1536x864,open:1366x768" --pics "11:06:54,11:06:55.2" --every 120 [--q "&speed=1"] [--until 11:12:20] [--server path] [--no-server]
import {spawn, execFileSync} from 'node:child_process'; import fs from 'node:fs'; import path from 'node:path'; import {fileURLToPath} from 'node:url';
const HERE = path.dirname(fileURLToPath(import.meta.url)), arg = (k, d) => { const i = process.argv.indexOf('--' + k); return i < 0 ? d : process.argv[i + 1]; }, has = k => process.argv.includes('--' + k), sleep = ms => new Promise(r => setTimeout(r, ms));
const scenario = arg('scenario', 'full_loss'), name = arg('name', scenario), PORT = 8861, CP = 9861, OUT = arg('out', path.join(HERE, 'logs')), PIC = arg('picdir', path.join(HERE, 'pics')), WORK = arg('work', path.join(HERE, 'work'));
for (const d of [OUT, PIC, WORK]) fs.mkdirSync(d, {recursive: true});
const wins = arg('win', 'closed:1536x864').split(',').map(x => { const [id, s] = x.split(':'), [w, h] = s.split('x').map(Number); return {id, w, h}; });
const say = (...a) => console.log(new Date().toISOString().slice(11, 19), ...a);
const INPAGE = fs.readFileSync(path.join(HERE, 'inpage.js'), 'utf8');
let server = null, chrome = null; const profile = path.join(WORK, 'chrome_' + process.pid); fs.mkdirSync(profile, {recursive: true});
if (!has('no-server')) {
  server = spawn(process.execPath, [arg('server', 'D:/ApexOptions/research/ui30/rig/server.mjs'), '--port', String(PORT), '--work', path.join(WORK, 'run'), '--minutes', arg('minutes', '45'), ...(arg('sargs', '') ? arg('sargs').split(' ') : [])], {stdio: ['ignore', fs.openSync(path.join(OUT, name + '_server.log'), 'w'), fs.openSync(path.join(OUT, name + '_server.err'), 'w')]});
  for (let i = 0; i < 100; i++) { await sleep(100); try { await fetch(`http://127.0.0.1:${PORT}/rig`); break; } catch {} }
}
chrome = spawn('C:/Program Files/Google/Chrome/Application/chrome.exe', ['--headless=new', '--remote-debugging-port=' + CP, '--user-data-dir=' + profile, '--no-first-run', '--no-default-browser-check', '--disable-extensions', '--disable-background-networking', '--mute-audio', '--hide-scrollbars',
  '--disable-background-timer-throttling', '--disable-backgrounding-occluded-windows', '--disable-renderer-backgrounding', 'about:blank'], {stdio: 'ignore'});
let ws, n = 0; const wait = new Map(), errors = {}, handlers = [];
const send = (method, params = {}, sessionId) => new Promise((ok, no) => { const id = ++n; wait.set(id, [ok, no]); ws.send(JSON.stringify({id, method, params, ...(sessionId ? {sessionId} : {})})); });
const js = async (s, e) => { const r = await send('Runtime.evaluate', {expression: e, returnByValue: true, awaitPromise: true}, s); if (r.exceptionDetails) throw Error(r.exceptionDetails.exception?.description || r.exceptionDetails.text); return r.result.value; };
let code = 0;
async function shot(w, file, clip) { try { const p = {format: 'png'}; if (clip) p.clip = {...clip, scale: 1}; const r = await send('Page.captureScreenshot', p, w.s); fs.writeFileSync(file, Buffer.from(r.data, 'base64')); return true; } catch (e) { say('picture failed', file, e.message); return false; } }
try {
  let ver; for (let i = 0; i < 200 && !ver; i++) { await sleep(100); try { ver = await (await fetch(`http://127.0.0.1:${CP}/json/version`)).json(); } catch {} }
  if (!ver) throw Error('Chrome did not start');
  ws = new WebSocket(ver.webSocketDebuggerUrl); await new Promise((a, b) => { ws.onopen = a; ws.onerror = b; });
  ws.onmessage = m => { const d = JSON.parse(m.data); if (d.id) { const x = wait.get(d.id); wait.delete(d.id); d.error ? x[1](Error(d.error.message)) : x[0](d.result); return; }
    const w = wins.find(x => x.s === d.sessionId)?.id || '?';
    if (d.method === 'Runtime.exceptionThrown') (errors[w] ||= []).push('EXC ' + (d.params.exceptionDetails.exception?.description || d.params.exceptionDetails.text));
    else if (d.method === 'Runtime.consoleAPICalled' && ['error', 'warning'].includes(d.params.type)) (errors[w] ||= []).push(d.params.type + ': ' + d.params.args.map(a => a.value ?? a.description).join(' ')); };
  for (const w of wins) {
    w.ctx = (await send('Target.createBrowserContext')).browserContextId;
    w.target = (await send('Target.createTarget', {url: 'about:blank', browserContextId: w.ctx, newWindow: true, width: w.w, height: w.h})).targetId;
    w.s = (await send('Target.attachToTarget', {targetId: w.target, flatten: true})).sessionId;
    await send('Runtime.enable', {}, w.s); await send('Page.enable', {}, w.s);
    await send('Emulation.setDeviceMetricsOverride', {width: w.w, height: w.h, deviceScaleFactor: 1, mobile: false}, w.s);
    await send('Emulation.setFocusEmulationEnabled', {enabled: true}, w.s);
  }
  const base = `http://127.0.0.1:${PORT}/`;
  for (const [i, w] of wins.entries()) {
    await send('Page.navigate', {url: i ? base : base + `?scenario=${scenario}&loop=0${arg('q', '')}`}, w.s);
    for (let k = 0; k < 600; k++) { await sleep(100); try { if (await js(w.s, 'document.readyState==="complete"&&location.href!=="about:blank"&&!!window.__rig')) break; } catch {} }
    if (/open/.test(w.id)) await js(w.s, `document.querySelectorAll('details').forEach(d=>d.open=true)`);
  }
  const lift = () => { try { execFileSync('powershell', ['-NoProfile', '-Command', `Get-CimInstance Win32_Process | ? {($_.Name -eq 'chrome.exe' -and $_.CommandLine -match 'chrome_${process.pid}(\\D|$)') -or $_.ProcessId -eq ${server?.pid || 0} -or $_.ParentProcessId -eq ${server?.pid || -1}} | % { try { (Get-Process -Id $_.ProcessId).PriorityClass = 'High' } catch {} }`], {stdio: 'ignore', timeout: 60000}); } catch (e) { say('priority not raised', e.message); } }; lift();
  const rig = await js(wins[0].s, 'JSON.stringify(window.__rig)'); say('page open', rig, 'visible', await Promise.all(wins.map(w => js(w.s, 'document.visibilityState'))));
  // start recording a little before the true start, so the start itself is on the record
  for (;;) { if (await js(wins[0].s, 'window.__rig.ready!==false')) break; await sleep(100); }
  for (const w of wins) { if (/open/.test(w.id)) await js(w.s, `document.querySelectorAll('details').forEach(d=>d.open=true)`); say(w.id, await js(w.s, INPAGE)); w.f = fs.createWriteStream(path.join(OUT, `${name}_${w.id}.jsonl`)); }
  const clock = async () => await js(wins[0].s, 'Date.now()/1000'), day = arg('day', '2026-12-24'), sec = x => Date.parse(`${day}T${x.split('.')[0]}+05:30`) / 1000 + (x.includes('.') ? Number('0.' + x.split('.')[1]) : 0);
  const c0 = await clock(), r0 = performance.now() / 1000, speed = Number(/speed=([\d.]+)/.exec(arg('q', ''))?.[1] || 1), session = () => c0 + (performance.now() / 1000 - r0) * speed;
  const ends = JSON.parse(rig).endsIn, stop = arg('until') ? sec(arg('until')) : c0 + (ends - 0) * speed - 2;
  say('recording from', new Date((c0 + 19800) * 1000).toISOString().slice(11, 23), 'to', new Date((stop + 19800) * 1000).toISOString().slice(11, 19));
  const pics = arg('pics', '').split(',').filter(Boolean).map(x => ({at: sec(x), tag: x.replace(/[:.]/g, '')})), every = Number(arg('every', '0'));
  if (every) for (let x = c0 + 5; x < stop; x += every) pics.push({at: x, tag: new Date((x + 19800) * 1000).toISOString().slice(11, 19).replace(/:/g, '')});
  pics.sort((a, b) => a.at - b.at);
  const acts = arg('acts') ? JSON.parse(fs.readFileSync(arg('acts'), 'utf8')).map(a => ({...a, at: sec(a.at)})).sort((a, b) => a.at - b.at) : [];
  let lastTake = performance.now(), pi = 0, ai = 0;
  const take = async () => { for (const w of wins) { try { const o = await js(w.s, 'window.__k1?JSON.stringify(window.__k1.take()):null'); if (o) w.f.write(o + '\n'); else { say(w.id, 'recorder gone (page was loaded again), started again'); await js(w.s, INPAGE); } } catch (e) { say('take failed', w.id, e.message); } } };
  while (session() < stop) {
    const t = session();
    if (ai < acts.length && acts[ai].at <= t) { const a = acts[ai++]; for (const w of wins) if (!a.win || a.win === w.id) { try { say('act', a.what, w.id, JSON.stringify(a.cmd ? await send(a.cmd, a.params || {}, w.s) : await js(w.s, a.js)).slice(0, 200)); } catch (e) { say('act failed', e.message); } } continue; }
    if (pi < pics.length && pics[pi].at <= t) { const p = pics[pi++]; if (t - p.at < 3 * speed) await Promise.all(wins.filter(w => !p.win || p.win === w.id).map(w => shot(w, path.join(PIC, `${name}_${w.id}_${p.tag}.png`)))); continue; }
    if (performance.now() - lastTake > 5000) { lastTake = performance.now(); await take(); }
    await sleep(Math.max(15, Math.min(100, ((pics[pi]?.at ?? Infinity) - session()) * 1000 / speed, ((acts[ai]?.at ?? Infinity) - session()) * 1000 / speed)));
  }
  await take();
  for (const w of wins) { fs.writeFileSync(path.join(OUT, `${name}_${w.id}_end.json`), await js(w.s, 'JSON.stringify({end:window.__k1.end(),st:window.__k1.st})')); w.f.end(); if (/open/.test(w.id) || has('full')) { try { const h = await js(w.s, 'Math.min(14000,document.documentElement.scrollHeight)'); const r = await send('Page.captureScreenshot', {format: 'jpeg', quality: 60, captureBeyondViewport: true, clip: {x: 0, y: 0, width: w.w, height: h, scale: 1}}, w.s); fs.writeFileSync(path.join(PIC, `${name}_${w.id}_full.jpg`), Buffer.from(r.data, 'base64')); } catch (e) { say('full picture failed', e.message); } } }
  fs.writeFileSync(path.join(OUT, name + '_errors.json'), JSON.stringify(errors, null, 1));
  say('done', JSON.stringify(Object.fromEntries(Object.entries(errors).map(([k, v]) => [k, v.length]))));
} catch (e) { say('FAILED', e.stack); code = 1; }
try { await Promise.race([send('Browser.close'), sleep(1500)]); } catch {}
await sleep(400);
try { execFileSync('powershell', ['-NoProfile', '-Command', `Get-CimInstance Win32_Process | ? {$_.Name -eq 'chrome.exe' -and $_.CommandLine -match 'chrome_${process.pid}(\\D|$)'} | % {Stop-Process -Id $_.ProcessId -Force -EA 0}`], {stdio: 'ignore', timeout: 30000}); } catch {}
chrome?.kill(); server?.kill(); await sleep(400); try { fs.rmSync(profile, {recursive: true, force: true, maxRetries: 8, retryDelay: 250}); } catch {}
process.exit(code);
