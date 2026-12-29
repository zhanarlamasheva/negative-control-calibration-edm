"""Figure 2: simulation performance (panels A and B) and real-panel diagnostics (panels C and D).

A: RMSE of the uncorrected and the sign-aware estimate in the five scenarios of Table 9, true effect zero.
B: coverage of the nominal 95% sign-aware MoM interval in the same scenarios, with 95% Monte Carlo intervals.
C: OULAD marginal proxy-sign correlations with 95% cluster-bootstrap intervals
   (reference design, common support).
D: leave-one-control-out null-reference RMSE in development data, before and after subtraction, for the
   OULAD reference design and for XES3G5M (full panels) with fractional and with fixed windows.

Usage:
  python code/reporting/figure2_real_panels.py [results/real_data] [results/binary_known_truth] [out.png]
"""
import json, sys
from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

SCENARIOS = {'matched': 'Matched', 'different_magnitudes': 'Different magnitudes', 'incompatible_factors': 'Incompatible factors',
             'control_only_factor': 'Control-only factor', 'no_confounding': 'No confounding'}
LABELS = {'disability': 'Declared disability', 'male': 'Male indicator', 'age_35_plus': 'Age 35+',
          'higher_education': 'Higher education', 'imd_50_plus': 'IMD 50+', 'previous_attempts': 'Previous attempts'}
GREY, BLUE, RED = '#8795A1', '#24648D', '#B5492B'
W, H = 5.46, 4.5


def simulation(folder):
    """RMSE and coverage at a true effect of zero, one row per scenario."""
    a = pd.read_csv(Path(folder) / 'summary.csv'); b = pd.read_csv(Path(folder) / 'control_only_factor.csv')
    t = pd.concat([a, b[b.scenario == 'control_only_factor']]); t = t[t.alpha == 0]
    n = 500   # replications per scenario
    pick = lambda m, v: t[t.method == m].set_index('scenario')[v].reindex(SCENARIOS)
    c = pick('sign_mom', 'coverage')
    return pd.DataFrame(dict(raw=pick('uncalibrated', 'rmse'), signed=pick('sign_mom', 'rmse'), coverage=c, mcse=np.sqrt(c * (1 - c) / n)))


def pairs(ax, y, raw, after, labels):
    h = .36
    ax.barh(y - h / 2, raw, h, color=GREY, label='before subtraction'); ax.barh(y + h / 2, after, h, color=BLUE, label='after subtraction')
    ax.set_yticks(y, labels); ax.tick_params(axis='y', length=0); ax.set_ylim(len(y) - .45, -.55)


def main(real, sim, out):
    o = json.load(open(Path(real) / 'oulad_reanalysis.json', encoding='utf-8'))['designs']['reference']
    x = json.load(open(Path(real) / 'xes_reanalysis.json', encoding='utf-8'))['modes']
    s = simulation(sim)
    fig = plt.figure(figsize=(W, H)); box = lambda l, b, w, h: fig.add_axes([l / W, b / H, w / W, h / H])
    a, b, c, d = box(1.18, 2.72, 1.92, 1.45), box(3.42, 2.72, 1.92, 1.45), box(1.18, .42, 1.42, 1.5), box(4.0, .42, 1.34, 1.5)

    y = np.arange(len(s)); pairs(a, y, s.raw, s.signed, list(SCENARIOS.values())); a.set_xlabel('RMSE (risk difference)'); a.set_xlim(0, .37)
    b.barh(y, s.coverage, .5, color=BLUE, xerr=1.96 * s.mcse, error_kw=dict(lw=1, capsize=2)); b.set_yticks(y, [''] * len(y))
    b.tick_params(axis='y', length=0); b.set_ylim(a.get_ylim()); b.set_xlim(0, 1.05); b.set_xlabel('Coverage of the nominal 95% interval')
    b.axvline(.95, color=RED, lw=1, ls=(0, (4, 2)))
    for i in np.flatnonzero(s.coverage == 0): b.text(.02, i, '0', va='center', fontsize=7)

    m = o['sign_stability_common_support']['marginal']; k = np.arange(len(LABELS))
    p = np.array([m[v]['correlation'] for v in LABELS]); q = np.array([m[v]['ci95'] for v in LABELS])
    c.errorbar(p, k, xerr=np.abs(q.T - p), fmt='o', color=BLUE, ms=3.5, lw=1.2, capsize=2); c.axvline(0, color='#777777', lw=.8)
    c.set_yticks(k, list(LABELS.values())); c.tick_params(axis='y', length=0); c.set_ylim(len(k) - .5, -.5); c.set_xlabel('Marginal proxy correlation'); c.set_xlim(-.11, .21); c.set_xticks([-.1, 0, .1, .2])

    l = [('OULAD, reference', o['loco'])] + [(f'{n}, {w}', x[w]['designs'][g]['full_panel']['loco'])
                                            for g, n in (('A', 'XES3G5M A'), ('B2', 'XES3G5M B2')) for w in ('fractional', 'fixed')]
    pairs(d, np.arange(len(l)), [v['raw_rmse'] for _, v in l], [v['corrected_rmse'] for _, v in l], [n for n, _ in l])
    d.set_xlabel('Null-reference RMSE'); d.set_xlim(0, .29)

    for ax, t, left in ((a, 'A. Simulated RMSE, true effect zero', .03), (b, 'B. Simulated interval coverage', 3.42),
                        (c, 'C. OULAD sign stability', .03), (d, 'D. Null prediction, real panels', 2.76)):
        fig.text(left / W, ax.get_position().y1 + .08 / H, t, fontsize=8.5, va='bottom')
    h, n = a.get_legend_handles_labels(); a.legend(h, n, loc='lower right', bbox_to_anchor=(1.03, -.03), frameon=False, fontsize=7, handlelength=1.1, borderaxespad=0.2)
    fig.savefig(out, dpi=600); return fig


if __name__ == '__main__':
    v = sys.argv[1:] + ['results/real_data', 'results/binary_known_truth', 'results/figure/figure2_audit_summary.png'][len(sys.argv) - 1:]
    plt.rcParams.update({'font.family': 'DejaVu Sans', 'font.size': 7.5, 'axes.labelsize': 7.5, 'xtick.labelsize': 7, 'ytick.labelsize': 7.5,
                         'axes.spines.top': False, 'axes.spines.right': False, 'axes.linewidth': .7, 'xtick.major.width': .7})
    plt.close(main(*v))
