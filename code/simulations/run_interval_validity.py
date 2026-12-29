"""Interval validity when signs are estimated or transport fails (Section 6.6, Tables A3 and A4, Figure A1 data).

Compiles signpool_boot.c (needs gcc) and runs:
  1. seven scenarios, 1,000 samples each, 500 full-pipeline bootstrap resamples per sample  -> boot_<scenario>.csv
  2. a sweep of the loading on a control-only factor, 2,000 samples per point, no bootstrap -> sweep_control_only.csv
  3. a Gaussian experiment in which target and control biases are exchangeable              -> exchangeable_intervals.csv
The data-generating process and the two-fold logistic AIPW estimator are those of run_binary_validation.py;
the C estimator agrees with rb.aipw / rb.calibrate to 1e-8 on the same data set.

Usage: python code/simulations/run_interval_validity.py [--out results/interval_validity] [--reps 1000] [--boot 500]
Runtime of the full run is about 15 minutes on two cores. --summary-only rebuilds the summary from saved files.
"""
import argparse, io, subprocess
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import numpy as np
import pandas as pd
from scipy import stats

HERE = Path(__file__).resolve().parent; Z = 1.959963984540054; SEED = 20261226; K = 6
MULT = [.25, .5, .75, 1.25, 1.5, 1.75]; WEAK = [.15, .20, .25, .30, .35, .40]
# scenario: (proxy noise SD, treatment weights, target loadings, six control loadings)
SCEN = {'matched_strong': (1, (1, 0), (.8, 0), [(.8, 0)] * 6), 'matched_proxy8': (8, (1, 0), (.8, 0), [(.8, 0)] * 6),
        'matched_proxy16': (16, (1, 0), (.8, 0), [(.8, 0)] * 6), 'heterogeneous': (1, (1, 0), (.8, 0), [(.8 * m, 0) for m in MULT]),
        'different': (1, (1, 0), (.8, 0), [(1.6, 0)] * 6), 'weak': (1, (1, 0), (.8, 0), [(w, 0) for w in WEAK]),
        'control_only': (1, (1, 1), (.8, 0), [(.8, .8)] * 6)}


def call(exe, reps, boot, proxy_sd, w, ly, lc):
    a = [SEED, reps, boot, 0, proxy_sd, *w, *ly, *[v for p in lc for v in p]]
    return subprocess.run([str(exe), *map(str, a)], capture_output=True, text=True, check=True).stdout


def summary(out):
    rows = []
    for name in SCEN:
        d = pd.read_csv(out / f'boot_{name}.csv'); c = d['corr']
        bias = d[[f'b{k}' for k in range(1, 7)]].mean().mean()          # mean oriented control bias under correct signs
        S2 = (K / (K - 1)) * ((K - 1) / K * d.loco_cor) ** 2            # sample variance of the oriented contrasts
        wc = Z * d.se_cov; wm = Z * np.sqrt(d.seY ** 2 + d.spread ** 2)
        wp = stats.t.ppf(.975, K - 1) * np.sqrt(d.seY ** 2 + d.spread ** 2 + S2 / K)
        delta = abs(d.raw.mean() - bias); cov = lambda lo, hi: ((lo <= 0) & (0 <= hi)).mean()
        rows.append(dict(scenario=name, ratio=bias / d.raw.mean(), signed_bias=c.mean(), wrong_any=(d.n_wrong > 0).mean(),
                         loco_pass=(d.loco_cor < d.loco_raw).mean(), cov_c=cov(c - wc, c + wc), w_c=2 * wc.mean(),
                         cov_m=cov(c - wm, c + wm), w_m=2 * wm.mean(), cov_p=cov(c - wp, c + wp), w_p=2 * wp.mean(),
                         cov_b=cov(d.boot_lo, d.boot_hi), w_b=(d.boot_hi - d.boot_lo).mean(), delta=delta,
                         cov_tt=cov(c - wc - delta, c + wc + delta), w_tt=2 * (wc + delta).mean(),
                         cov_tl=cov(c - wc - d.maxloco, c + wc + d.maxloco), w_tl=2 * (wc + d.maxloco).mean()))
    t = pd.DataFrame(rows); t.to_csv(out / 'interval_validity.csv', index=False); print(t.round(3).T.to_string())


def exchangeable(out, reps=200000, sY=.025, sk=.020):
    rng = np.random.default_rng(SEED); rows = []
    for k in (4, 6, 10, 30):
        for h in (0., .024, .060):
            bY = .06 + h * rng.normal(size=reps); b = .06 + h * rng.normal(size=(reps, k))
            tY = bY + sY * rng.normal(size=reps); t = b + sk * rng.normal(size=(reps, k))
            S2 = t.var(1, ddof=1); h2 = np.maximum(0, S2 - sk ** 2); err = tY - t.mean(1)
            w1 = Z * np.sqrt(sY ** 2 + h2); w2 = stats.t.ppf(.975, k - 1) * np.sqrt(sY ** 2 + h2 + S2 / k)
            rows.append(dict(K=k, h=h, mom_cov=np.mean(abs(err) <= w1), mom_width=2 * w1.mean(), pred_cov=np.mean(abs(err) <= w2), pred_width=2 * w2.mean()))
    pd.DataFrame(rows).to_csv(out / 'exchangeable_intervals.csv', index=False)


def main():
    p = argparse.ArgumentParser(); p.add_argument('--out', default='results/interval_validity'); p.add_argument('--reps', type=int, default=1000)
    p.add_argument('--boot', type=int, default=500); p.add_argument('--sweep-reps', type=int, default=2000); p.add_argument('--summary-only', action='store_true')
    a = p.parse_args(); out = Path(a.out); out.mkdir(parents=True, exist_ok=True)
    if not a.summary_only:
        exe = out / 'signpool'
        subprocess.run(['gcc', '-O3', '-march=native', '-ffast-math', '-o', str(exe), str(HERE / 'signpool_boot.c'), '-lm'], check=True)
        exe = exe.resolve(); rows = []
        for c2 in (0, .1, .2, .3, .4, .5, .6, .8, 1.0, 1.2):
            d = pd.read_csv(io.StringIO(call(exe, a.sweep_reps, 0, 1, (1, 1), (.8, 0), [(.8, c2)] * 6)))
            rows.append(dict(c2=c2, raw_rmse=np.sqrt((d.raw ** 2).mean()), cor_rmse=np.sqrt((d['corr'] ** 2).mean()), raw_bias=d.raw.mean(),
                             cor_bias=d['corr'].mean(), loco_raw=d.loco_raw.mean(), loco_cor=d.loco_cor.mean(), loco_pass=(d.loco_cor < d.loco_raw).mean()))
        pd.DataFrame(rows).to_csv(out / 'sweep_control_only.csv', index=False)
        with ThreadPoolExecutor(2) as ex:
            for name, txt in ex.map(lambda n: (n, call(exe, a.reps, a.boot, *SCEN[n])), SCEN):
                (out / f'boot_{name}.csv').write_text(txt); print('done', name, flush=True)
        exchangeable(out)
    summary(out)


if __name__ == '__main__':
    main()
