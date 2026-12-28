# Trial repairs of tester K2 on a COPY of the page (default copy_fix6/static). Nothing under apex/ is touched. Line endings of each file are kept.
import pathlib
import sys
R = pathlib.Path("D:/ApexOptions/research/ui30/break/K2") / (sys.argv[1] if len(sys.argv) > 1 else "copy_fix7") / "static"
def sub(name, old, new, n=1):
    p = R / name; s = p.read_bytes().decode("utf-8"); crlf = "\r\n" in s; s = s.replace("\r\n", "\n")
    assert s.count(old) == n, (name, s.count(old), old[:90])
    s = s.replace(old, new); p.write_bytes((s.replace("\n", "\r\n") if crlf else s).encode("utf-8"))
# K2-1: a page opened while the engine is away takes TODAY's last publication (under 12 hours old), as old as it is
sub("app.js", "    const badClock=Number.isFinite(d.gateway_time_s) && (age>4.5||age<-.25);",
 "    const first=!S && age<43200, badClock=Number.isFinite(d.gateway_time_s) && (age>4.5&&!first||age<-.25);")
# K2-1, second half (nothing received yet is not 'No trade open'): mended in live-card.js at 21:56 by the card mender
# K2-2 and K2-3: two limits for the slow clock, and a line for prices that are over 5 s late
sub("app.js", 'if (h && !nil(h.lag_s) && h.lag_s < -1) out.push("LAPTOP CLOCK IS SLOW. In Windows Date & time settings, press Sync now.");',
 'if (h && !nil(h.lag_s)) { laptopAlert.slow = h.lag_s < (laptopAlert.slow ? -.5 : -1); laptopAlert.fast = h.lag_s > (laptopAlert.fast ? 4.5 : 5); }\n'
 '  if (h && laptopAlert.slow) out.push("LAPTOP CLOCK IS SLOW" + (h.lag_s < -4.5 ? ", THE SCORE IS PAUSED" : "") + ". In Windows Date & time settings, press Sync now.");\n'
 '  if (h && laptopAlert.fast) out.push("SCORE PAUSED: prices look more than 5 s late. If that stays, the laptop clock is fast: in Windows Date & time settings, press Sync now.");')
# K2-4: mended in insights.js at 20:49 by the score mender (LAG_BACK)
# K2-5 and K2-10: the header word is written by one place only while the page is stopped; after the close it says so
sub("app.js", '  put($("feed"), ({ LIVE: "Live"', '  if (!isStale()) put($("feed"), (s.phase === "CLOSED" && s.feed === "LIVE" ? "Session over" : { LIVE: "Live"')
# K2-6: a new connection always reads the list of options again (the same number can stand for another list)
sub("app.js", "ws.onopen = () => { tries.ticks = 0; };", "ws.onopen = () => { tries.ticks = 0; REGV = -2; };")
# K2-8: mended in live-card.js at 21:56 by the card mender
# K2-13: the bids come with stamps 1 to 5 s old on a healthy page: at a limit of 3 s the age comes and goes every second
sub("live-card.js", "if (q && num(q.ageMs) && q.ageMs >= 1000 * LIM.tag && !(tTag", "if (q && num(q.ageMs) && q.ageMs >= 6000 && !(tTag")
# K2-12: the first total waits for three answers for EACH option, not only for the first one read
sub("insights.js", "    if(!settled && c && c.n<callCfg.min && at-coldAt<SETTLE_S || c && m.back", "    if(m.ready!==coldAt && c && c.n<callCfg.min && at-coldAt<SETTLE_S || c && m.back")
sub("insights.js", "c=null; } else { settled=true; if(c) m.back=null; }", "c=null; } else { m.ready=coldAt; if(c) m.back=null; }")
sub("insights.js", "let coldAt=null, settled=false;", "let coldAt=null;")
sub("insights.js", "{ coldAt=s.published_s; settled=false; }", "coldAt=s.published_s;")
# K2-9: the profit's age counts from the last price, not from the start of the pause; a page opened in a pause knows that age too
sub("app.js", "if (!old && Number.isFinite(px)) { mem.now = px; mem.at = Number.isFinite(tick) ? nowMs : seen; }",
 "if ((!old || !mem.at) && Number.isFinite(px)) { mem.now = px; mem.at = Number.isFinite(tick) && !old ? nowMs : Math.min(seen, live.at - (live.feedAge ?? 0)); }")
print("ok")
