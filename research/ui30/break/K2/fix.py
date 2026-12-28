# Trial fixes on MY copy only (copy_fix/static). Nothing under apex/ is touched.
import pathlib
R = pathlib.Path("D:/ApexOptions/research/ui30/break/K2/copy_fix/static")
def sub(name, old, new, n=1):
    p = R / name; s = p.read_text(encoding="utf-8")
    assert s.count(old) == n, (name, s.count(old), old[:80])
    p.write_text(s.replace(old, new), encoding="utf-8", newline="")
# K2-1: the header word is written by one place only while data is stopped
sub("app.js", '  put($("feed"), ({ LIVE: "Live"', '  if (!isStale()) put($("feed"), ({ LIVE: "Live"')
# K2-2: two limits for the slow clock, and a word for a fast one
sub("app.js", 'if (h && !nil(h.lag_s) && h.lag_s < -1) out.push("LAPTOP CLOCK IS SLOW. In Windows Date & time settings, press Sync now.");',
 'if (h && !nil(h.lag_s)) { laptopAlert.slow = h.lag_s < (laptopAlert.slow ? -.5 : -1); laptopAlert.fast = h.lag_s > (laptopAlert.fast ? 4.5 : 5); }\n'
 '  if (h && laptopAlert.slow) out.push("LAPTOP CLOCK IS SLOW. In Windows Date & time settings, press Sync now.");\n'
 '  if (h && laptopAlert.fast) out.push("SCORE PAUSED: prices look more than 5 s late. If that stays, the laptop clock is fast: in Windows Date & time settings, press Sync now.");')
# K2-3: after a refusal for the delay the score starts again only well inside the limit
sub("insights.js", "strike=null, paused=false, classic=false, lastScope='';", "strike=null, paused=false, classic=false, lastScope='', lagOff=false;")
sub("insights.js", "      if(!model.validLag(s)){\n", "      const lag=s.health?.lag_s; lagOff=s.mode==='live'&&!(Number.isFinite(lag)&&Math.abs(lag)<=(lagOff?4.5:5));\n      if(!model.validLag(s)||lagOff){\n")
sub("insights.js", "s.blackout?.on || s.health?.lag_s>5 ||", "s.blackout?.on || s.health?.lag_s>5&&(lagOff=true) ||")
# K2-8: after every connection the first batch of prices reads the list again
sub("app.js", "ws.onopen = () => { tries.ticks = 0; };", "ws.onopen = () => { tries.ticks = 0; REGV = -2; };")
# K2-11: a page opened while the engine is away takes today's last publication, as old as it is
sub("app.js", "    const badClock=Number.isFinite(d.gateway_time_s) && (age>4.5||age<-.25);",
 "    const first=!S && String(d.now||'').slice(0,10)===new Date(d.gateway_time_s*1000+19800000).toISOString().slice(0,10);\n"
 "    const badClock=Number.isFinite(d.gateway_time_s) && (age>4.5&&!first||age<-.25);")
# K2-11, second half: no data at all is not "No trade open, Live"
sub("live-card.js", "    const m = { status: done && !shut ? 'sold' : st };", "    const m = { status: done && !shut ? 'sold' : st }, blank = !v?.held && v?.at == null && (!t || t.at == null && t.state === 'waiting');")
sub("live-card.js", ": done ? '■ SOLD' : '○ NOT BOUGHT';", ": done ? '■ SOLD' : blank ? '○ NO DATA YET' : '○ NOT BOUGHT';")
sub("live-card.js", ": held ? 'Trade open' : shut ? 'Market closed' : 'No trade open';", ": held ? 'Trade open' : shut ? 'Market closed' : blank ? 'Waiting for the engine' : 'No trade open';")
sub("live-card.js", ": !t && !v ? 'WAITING' :", ": blank ? 'WAITING' :")
sub("live-card.js", "m.c = ", "m.c = ") if False else None
print("ok")
