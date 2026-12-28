# B5 to B6: where my panels go (ids are fixed; I draw, you place)

**Always on the page (not in a fold), two new empty boxes, please add:**
| Put this | Where | Drawn by |
|---|---|---|
| `<section id="lights" class="lights" aria-label="Lights"></section>` | after today's trades | panels.js: chart for calls, chart for puts, next minute, four AVWAP lights. One row, about 64 px, never empty |
| `<section id="oneRemark" class="one-remark" aria-label="Latest remark"></section>` | right after `#lights` | commentary.js: one remark, or the receipt of the last trade. One row, about 48 px, never empty |

**Closed folds. Each section below keeps its id and its inner ids exactly; only move it inside a `<details>` you own, and drop its `hidden` attribute.**
| Fold | Sections, in this order |
|---|---|
| Remarks | `#cmt` (whole). The last three show first, "Show all" opens the rest |
| About this trade | `#voicecard`, `#tcard`, `#agree`, `#heldcard` (move it out of `#liveEvidence` if that is easier; held.js finds it by id) |
| Before a trade | `#swatch` (keep `#insWatch` inside it), `#phold` |
| Indicators | `#indc`, `#indb` (never delete `#indc` or `#shadow`: panels.js needs both) |
| Option money | `#mmap` (with your walls and ladder) |
| Other books | `#shadow` (with comparison books) |
| Market evidence (B1's) | `#sessionEvidence` with its six `#session…` folds stays where it is; drop `hidden` |

**One live line on a closed fold (optional, no work for you beyond the tag).** Put `<span class="glance" data-glance="NAME"></span>` in the `<summary>`; panels.js, voice.js and commentary.js write a few words in every one they find:
`remark` 12 remarks · `voice` in a trade / waiting · `agree` 41 agree · 7 disagree · `card` Nifty between 25,000 and 26,000 · `side` calls against · puts ok · `hold` quiet / 25350 CALL +5.1 · `ind` 1 up · 26 flat · 72 down · `money` calls 26000 · puts 25000 · `shadow` 79 up · 66 down

**Order of scripts:** book-names.js, panel-state.js, then the present order. panel-state.css before twins.css. My CSS is in twins.css and session-panel.css.
**style.css:** please drop these, they hide or grey my panels: `body.stale` rules for `.agree .tcard .phold .swatch .cmt .voicecard .winp`; `.sw-top.old` opacity and grey; the grid row that exists only while `body.cmt-on` (I no longer set that class); `.cn-word` pulse; the fixed 300 px of `#cmtfeed`.
**preview_server.py:** `s.voice.hold.exits` rows need no change. Voice, trade card and agree samples should name the pair's books (`apex_edge`, `spot_orb45`), not `t28_fill`.
