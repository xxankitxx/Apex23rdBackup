P="D:/ApexOptions/apex/static/commentary.js"
s=open(P,encoding="utf8",newline="").read()
def r(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a[:90]); s=s.replace(a,b)
r('why: t.reason || "" };','why: typeof plainWhy === "function" ? plainWhy(t.reason) : t.reason || "" };')
r('cmt.posKey = key; cmt.lastWarnKey = "";','cmt.posKey = key; cmt.reviewed = false; cmt.lastWarnKey = "";')
open(P,"w",encoding="utf8",newline="").write(s)
P="D:/ApexOptions/apex/static/twins.css"
s=open(P,encoding="utf8",newline="").read()
r("body.stale #heldcard:not([hidden]) { display:none; }\n","")
s+="""
/* 25 Dec: the two rows that are always on the page. */
#lights { padding:8px 12px; }
.lt-row { display:grid; grid-template-columns:repeat(3,minmax(0,1fr)); gap:6px 10px; }
.lt-row + .lt-row { margin-top:6px; padding-top:6px; border-top:1px solid var(--line); grid-template-columns:minmax(150px,1.2fr) repeat(4,minmax(0,1fr)); align-items:center; }
.lt, .lt-cap { min-width:0; font:500 13px/1.35 var(--txt); color:#b7cbd9; overflow-wrap:anywhere; }
.lt { display:flex; flex-wrap:wrap; align-items:baseline; gap:2px 7px; }
.lt small { font:inherit; }
.lt b { font:700 14px/1.35 var(--num); color:#d6e5ee; white-space:nowrap; }
.lt i { font-style:normal; }
.lt em { font:500 12px/1.35 var(--num); color:#a8c3d6; }
.lt.up b { color:#5ee6ae; } .lt.down b { color:#ff9885; }
@media(max-width:900px) { .lt-row, .lt-row + .lt-row { grid-template-columns:repeat(2,minmax(0,1fr)); } .lt-cap { grid-column:1/-1; } }

#oneRemark { display:flex; align-items:baseline; gap:10px; padding:10px 12px; min-height:44px; font:500 15px/1.45 var(--txt); color:var(--ink); }
#oneRemark time { flex:none; font:500 13px/1.45 var(--num); color:#a8c3d6; font-variant-numeric:tabular-nums; }
#oneRemark > b { flex:none; font:700 12px/1.6 var(--num); letter-spacing:.05em; color:#b7cbd9; }
#oneRemark span { min-width:0; overflow-wrap:anywhere; } #oneRemark i.n { font-style:normal; }
#oneRemark.tone-warning > b { color:#ffb46b; } #oneRemark.tone-caution > b { color:#f0c36a; }
#oneRemark.tone-praise > b, #oneRemark.tone-confidence > b { color:#5ee6ae; }

/* 25 Dec: the glance of a folded panel: one split bar, or three figures, or two badges, and one quiet line. */
.gl-split { min-width:0; }
.gl-words { display:flex; flex-wrap:wrap; gap:4px 20px; font:500 15px/1.35 var(--txt); color:#b7cbd9; }
.gl-words b { font:700 24px/1.15 var(--num); color:var(--ink); }
.gl-words .up b { color:var(--up); } .gl-words .down b { color:var(--down); }
.gl-bar { display:flex; gap:2px; height:8px; margin-top:7px; }
.gl-bar i { min-width:2px; border-radius:3px; background:#5d7688; } .gl-bar i.up { background:var(--up); } .gl-bar i.down { background:var(--down); }
.gl-note { margin:8px 0 0; font:400 13px/1.45 var(--txt); color:#a8c3d6; }
.gl-line { display:flex; flex-wrap:wrap; gap:8px 28px; font:500 15px/1.4 var(--txt); color:var(--ink-2); }
.gl-line small { display:block; font:500 13px/1.35 var(--txt); color:#a8c3d6; }
.gl-figs { display:grid; grid-template-columns:repeat(3,minmax(0,1fr)); gap:10px; }
.gl-fig { min-width:0; } .gl-fig small, .gl-fig span { display:block; font:500 13px/1.4 var(--txt); color:#a8c3d6; }
.gl-fig b { font:700 24px/1.2 var(--num); color:var(--ink); } .gl-fig.ce b { color:var(--up); } .gl-fig.pe b { color:var(--down); }
.gl-own { display:inline-block; margin-left:8px; padding:1px 6px; border:1px solid #2a8f74; border-radius:5px; font:600 12px/1.4 var(--num); font-style:normal; color:#7df0c4; white-space:nowrap; }
#shadow .sh-t td:first-child { white-space:normal; }
.ag-top > .gl-split { flex:1 1 100%; grid-column:1/-1; }

/* 25 Dec: the last three remarks in full, the rest on the button; no inner scroll. */
#cmtfeed { height:auto; max-height:none; overflow:visible; -webkit-mask-image:none; mask-image:none; }
#cmt:not(.cmt-all) .rmk:nth-child(n+4) { display:none; }
#cmtfeed .rmk { opacity:1; }
#voicecard > .pstate, #heldcard > .pstate { display:block; width:max-content; margin:0 0 6px auto; }
#heldcard > .pstate { grid-column:1/-1; }
.v-facts { margin:6px 0; padding:0; list-style:none; font:400 14px/1.5 var(--txt); color:var(--ink-2); }
"""
open(P,"w",encoding="utf8",newline="").write(s)
P="D:/ApexOptions/apex/static/session-panel.css"
s=open(P,encoding="utf8",newline="").read()
r("#sessionEvidence[hidden], #sessionEvidence details[hidden] { display:none!important; }\n","")
open(P,"w",encoding="utf8",newline="").write(s)
