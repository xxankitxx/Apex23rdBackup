"""Admission hygiene for new learned rules; historical experiments stay reproducible."""
import json
import hashlib
from functools import lru_cache
from pathlib import Path


@lru_cache(maxsize=1)
def policy():
    return json.loads((Path(__file__).resolve().parents[1] / 'rules/feature_quality.json').read_text(encoding='utf-8'))


def problems(rule):
    p = policy()
    # Grandfather frozen experiments, not newly authored replacements.
    digest = hashlib.sha256(json.dumps(rule, sort_keys=True).encode()).hexdigest()
    if p.get('grandfathered', {}).get(rule.get('id')) == digest:
        return []
    checks = [rule] + list(rule.get('allow_all') or [])
    checks += [c for group in rule.get('block_any') or [] if isinstance(group, (list, tuple)) for c in group]
    out = []
    for c in checks:
        if not isinstance(c, dict) or not isinstance(c.get('factor'), str):
            continue
        name = c['factor'].split('=')[0]
        if name in p['blocked']:
            out.append(f"{rule.get('id')}: feature {name} is not qualified for a new rule: " + ', '.join(p['blocked'][name]['flags']))
    return out
