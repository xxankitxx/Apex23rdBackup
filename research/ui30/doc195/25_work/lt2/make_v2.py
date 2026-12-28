"""Agent 25: agent 01's export patch with one more guard. A restart after the session (18:05, say) that names ANOTHER account must not decide whose
trades are written for the day that was cut short. Lines end as in the present file."""
import sys; sys.path.insert(0,'D:/ApexOptions/research/ui30/doc195/25_work'); import hdr
import difflib
W='D:/ApexOptions/research/ui30/doc195/25_work/'; a=open(W+'tree_before/apex/engine/learning.py',encoding='utf-8',newline='').read(); t=open(W+'tree/apex/engine/learning.py',encoding='utf-8',newline='').read()
nl='\r\n' if '\r\n' in t else '\n'
old='            if m:'+nl+'                name = m.group(1)            # the last one named stands, as it does at the close'
new='            if m and (name is None or json.loads(line).get("t", "") < "15:45"):'+nl+'                name = m.group(1)            # the last one named in the session stands, as at the close; an evening restart does not'
assert t.count(old)==1; v=t.replace(old,new); open(W+'lt2/fix_export/learning_after.py','w',encoding='utf-8',newline='').write(v)
L=list(difflib.unified_diff(a.splitlines(True),v.splitlines(True),'a/apex/engine/learning.py','b/apex/engine/learning.py')); open(W+'missing_export_v2.patch','w',encoding='utf-8',newline='').writelines(L); print('patch lines',len(L),'line ends','CRLF' if nl!='\n' else 'LF')
s=open(W+'lt/fix_export/test_missing_export.py',encoding='utf-8').read()
s=s.replace('def test_the_days_record_is_the_same_as_before():','''def test_an_evening_restart_with_another_account_does_not_change_whose_trades_are_written():
    clear(); lay("2026-11-09",["RAW","conductor"])
    with open(P+"events_2026-11-09.jsonl","a",encoding="utf-8") as f: f.write(json.dumps({"t":"18:05:00","k":"SYSTEM","x":"engine start · champion RAW · 2 books"},ensure_ascii=False)+"\\n")
    assert L.backfill_unrecorded("2026-11-12")==(["2026-11-09"],[]); got=read(P+"trades_2026-11-09.csv")
    assert round(sum(float(r["pnl_rs"]) for r in got),2)==59663.5,(len(got),"rows of another book")


def test_the_days_record_is_the_same_as_before():''',1); s=s.replace('which="learning_before.py" if "before" in sys.argv else "learning_after.py"','which=sys.argv[1] if len(sys.argv)>1 else "learning_after.py"')
open(W+'lt2/fix_export/test_missing_export.py','w',encoding='utf-8',newline='\n').write(s); open(W+'lt2/fix_export/learning_01.py','w',encoding='utf-8',newline='').write(t)
