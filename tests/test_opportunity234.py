"""Generated forward cases only. No tapes or production accounts."""
import json
from pathlib import Path
import shutil
import subprocess

import pytest

from apex.conductor.opportunity234 import review, history
from apex.conductor.evolution_evidence import analyze

DAY = '2026-12-23'
SCRIPT = Path(__file__).with_name("forward234.cjs")
NODE = shutil.which("node")
pytestmark = pytest.mark.skipif(not NODE, reason="Real observer requires Node")


@pytest.fixture(scope='module')
def evidence(tmp_path_factory):
    roots = {}

    def collect(kind, side='CE'):
        key = (kind, side)
        if key not in roots:
            folder = tmp_path_factory.mktemp("proof234") / 'evidence'
            folder.mkdir()
            subprocess.run([NODE, str(SCRIPT), str(folder), kind, side], check=True, timeout=90)
            roots[key] = folder / f'opportunity-{DAY}.jsonl'
        return roots[key]
    return collect


def rows(path):
    return list(map(json.loads, path.read_text(encoding="utf-8").splitlines()))


@pytest.mark.parametrize("kind,side", [("fade","CE"), ("recovery","CE"), ("fade","PE"),
                                       ("rotation","PE"), ("covering","CE"),
                                       ("interrupted","CE"), ("restart","PE"), ("late","CE"), ("lost","PE")])
def test_priced_and_reconciled(kind, side, evidence):
    path = evidence(kind, side)
    result = review(path, DAY)
    print(kind, side, json.dumps(result, ensure_ascii=False))
    assert result['signals'] >= 1
    if kind in ('interrupted','restart','lost'):
        assert not result['continuous']
        if kind == 'lost':
            assert result['checks']['reset'] >= 1
            return
        if kind == 'interrupted':
            assert result['clocks']['gaps'] == 1 and result['checks']['reset'] == 1
        else:
            assert result['starts'] == 2
        return
    assert result['continuous']
    if kind in ('rotation','covering'):
        assert result['patterns'][kind]['priced'] == 1
        return
    assert result["forecast"]["n"] > 0
    for alt in result['pairs'].values():
        matched = alt['labExpansion']
        assert matched['matched'] >= 1
        assert matched['alternative_paise'] - matched['control_paise'] == matched['delta_paise']
    assert result['pairs']['exit_pair']['labExpansion']['triggered'] >= 1


def test_past_predictions_and_protection_do_not_see_future(evidence):
    def first(kind):
        return [r for r in rows(evidence(kind)) if r['kind'] in ('entry','exit_signal','exit_fill')]
    a,b = first('fade'),first('recovery')
    assert len(a) >= 3 and a == b
    delta = [review(evidence(k), DAY)['pairs']['exit_pair']['labExpansion']['delta_paise']
             for k in ('fade','recovery')]
    assert delta[0] > 0 > delta[1]


@pytest.mark.parametrize("kind,measured,pauses", [
    ("alias", 2, 0), ("absent", 2, 0), ("ahead", 4, 3), ("late", 4, 3),
    ("restart", 1, 0), ("restartAfter60", 3, 0), ("restartActive", 1, 0), ("lost", 1, 0),
])
def test_reconciled_coverage(kind, measured, pauses, evidence):
    report = review(evidence(kind), DAY)
    # Two entries at 182 and 301. The first 60s result precedes every interruption.
    assert report["measured"] == measured and report["due"] == 4
    assert report["pause_marks"] == pauses
    assert sum(report["missing_reasons"].values()) == 4 - measured
    if kind.startswith("restart"):
        assert not report["continuous"] and report["starts"] == 2
        assert report["missing_reasons"] == {"Worker restart": 4 - measured}
    if kind == "restartActive":
        assert report["checks"]["unresolved_controls"] > 0
        assert all(any(v["unknown"] for v in group.values()) for group in report["pairs"].values())


def test_report_published_in_evolution(evidence):
    path = evidence('fade')
    report = analyze(path.parent.parent,DAY)
    assert report['detail']['opportunity_study']['forecast']['n'] > 0
    assert any('Spread recovery' in m['label'] for m in report['metrics'])
    assert any('Premium ₹+15,570.05' in m['note'] and 'Adaptive exit' in m['label'] for m in report['metrics'])
    json.dumps(report,allow_nan=False)


def test_comparable_dates_only(evidence):
    partial=review(evidence("fade"),DAY)
    assert not partial["full_session"]  # short synthetic session, even with no skipped publications
    complete=dict(partial,full_session=True,settings={"start":100000})
    end=dict(mark="pair",review_version="version",issues=[],opportunity234=complete)
    fake=[dict(end,opportunity234=partial),dict(end,issues=["incomplete"]),dict(end,late=True),
          dict(end,mark="other"),dict(end,review_version="different"),
          dict(end,opportunity234=dict(complete,settings={"start":200000})),end]
    assert "1/7 sessions" in history(fake)[0]["note"]
    assert "₹" in history(fake)[0]["value"]
    assert history([fake[0]])[0]["value"]=="Collecting comparable dates"


@pytest.mark.parametrize("fault",["truncated","missing","sequence","wrong_day","wrong_cash",
                                  "wrong_contract","early_fill","price","tamper_forecast","tamper_delta",
                                  "wrong_quantity","wrong_worst","wrong_alt_fee","wrong_sale","missing_journal",
                                  "moved_deadline","instrument","pair_instrument","forged_gap","overcount","cross_reset"])
def test_ineligible_evidence_never_credited(evidence, tmp_path, fault):
    src=evidence('fade')
    shutil.copytree(src.parent,tmp_path/'evidence')
    path=tmp_path/'evidence'/src.name
    data=rows(path)
    def one(kind):
        return next(x for x in data if x["kind"]==kind and x.get("state","matched")=="matched")
    if fault=='missing': data.pop()
    if fault=='sequence': data[2]['seq']+=1
    if fault=='wrong_day': data[1]['day']="2026-12-30"
    if fault=='wrong_cash': one('signal')['cash']=1
    if fault=='wrong_contract': one('entry')['key']+='C'
    if fault=='early_fill': one('entry')['depthAt']=one('signal')['signal']
    if fault=='price': one('outcome')['net']+=1
    if fault=='moved_deadline': one('outcome')['due']+=.1
    if fault=='instrument': one('outcome')['instrument']+=1
    if fault=='pair_instrument': one('execution_pair')['instrument']+=1
    if fault=='forged_gap': one('outcome')['gap']=True
    if fault=='overcount': one('finish')['summary']['marked180']+=1
    if fault=='cross_reset':
        i=data.index(one('outcome'))
        data.insert(i,dict(data[i],kind='reset',why='Continuity break'))
        for j,r in enumerate(data,1): r['seq']=j
    if fault=='tamper_forecast':
        next(x for x in data if x["kind"]=='entry' and 'expected' in x['model'])['model']['expected']+=1
    if fault=='tamper_delta': one('exit_pair')['delta']+=.01
    if fault=='wrong_quantity': one('execution_pair')['altQty']-=65
    if fault=='wrong_worst': one('limit_pair')['worst']=100000
    if fault=='wrong_alt_fee': one('execution_pair')['altFees']+=.01
    if fault=='wrong_sale': one('exit_pair')['altSellQuote']=one('exit_pair')['altTrigger']
    if fault=='missing_journal': (path.parent/f'premium-expansion-{DAY}.jsonl').unlink()
    path.write_text(''.join(json.dumps(row)+'\n' for row in data).rstrip() + ('' if fault=='truncated' else '\n'),encoding='utf8')
    with pytest.raises((ValueError,KeyError,OSError)):
        review(path,DAY)
    if fault=='missing':
        out=analyze(tmp_path,DAY)
        assert "opportunity_study" not in out["detail"]
        assert any("Opportunity study" in issue for issue in out["issues"])
        assert out["detail"]["premium_lab"]
