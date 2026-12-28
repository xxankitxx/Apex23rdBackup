"""K6-13: the recorder's day file called the Lab late while the recorder itself still took its copy. py -3.13 m8_late.py ROOT"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sub import sub
R = sys.argv[1].rstrip('/')
sub(R + '/apex/session_evidence.cjs', [
 ("    const age=ages(s,held?held.seen.at(-1)?.x:frames.at(-1)?.x??x,b),files=panelWhy();\n"
  "    // A source is written again when it goes missing, comes back or turns late, not when its age ticks.\n"
  "    const late=Object.entries(age).filter(([k,v])=>v===null||v<-1||v>(k==='chain'?180:k==='side'?E().CALL.old.sidewatch:15)).map(([k])=>k);\n",
  "    const px=held?held.seen.at(-1)?.x:frames.at(-1)?.x??x,age=ages(s,px,b),files=panelWhy();\n"
  "    // A source is written again when it goes missing, comes back or turns late, not when its age ticks.\n"
  "    // The Lab's copy on disk is renewed every 15 s and read every 5 s: late only beyond the age up to which it was taken (labOld).\n"
  "    const late=Object.entries(age).filter(([k,v])=>v===null||v<-1||v>(k==='chain'?180:k==='side'?E().CALL.old.sidewatch:k==='lab'&&px?.labOld>15?px.labOld:15)).map(([k])=>k);\n", 1),
])
print('m8 ok')
