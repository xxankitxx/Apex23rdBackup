"""Validate the new scorer against archived Summit only. No variant rows are published."""
from pathlib import Path
import json
import psutil
import ijson
import results156 as R


def check():
    psutil.Process().nice(psutil.IDLE_PRIORITY_CLASS)
    _,ref=R.prior.benchmark()
    old=R.run.BASE.parent/"doc150"
    coverage=R.score.data(old/"coverage.json")
    daily,paired={},[]
    seen=set()
    validated=0
    for d in coverage["days"]:
        p,=[p for p in old.glob(d+"_*") if (p/"run.json").is_file()
            and R.score.data(p/"run.json")["status"]=="complete"]
        with (p/"paper"/(d+".json")).open("rb") as fp:
            control=next(ijson.items(fp,"conductor",use_float=True))
        audit,events=R.evidence(p,R.score.data(p/"run.json"))
        by={("reference",t,side):v for (label,t,side),v in events.items() if label=="conductor"}
        book=dict(balance=control["capital"],trades=control["trades"],events=[])
        status="quarantine" if d in coverage["quarantine"] else "damaged" if audit["errors"] else "intact"
        row,rows=R.account(d,"reference",book,by,status)
        if status!="quarantine":
            for t in rows:
                key=R.prior.identity(t)
                seen.add(key)
                target=ref[key]
                for field in ["entry","exit","qty","gross","tout"]+[m+"_pnl" for m in R.MODES]:
                    if target.get(field):
                        assert abs(float(target[field])-t[field])<1e-5,(d,field)
                        validated+=1
                    else:
                        assert field not in t
        daily[d]={"reference":row}
        paired.extend(R.compare(d,{"reference":rows},ref))
    assert seen==set(ref)
    R.LABELS=("reference",)
    summary=R.summarize(daily,paired)
    line=next(s for s in summary if s["sample"]=="all comparable" and s["mode"]=="touch")
    assert (line["trades"],line["archive_stalls"],line["retained"],line["archive_orbs"],
            line["retained_orb_runners"])==(237,43,32,33,5)
    proof=dict(archived_control_only=True,replays=len(daily),matched_fields=validated,
               control=line,peak_mib=round(psutil.Process().memory_info().peak_wset/2**20,1))
    print(json.dumps(proof,indent=2))
    R.run.write(R.HERE/"control_check.json",proof)


if __name__=="__main__":
    check()
