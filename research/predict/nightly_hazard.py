"""Dated, immutable hazard fit; existing live registry is never overwritten.

Produces a shadow artefact and explicit coverage status. No retrospective fit is
represented as having been published before its actual publication time.
"""
import argparse
import hashlib
import json
import os
import sys
from pathlib import Path
from datetime import datetime

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(Path(__file__).parent))
import numpy as np
from apex.predict import features as F, targets as T, hazard as Hz, models as Mo
from apex.predict.ledger import Forecaster
import m2_compare as M2


def refresh(day, source, out):
    """Append missing completed sessions using the shared candidate/label builder."""
    import build_candidates as build
    original = json.loads(source.with_suffix('.manifest.json').read_text())
    if original['target_spec'] != T.SPEC or original['feature_schema'] != F.SCHEMA:
        raise ValueError('cannot append across a target or feature schema change')
    if hashlib.sha256(source.read_bytes()).hexdigest() != original['sha256']:
        raise ValueError('candidate archive hash mismatch before refresh')
    with np.load(source) as z:
        arrays = {k: z[k] for k in z.files}
    days = [str(d) for d in arrays['days']]
    if day in days:
        return source
    if days and day <= max(days):
        raise ValueError('missing historical session: rebuild chronological candidate archive')
    parts = sorted((ROOT / 'data/research/ds_v2').glob('*.npz'))
    rows = []
    for p in parts:
        if not max(days, default='') < p.name[:10] <= day:
            continue
        with np.load(p) as z:
            if not len(z['t']):
                continue
        rows.append(build.one(str(p)))
    rows = [r for r in rows if len(r[4])]
    if not any(r[1] == day for r in rows):
        raise ValueError(f'no usable converted tape for {day}')
    added = sorted({r[1] for r in rows})
    all_days = days + added
    arrays['X'] = np.concatenate([arrays['X']] + [r[3].astype(np.float32) for r in rows])
    arrays['M'] = np.concatenate([arrays['M']] + [r[4] for r in rows])
    arrays['D'] = np.concatenate([arrays['D']] + [np.full(len(r[4]), all_days.index(r[1])) for r in rows])
    old_parts = list(arrays['parts'])
    arrays['P'] = np.concatenate([arrays['P']] + [np.full(len(r[4]), len(old_parts) + i) for i, r in enumerate(rows)])
    arrays['days'], arrays['parts'] = np.array(all_days), np.array(old_parts + [r[0] for r in rows])
    out.mkdir(parents=True, exist_ok=True)
    target = out / f'origins_{day}.npz'
    with target.with_suffix('.tmp').open('wb') as f:
        np.savez_compressed(f, **arrays)
    os.replace(target.with_suffix('.tmp'), target)
    manifest = dict(target_spec=T.SPEC, feature_schema=F.SCHEMA, days=all_days,
                    sha256=hashlib.sha256(target.read_bytes()).hexdigest(), parent=str(source))
    target.with_suffix('.manifest.json').write_text(json.dumps(manifest), encoding='utf-8')
    return target


def fit(day, source, out):
    manifest = json.loads(source.with_suffix('.manifest.json').read_text())
    if manifest['target_spec'] != T.SPEC or manifest['feature_schema'] != F.SCHEMA:
        raise ValueError('candidate labels/features differ from current definitions')
    if hashlib.sha256(source.read_bytes()).hexdigest() != manifest['sha256']:
        raise ValueError('candidate archive hash mismatch')
    for previous in out.glob(f'hazard_{day}_*.json'):
        old = json.loads(previous.read_text())
        if (old.get('origins_sha256') == manifest['sha256'] and old.get('feature_schema') == F.SCHEMA
                and old.get('target_spec') == T.SPEC and old.get('hash') == Mo.model_hash(old)):
            return str(previous)
    with np.load(source) as z:
        days = [str(x) for x in z['days']]
        if day not in days:
            raise ValueError(f'candidate archive lacks {day}; rebuild candidates before fitting')
        names = [str(x) for x in z['names']]
        mc = {str(n): i for i, n in enumerate(z['mcols'])}
        allowed = np.array([d <= day for d in days])[z['D'].astype(int)]
        use = allowed & (z['M'][:, mc['st']] == 1)
        X, M, D = z['X'][use].astype(float), z['M'][use], z['D'][use]
    train_days = sorted({days[int(i)] for i in D})
    if len(train_days) < 5:
        raise ValueError('needs at least five completed training sessions')
    first = np.column_stack([M[:, mc[f'first{h}']] for h in T.HORIZONS]).astype(int)
    keys = np.column_stack([D, M[:, mc['t']]])
    _, inv, counts = np.unique(keys, axis=0, return_inverse=True, return_counts=True)
    hz = M2.Hazard(list(range(len(names)))).fit(X, first, 1.0 / counts[inv])
    art = dict(version=3, kind=Hz.KIND, feature_schema=F.SCHEMA, target_spec=T.SPEC,
               l2=M2.L2, clip=Hz.CLIP, med=hz.med.tolist(), sd=hz.sd.tolist(),
               W=[w.tolist() for w in hz.W], names=names, training_days=train_days,
               training_cutoff=day, trained_through=day, effective_from=None,
               published=datetime.now().astimezone().isoformat(), activity_only=True,
               origins_sha256=manifest['sha256'], population='filled candidate rows through cutoff')
    fc = Forecaster(artefact=dict(art, hash='tmp'))
    if not fc.ok:
        raise ValueError(fc.why)
    up, down = fc.score(X[:2048])
    if (not np.isfinite(up).all() or not np.isfinite(down).all() or (up < 0).any()
            or (down < 0).any() or (up + down > 1.000001).any()
            or (np.diff(up, axis=1) < -1e-8).any() or (np.diff(down, axis=1) < -1e-8).any()):
        raise ValueError('fitted hazard probabilities failed coherence checks')
    exe = ((M[:, mc['pop']].astype(int) & 2) > 0) & (first[:, -1] != 3)
    if not exe.any():
        raise ValueError('no observable executable training rows')
    edges = fc.edges(X[exe])
    art['edge_quantiles'] = {str(q): float(np.quantile(edges, q)) for q in (.5, .9, .95, .99)}
    art['mom30_q95'] = float(np.nanquantile(np.abs(X[exe, names.index('mom30')]), .95))
    art['hash'] = Mo.model_hash(art)
    out.mkdir(parents=True, exist_ok=True)
    target = out / f'hazard_{day}_{art["hash"]}.json'
    if not target.exists():
        tmp = target.with_suffix('.tmp')
        tmp.write_text(json.dumps(art, allow_nan=False), encoding='utf-8')
        os.replace(tmp, target)
    return str(target)


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('day')
    ap.add_argument('--source', type=Path, default=ROOT / 'data/research/predict/origins_v3.npz')
    ap.add_argument('--out', type=Path, default=ROOT / 'data/predict/nightly')
    args = ap.parse_args()
    cached = sorted((args.out / 'candidates').glob('origins_????-??-??.npz'))
    eligible = [p for p in cached if p.stem[-10:] <= args.day]
    if eligible:
        args.source = eligible[-1]
    source = refresh(args.day, args.source, args.out / 'candidates')
    print(fit(args.day, source, args.out))
