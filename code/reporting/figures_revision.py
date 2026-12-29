"""Figure 3 (protocol outcomes) and Figure A1 (LOCO error against target error).

Usage: python code/reporting/figures_revision.py [results/real_data] [results/interval_validity] [results/figure]
"""
import json, sys
from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

ST = {'ok': ('#DCE8F2', '#16324F', '\u2713'), 'cond': ('#F6E3B4', '#5A3E00', '?'), 'bad': ('#B5492B', '#FFFFFF', '\u2717')}
OC = [('disability', 'Declared disability'), ('male', 'Male indicator'), ('age_35_plus', 'Age 35+'), ('higher_education', 'Higher education'),
      ('imd_50_plus', 'IMD 50+'), ('previous_attempts', 'Previous attempts')]
XC = [('early_accuracy', 'Early accuracy'), ('early_ability', 'Early ability'), ('early_activity', 'Early activity'), ('early_concept_diversity', 'Early concept diversity')]
minus = lambda v: f'{v:+.3f}'.replace('-', '\u2212')
loco = lambda l: ('ok' if l['corrected_rmse'] < l['raw_rmse'] else 'bad', f"{l['raw_rmse']:.3f} \u2192 {l['corrected_rmse']:.3f}")


def oriented_mark(value, panel_mean, z, crit):
    """Check 3b for one contrast after orientation: does it have the sign of the panel mean?"""
    if value * panel_mean > 0: return 'ok'
    return 'bad' if abs(z) > crit else 'cond'


def percent(q):
    """One decimal; two decimals between 99% and 100%, so that only 'every draw' is shown as 100.0%."""
    return f'{100 * q:.2f}%' if .99 < q < 1 else f'{100 * q + 1e-9:.1f}%'


def figure3(O, X, path):
    rows = []
    con = {}
    for d in ('reference', 'landmark'):
        e = O[d]['estimates']; con[d] = {c: np.sign(e['not_withdrawn']['proxy_correlation'] * e[c]['proxy_correlation']) * e[c]['estimate'] for c, _ in OC}
    for c, lab in OC:
        r = [('ok', 'baseline')] * 2
        for d in ('reference', 'landmark'):
            q = O[d]['sign_stability_common_support']['marginal'][c]['sign_retention']; r.append(('ok' if q >= .95 else 'bad', percent(q)))
        for d in ('reference', 'landmark'):
            v = con[d][c]   # 2.39: one-sided 5% critical value, Bonferroni-corrected for six controls
            r.append((oriented_mark(v, np.mean(list(con[d].values())), v / O[d]['estimates'][c]['se'], 2.39), minus(v)))
        rows.append((lab, r))
    xr = {}
    for D in ('A', 'B2'):
        P = {m: X[m]['designs'][D] for m in ('fractional', 'fixed')}; sign = {m: P[m]['full_panel']['target']['orientation'] for m in P}
        val = {m: np.array(sign[m]) * [r['raw'] for r in P[m]['full_panel']['loco']['rows']] for m in P}; xr[D] = []
        for i, (c, lab) in enumerate(XC):
            # early activity under Design B2: elapsed time may belong to the same behaviour as the exposure (Section 5.4)
            r = [('cond', 'needs O1'), ('cond', 'see 5.4') if (D, c) == ('B2', 'early_activity') else ('ok', 'precedes')]
            r += [('ok', percent(P[m]['sign_stability_development']['marginal'][c]['sign_retention'])) for m in P]
            reversed_ = sign['fractional'][i] != sign['fixed'][i]
            for m in P:
                same = val[m][i] * val[m].mean() > 0
                assert same or reversed_   # no standard errors are saved for these contrasts; none is needed
                r.append(('bad' if reversed_ else 'ok', minus(val[m][i])))
            xr[D].append((lab, r))
    pan = [('OULAD, non-withdrawal', [loco(O[d]['loco']) for d in ('reference', 'landmark')])]
    pan += [(n, [loco(X[m]['designs'][d]['full_panel']['loco']) for m in ('fractional', 'fixed')]) for d, n in (('A', 'XES3G5M, Design A'), ('B2', 'XES3G5M, Design B2'))]
    W, H = 5.46, 6.17; fig = plt.figure(figsize=(W, H)); ax = fig.add_axes([0, 0, 1, 1]); ax.set_xlim(0, W); ax.set_ylim(H, 0); ax.axis('off')
    x0, cw, gap, rh = 1.42, .655, .055, .222; xs = [x0 + k * cw + (k // 2) * gap for k in range(6)]
    T = lambda x, y, s, size=8, **k: ax.text(x, y, s, fontsize=size, va='center', **k)

    def cell(x, y, w, st, t):
        f, c, s = ST[st]; ax.add_patch(plt.Rectangle((x + .012, y + .012), w - .024, rh - .024, fc=f, ec='none'))
        T(x + .05, y + rh / 2, s, 7, color=c); T(x + .155 + (w - .2) / 2, y + rh / 2, t, 7, color=c, ha='center')

    def head(y, lab, sub):
        T(.03, y + .10, lab, fontweight='bold'); [T(xs[k] + cw / 2, y + .10, sub[k % 2], 7, ha='center', color='#444444') for k in range(6)]
    y = .03; T(.03, y + .14, 'Control-level checks')
    for k, t in enumerate(['1. Control validity', '3a. Sign retained\nin bootstrap', '3b. Contrast after\norientation']): T(xs[2 * k] + cw, y + .14, t, ha='center', linespacing=1.05)
    y = .36; ax.plot([.03, W - .03], [y - .03] * 2, color='k', lw=.6)
    for lab, sub, block in (('OULAD', ('reference', 'landmark'), rows), ('XES3G5M, Design A', ('fractional', 'fixed'), xr['A']),
                            ('XES3G5M, Design B2', ('fractional', 'fixed'), xr['B2'])):
        head(y, lab, sub); y += .21
        for l, r in block:
            T(.03, y + rh / 2, l); [cell(xs[k], y, cw, *r[k]) for k in range(6)]; y += rh
        y += .07
    y += .05; ax.plot([.03, W - .03], [y] * 2, color='k', lw=.6); y += .05; w4, w5 = 1.0, .93; x5 = x0 + 2 * w4 + gap; x6 = x5 + w5 + gap; w6 = W - .03 - x6
    T(.03, y + .14, 'Panel-level checks'); T(x0 + w4, y + .14, '4. LOCO error, raw \u2192 after\n(agreement among controls)', ha='center', linespacing=1.05)
    T(x5 + w5 / 2, y + .14, '5. Transport\nargument', ha='center', linespacing=1.05); T(x6 + w6 / 2, y + .14, 'Decision', ha='center'); y += .33
    for j, (l, r) in enumerate(pan):
        if j < 2:
            [T(x0 + w4 * (k + .5), y + .08, t, 7, ha='center', color='#444444') for k, t in enumerate(('reference', 'landmark') if j == 0 else ('fractional', 'fixed'))]; y += .18
        T(.03, y + rh / 2, l); [cell(x0 + w4 * k, y, w4, *r[k]) for k in range(2)]; cell(x5, y, w5, 'bad', 'none'); T(x6 + w6 / 2, y + rh / 2, 'no correction', 7, ha='center'); y += rh + (.05 if j == 0 else 0)
    y += .13
    for x, (st, t) in zip((.03, 1.62, 3.45), (('ok', 'passed'), ('cond', 'unresolved'), ('bad', 'failed'))):
        f, c, s = ST[st]; ax.add_patch(plt.Rectangle((x, y), .2, .16, fc=f, ec='none')); T(x + .1, y + .08, s, 7, color=c, ha='center'); T(x + .27, y + .08, t, 7)
    fig.savefig(path, dpi=600); plt.close(fig)


def figure_a1(s, path):
    fig, ax = plt.subplots(1, 2, figsize=(5.34, 2.75), sharey=True, layout='constrained'); g, b = '#6F7B85', '#24648D'
    for a, (r, c) in zip(ax, (('loco_raw', 'loco_cor'), ('raw_rmse', 'cor_rmse'))):
        a.plot(s.c2, s[r], '-s', color=g, ms=3.5, lw=1.3); a.plot(s.c2, s[c], '-o', color=b, ms=3.5, lw=1.8)
        a.set_xlim(-.05, 1.25); a.set_ylim(0, .34); a.set_xticks([0, .2, .4, .6, .8, 1.0, 1.2]); a.spines[['top', 'right']].set_visible(False)
    for a, x, y, t, c in ((0, .62, .268, 'before', '#4C565E'), (0, 1.2, .040, 'after', b), (1, 1.2, .075, 'before', '#4C565E'), (1, .72, .188, 'after', b)): ax[a].text(x, y, t + ' subtraction', color=c, fontsize=8, ha='right')
    for a, l, t in zip(ax, 'ab', ('Control-to-control error (LOCO)', 'Error for the target')): a.set_title(t, fontsize=9, loc='left'); a.text(-.24 if l == 'a' else -.1, 1.05, l, transform=a.transAxes, fontweight='bold', fontsize=10)
    ax[0].set_ylabel('RMSE (risk difference)'); fig.supxlabel('Loading of the controls on a factor that does not affect the target', fontsize=9)
    fig.savefig(path, dpi=600); plt.close(fig)


if __name__ == '__main__':
    a = sys.argv[1:] + ['results/real_data', 'results/interval_validity', 'results/figure'][len(sys.argv) - 1:]
    plt.rcParams.update({'font.family': 'DejaVu Sans', 'xtick.labelsize': 7.5, 'ytick.labelsize': 7.5, 'axes.labelsize': 9})
    load = lambda n, k: json.load(open(Path(a[0]) / n, encoding='utf-8'))[k]
    Path(a[2]).mkdir(parents=True, exist_ok=True)
    figure3(load('oulad_reanalysis.json', 'designs'), load('xes_reanalysis.json', 'modes'), Path(a[2]) / 'figure3_protocol.png')
    figure_a1(pd.read_csv(Path(a[1]) / 'sweep_control_only.csv'), Path(a[2]) / 'figureA1_loco_vs_target.png')
