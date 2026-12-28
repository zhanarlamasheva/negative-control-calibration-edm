"""Full-pipeline student bootstrap for the signed estimates (reviewer comment 4).

Every resample draws students with replacement, refits all nuisance models, re-estimates the
proxy signs, pools again and recomputes the LOCO errors. The interval therefore reflects sampling
and sign-estimation uncertainty. It does not address the discrepancy delta between the target bias
and the mean oriented control bias.

Difference from `reanalysis_oulad.py --pipeline-boot`: copies of the same student stay in one
cross-fitting fold (folds are grouped by the original student id). Otherwise a tree model is
trained on copies of the rows it later predicts, which biases the bootstrap distribution.

Usage (run from the repository root):
  python code/analysis/pipeline_bootstrap.py oulad --data /path/to/OULAD --reps 500 --out results/real_data
  python code/analysis/pipeline_bootstrap.py xes --source /path/to/train_valid_sequences_quelevel.csv --reps 500 --out results/real_data
  ... oulad --splits 40      repeated cross-fitting instead of the bootstrap: same data, new fold assignments
  ... oulad --cohort full    all 13,529 registrations instead of the article's 5,859 (see reanalysis_oulad.py)
The run can be stopped and restarted: finished resamples are kept in the CSV and skipped.
Default is the article's 300-tree setting; --fast (100 trees) is for testing only.
"""
import argparse, csv, json, sys, time
from pathlib import Path
from types import SimpleNamespace
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parent))
import nc_common as nc

SEED = 20261226


def one(X, T, V, g, groups, new_groups, targets, ctrl, fast, seed=20260626):
    """groups: original ids (cross-fitting folds); new_groups: resample labels (clusters)."""
    e, m0, m1, _ = nc.crossfit(X, T, V, groups, seed, fast)
    est, cov, keep = nc.aipw(T, V, e, m0, m1, new_groups)
    rho = np.array([nc.corr(V[keep][:, j], g[keep]) for j in range(V.shape[1])])
    lo = nc.loco(est, cov, rho, ctrl)
    out = dict(loco_raw=lo['raw_rmse'], loco_corrected=lo['corrected_rmse'])
    for t in targets:
        c = nc.calibrate(est, cov, rho, t, ctrl)
        out[f'raw_{t}'] = c['raw']; out[f'signed_{t}'] = c['corrected']
        out[f'signs_{t}'] = ''.join('+' if s > 0 else '-' for s in c['orientation'])
    return out


def splits(label, X, T, V, g, groups, targets, ctrl, names, args):
    """Variation of the point estimates over random cross-fitting splits of the same data."""
    out = Path(args.out); out.mkdir(parents=True, exist_ok=True)
    with (out / f'repeated_crossfit_{label}.csv').open('w', newline='') as f:
        w = None
        for s in range(args.splits):
            r = dict(seed=1000 + s, **one(X, T, V, g, groups, groups, targets, ctrl, args.fast, 1000 + s))
            if w is None:
                w = csv.DictWriter(f, fieldnames=list(r)); w.writeheader()
            w.writerow(r); f.flush(); print(label, r, flush=True)


def bootstrap(label, X, T, V, g, groups, targets, ctrl, names, args):
    if args.splits:
        return splits(label, X, T, V, g, groups, targets, ctrl, names, args)
    out = Path(args.out); out.mkdir(parents=True, exist_ok=True)
    path = out / f'pipeline_bootstrap_{label}.csv'
    point = one(X, T, V, g, groups, groups, targets, ctrl, args.fast)
    done = set()
    if path.exists():
        with path.open() as f:
            done = {int(r['rep']) for r in csv.DictReader(f)}
    ug = np.unique(groups); pos = {u: np.flatnonzero(groups == u) for u in ug}
    start = time.time(); n = 0
    with path.open('a', newline='') as f:
        w = csv.DictWriter(f, fieldnames=['rep', *point])
        if not done: w.writeheader()
        for b in range(args.reps):
            if b in done: continue
            rng = np.random.default_rng([SEED, b]); pick = rng.choice(ug, len(ug), replace=True)
            idx = np.concatenate([pos[u] for u in pick])
            new = np.concatenate([np.full(len(pos[u]), i) for i, u in enumerate(pick)])
            w.writerow(dict(rep=b, **one(X[idx], T[idx], V[idx], g[idx], groups[idx], new, targets, ctrl, args.fast))); f.flush()
            n += 1
            print(f'{label} {b + 1}/{args.reps}, {(time.time() - start) / n:.1f} s per resample', flush=True)
    with path.open() as f:
        rows = [r for r in csv.DictReader(f) if int(r['rep']) < args.reps]
    q = lambda k: np.quantile([float(r[k]) for r in rows], [.025, .975]).round(4).tolist()
    res = dict(label=label, resamples=len(rows), fast=args.fast,
               loco_rises=float(np.mean([float(r['loco_corrected']) > float(r['loco_raw']) for r in rows])),
               targets={names[t]: dict(point_raw=point[f'raw_{t}'], point_signed=point[f'signed_{t}'],
                                       raw_ci95=q(f'raw_{t}'), signed_ci95=q(f'signed_{t}'),
                                       signs=point[f'signs_{t}'],
                                       any_sign_change=float(np.mean([r[f'signs_{t}'] != point[f'signs_{t}'] for r in rows])))
                        for t in targets})
    (out / f'pipeline_bootstrap_{label}.json').write_text(json.dumps(res, indent=2), encoding='utf-8')
    print(json.dumps(res, indent=2))


def oulad(args):
    import pandas as pd
    import reanalysis_oulad as ro
    info, reg, ass, sa, vle = ro.load(args.data); info = ro.select_cohort(info, args.data, args.cohort)
    tag = '' if args.cohort == 'published' else '_full'
    designs, _ = ro.design_frames(ro.frame(info, reg, ass, sa, ['2013B', '2013J']), 7)
    for name in args.designs or ['reference', 'landmark']:
        d = designs[name]; F = ro.features(d, vle, 'cut'); V, _ = ro.outcomes(d)
        bootstrap(f'oulad{tag}_{name}', ro.covariates(d, F), d['T'].to_numpy(), V, F[:, 0].astype(float),
                  d.id_student.to_numpy(), [0, 1], list(range(2, 8)), ro.TARGETS + ro.CONTROLS, args)


def xes(args):
    import reanalysis_xes as rx
    a = SimpleNamespace(early=30, middle=30, late_max=40, late_min=10, sample=args.sample)
    seqs, _ = rx.parse(args.source)
    for mode in ('fractional', 'fixed'):
        rows, _ = rx.build_rows(seqs, mode, a)
        for design, field in (('A', 'middle_accuracy'), ('B2', 'middle_session_regularity')):
            if args.designs and f'{mode}_{design}' not in args.designs: continue
            use = rows if design == 'A' else rows[(rows.middle_sessions >= 4) & rows.middle_session_regularity.notna()]
            dev = use[~use.holdout]
            # thresholds are fixed at their development medians, as in the article
            V = np.column_stack([(dev[f] >= dev[f].median()) for f in ['late_accuracy', *rx.CONTROLS]]).astype(int)
            bootstrap(f'xes_{mode}_{design}', dev[['early_wrong_concepts']].to_numpy(np.float32),
                      (dev[field] >= dev[field].median()).to_numpy().astype(int), V, dev.early_ability.to_numpy(),
                      dev.group.to_numpy(), [0], [1, 2, 3, 4], ['late_accuracy', *rx.CONTROLS], args)


if __name__ == '__main__':
    p = argparse.ArgumentParser(); p.add_argument('dataset', choices=['oulad', 'xes'])
    p.add_argument('--data'); p.add_argument('--source'); p.add_argument('--out', default='results/real_data')
    p.add_argument('--reps', type=int, default=500); p.add_argument('--sample', type=int, default=6000)
    p.add_argument('--designs', nargs='+', help='oulad: reference landmark landmark_strict; xes: fractional_A fixed_A fractional_B2 fixed_B2')
    p.add_argument('--cohort', choices=['published', 'full'], default='published'); p.add_argument('--splits', type=int, default=0)
    p.add_argument('--fast', action='store_true')
    a = p.parse_args(); (oulad if a.dataset == 'oulad' else xes)(a)
