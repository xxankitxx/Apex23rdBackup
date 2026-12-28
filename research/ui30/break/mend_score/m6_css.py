"""insights.css lines 137 to 182: the twelve rules that squeezed the jump list of the old header. No element takes a value
from them: style.css 2402, 2408 and 2409 set the same properties on the same elements with more weight. py -3.13 m6_css.py ROOT"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sub import sub
S = sys.argv[1].rstrip('/') + '/apex/static/'
sub(S + 'insights.css', [
 ("@media(max-width:1570px) {\n"
  "  .jumps:has(#liveJump:not([hidden])) a { padding-inline:6px; }\n"
  "}\n", "", 1),
 ("  #peerBooks { display:grid; grid-template-columns:repeat(2,minmax(0,1fr)); gap:10px; }\n"
  "  #liveJump { font-size:13px; padding-inline:4px; width:73px; }\n"
  "  .jumps:has(#liveJump:not([hidden])) a { padding-inline:4px; font-size:13px; }\n"
  "}\n",
  "  #peerBooks { display:grid; grid-template-columns:repeat(2,minmax(0,1fr)); gap:10px; }\n"
  "}\n", 1),
 ("  #insHeadline {font-size:13px;}\n"
  "  .jumps:has(#liveJump:not([hidden])) { justify-content:center; }\n"
  "}\n"
  "@media(max-width:389px), (min-width:720px) and (max-width:820px) {\n"
  "  .bar .jumps:has(#liveJump:not([hidden])) {gap:0;justify-content:space-between}\n"
  "  .bar .jumps:has(#liveJump:not([hidden])) a {padding-inline:1px;font-size:12px;font-weight:500}\n"
  "  #liveJump {width:64px;font-size:12px;font-weight:500;padding:5px 1px}\n"
  "}\n"
  "@media(max-width:425px), (min-width:821px) and (max-width:945px), (min-width:1250px) and (max-width:1380px) {\n"
  "  .bar .jumps:has(#liveJump:not([hidden])) { gap:0; justify-content:space-between; }\n"
  "  .bar .jumps:has(#liveJump:not([hidden])) a { padding-inline:2px; font-size:12px; }\n"
  "  #liveJump { width:64px; font-size:12px; font-weight:500; padding:5px 1px; }\n"
  "}\n"
  "@media(max-width:375px) {\n"
  "  .bar .jumps:has(#liveJump:not([hidden])) a { padding-inline:0; font-size:12px; }\n"
  "  #liveJump { width:58px; font-size:12px; }\n"
  "}\n",
  "  #insHeadline {font-size:13px;}\n"
  "}\n", 1),
])
print('m6 ok')
