"""insights.css line 10 and lines 196-197 (216-217 before the first mender took twenty lines out): three rules about the
header's link list that give no element a value. py -3.13 m6_css.py ROOT
Line 10 `.bar .jumps:has(#liveJump:not([hidden])) { flex-wrap:wrap; }`: style.css 2419 says `flex-wrap: nowrap` for
`header.bar .bar-top .jumps:has(#liveJump)`, which matches whenever this one does and weighs more (one tag name more).
Lines 196-197 `.jumps a[hidden]` and `.jumps a[aria-current="location"]`: style.css 2418 and 2425 say the same, word for
word; style.css is loaded on every page that loads insights.css (only index.html), and before it.
Searched: all of apex/static (*.html, *.js, *.css) for "jumps", "aria-current" and "insights.css". Proven in the browser
at seven widths (css_eval2.js, p6_css.mjs): with the three rules taken out of the loaded sheet every element of the list
computes the same values and stands in the same place, with one link hidden and one marked as the current place."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sub import sub
S = sys.argv[1].rstrip('/') + '/apex/static/'
sub(S + 'insights.css', [
 ("#jumpScores:hover, #jumpScores:focus-visible { background:#19445c; }\n"
  ".bar .jumps:has(#liveJump:not([hidden])) { flex-wrap:wrap; }\n",
  "#jumpScores:hover, #jumpScores:focus-visible { background:#19445c; }\n", 1),
 ("#insDetails > summary span { color:#a8bdcb; margin-left:8px; font-size:13px; font-weight:400; }\n"
  ".jumps a[hidden] { display:none; }\n"
  ".jumps a[aria-current=\"location\"] { color:#82e0f7; background:#123144; }\n",
  "#insDetails > summary span { color:#a8bdcb; margin-left:8px; font-size:13px; font-weight:400; }\n", 1),
])
print('m6 ok')
