"""Diagnostics added in revision, computed from the saved real-data outputs only (no raw data needed).

Prints Table A1 (retention thresholds), Table A2 (extended intervals), the coherence test of Section 3.5,
the check of Equation (12) and the decomposition of the Design A shift (Sections 5.2 and 5.4).

Usage: python code/analysis/revision_diagnostics.py [results/real_data]
"""
import json, sys
from pathlib import Path
import numpy as np
from scipy import stats

Z = 1.959963984540054
CT = ['disability', 'male', 'age_35_plus', 'higher_education', 'imd_50_plus', 'previous_attempts']


def loco(t):
    """Equation (12): leave-one-control-out RMSE before and after subtraction from oriented contrasts t."""
    k = len(t); return np.sqrt(np.mean(t ** 2)), k / (k - 1) * np.sqrt(np.mean((t - t.mean()) ** 2))


def coherence(z):
    """Larger of the two Bonferroni-corrected one-sided p-values against a common sign."""
    k = len(z); return max(min(1, k * stats.norm.cdf(z.min())), min(1, k * stats.norm.sf(z.max())))


def intervals(c, k, mean_se2):
    sY = (c['raw_ci'][1] - c['raw_ci'][0]) / 2 / Z; sc = (c['cov_ci'][1] - c['cov_ci'][0]) / 2 / Z
    x, h, mu = c['corrected'], c['spread'], c['signed_mean']
    w = stats.t.ppf(.975, k - 1) * np.sqrt(sY ** 2 + h ** 2 + (h ** 2 + mean_se2) / k)
    lo, hi = sorted((c['raw'] - mu / .5, c['raw'] - mu / 2))
    return (f"raw {c['raw']:+.3f} signed {x:+.3f} MoM [{c['mom_ci'][0]:+.3f}, {c['mom_ci'][1]:+.3f}] cov [{c['cov_ci'][0]:+.3f}, {c['cov_ci'][1]:+.3f}] "
            f"prediction [{x - w:+.3f}, {x + w:+.3f}] set [{lo:+.3f}, {hi:+.3f}] breakdown {max(0, abs(x) - Z * sc):.3f}")


def main(d):
    O = json.load(open(Path(d) / 'oulad_reanalysis.json', encoding='utf-8'))['designs']
    X = json.load(open(Path(d) / 'xes_reanalysis.json', encoding='utf-8'))['modes']
    for name in ('reference', 'landmark', 'landmark_strict'):
        r = O[name]; e = np.array([r['estimates'][c]['estimate'] for c in CT]); se = np.array([r['estimates'][c]['se'] for c in CT])
        t = np.sign([r['estimates'][c]['proxy_correlation'] for c in CT]) * e; T = r['estimates']['not_withdrawn']
        ret = np.array([r['sign_stability_common_support']['marginal'][c]['sign_retention'] for c in CT])
        assert np.allclose(loco(t), (r['loco']['raw_rmse'], r['loco']['corrected_rmse']))
        print(f'\n{name}: coherence test p = {coherence(t / se):.3f}')
        for th in (0, .8, .9, .95, .99, .999, 1.):
            k = ret >= th; u = t[k]; h2 = max(0, u.var(ddof=1) - np.mean(se[k] ** 2)); w = Z * np.sqrt(T['se'] ** 2 + h2); x = T['estimate'] - u.mean()
            print(f'  threshold {th:5.3f} K={k.sum()} signed mean {u.mean():+.3f} signed {x:+.3f} [{x - w:+.3f}, {x + w:+.3f}] LOCO {loco(u)[0]:.3f} -> {loco(u)[1]:.3f} dropped {[c for c, q in zip(CT, k) if not q]}')
        for tg in ('not_withdrawn', 'successful_completion'):
            print(' ', tg, intervals(r['targets'][tg], 6, np.mean(se ** 2)))
    e = {}
    for des in ('A', 'B2'):
        for mode in ('fractional', 'fixed'):
            fp = X[mode]['designs'][des]['full_panel']; c = fp['target']; raw = np.array([q['raw'] for q in fp['loco']['rows']]); t = np.array(c['orientation']) * raw
            assert np.allclose(loco(t), (fp['loco']['raw_rmse'], fp['loco']['corrected_rmse']))
            e[des, mode] = (raw, t)
            print(f'\nXES {des} {mode}: contrasts {raw.round(3)} orientation {c["orientation"]} LOCO without reversal {loco(raw)[0]:.3f} -> {loco(raw)[1]:.3f}')
            print(' ', intervals(c, 4, t.var(ddof=1) - c['spread'] ** 2))
    a, b = e['A', 'fractional'][0], e['A', 'fixed']
    print(f'\nDesign A: share from accuracy and ability {a[:2].sum() / a.sum():.2f}; subtracted {a.mean():+.3f} -> {b[1].mean():+.3f}; '
          f'change due to smaller contrasts {a.mean() - b[0].mean():.3f}, to reversed orientations {b[0].mean() - b[1].mean():.3f}')


if __name__ == '__main__':
    main(sys.argv[1] if len(sys.argv) > 1 else 'results/real_data')
