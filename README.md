# When can negative controls correct bias in educational data mining?

Code, saved outputs and simulations for the article
*When Can Negative Controls Correct Bias in Educational Data Mining? Conditions, Diagnostics and Limits of Sign-Aware Calibration*
(manuscript under review).

The repository contains no student records. OULAD and XES3G5M must be obtained from their original publishers.

## Data

| Dataset | Files used | Where to put them |
|---|---|---|
| OULAD | `studentInfo.csv`, `studentRegistration.csv`, `courses.csv`, `assessments.csv`, `studentAssessment.csv`, `vle.csv`, `studentVle.csv` | any folder, passed as `--data` |
| XES3G5M | `question_level/train_valid_sequences_quelevel.csv` (SHA-256 `52bb050f…66ec83`) | any path, passed as `--source` |

OULAD analyses use 5,859 of the 13,529 registrations of the 2013B and 2013J presentations: those with at least 10 distinct VLE days before the first deadline (6,893), then the 85% training part of a split stratified by final result (seed 42; rules in `code/data/oulad_loader.py`). `reanalysis_oulad.py` rebuilds this cohort from the raw files; `--cohort full` uses all 13,529 registrations.

Point estimates depend on the versions of `scikit-learn` (cross-fitting folds) and `xgboost` (trees) and on the platform. The versions behind `results/real_data/{oulad,xes}_reanalysis.json`, which hold the values in the article's tables, were not recorded. On Linux x86_64, none of eight tested combinations (scikit-learn 1.4 to 1.9, XGBoost 1.7 to 3.5) reproduces these files exactly. `results/real_data/recorded_versions/` repeats both analyses with the versions in `requirements-lock.txt` (Table A8): the OULAD contrasts differ by at most 0.020 and the XES3G5M contrasts by at most 0.004, with the same cohort counts, the same control orientations and the same direction of every change in LOCO error. The re-analysis scripts now write the versions into their output.

## Environment

Python 3.10+ with `numpy`, `pandas`, `scipy`, `scikit-learn`, `xgboost` and `matplotlib` (see `requirements.txt`). `requirements-lock.txt` pins the versions used for the bootstrap analyses and Table A8. The interval-validity simulation also needs `gcc`.
All real-data scripts use seed 20260626; the sign bootstrap uses 2,000 student-cluster draws.

## Reproducing the real-data results

```bash
python code/analysis/reanalysis_oulad.py --data /path/to/OULAD --out results/real_data
python code/analysis/reanalysis_xes.py --source /path/to/train_valid_sequences_quelevel.csv --out results/real_data
python code/reporting/table4_drop_one.py results/real_data/oulad_reanalysis.json
# sensitivity: all registrations, full-pipeline bootstrap (over an hour), 40 cross-fitting splits
python code/analysis/reanalysis_oulad.py --data /path/to/OULAD --cohort full --out results/real_data/full_cohort
python code/analysis/pipeline_bootstrap.py oulad --data /path/to/OULAD --reps 500 --out results/real_data
python code/analysis/pipeline_bootstrap.py oulad --data /path/to/OULAD --splits 40 --out results/real_data
python code/analysis/pipeline_bootstrap.py xes --source /path/to/train_valid_sequences_quelevel.csv --reps 500 --out results/real_data
python code/analysis/pipeline_bootstrap.py xes --source /path/to/train_valid_sequences_quelevel.csv --splits 40 --out results/real_data
# Table A8: recorded library versions; elapsed-time definition of early activity under fractional windows
pip install -r requirements-lock.txt
python code/analysis/reanalysis_oulad.py --data /path/to/OULAD --out results/real_data/recorded_versions
python code/analysis/reanalysis_xes.py --source /path/to/train_valid_sequences_quelevel.csv --out results/real_data/recorded_versions
python code/analysis/reanalysis_xes.py --source /path/to/train_valid_sequences_quelevel.csv --modes fractional --activity elapsed --out results/real_data/xes_elapsed_activity
python code/analysis/revision_diagnostics.py results/real_data
python code/simulations/run_control_only_factor.py
python code/reporting/figure2_real_panels.py
python code/simulations/run_interval_validity.py --out results/interval_validity
python code/reporting/figures_revision.py results/real_data results/interval_validity results/figure
```

Each re-analysis script writes a JSON file with every reported number and a Markdown summary.
The JSON files used for the article are saved in `results/real_data/`. Do not use `--fast` for reported results.

## Where each number in the article comes from

| Article | Script | Output and fields |
|---|---|---|
| Table 2, OULAD rows; Section 4.1 | `reanalysis_oulad.py` | `oulad_reanalysis.json` → `designs.reference.{n_common_support, n_students, targets.*}` |
| Table 2, XES3G5M rows; Section 5.1 | `reanalysis_xes.py` | `xes_reanalysis.json` → `modes.{fractional,fixed}.designs.{A,B2}.{flow, full_panel.target}` |
| Table 3 | `reanalysis_oulad.py` | `designs.reference.sign_stability_common_support.{marginal, residualised}` |
| Section 4.2, stability rule (+0.140) | `reanalysis_oulad.py` | `designs.reference.stable_panel` |
| Table 4; Section 4.2 pseudo-target intervals | `table4_drop_one.py` | computed from `designs.reference.estimates` |
| Section 4.3 thresholds | `reanalysis_oulad.py` | `designs.reference.targets.not_withdrawn.{corrected, mom_ci}` |
| Section 4.4 text | `reanalysis_oulad.py` | `coding_audit`, `landmark_flow`, `designs.*.sign_stability_common_support.orientation_changes` |
| Table 5 | `reanalysis_oulad.py` | `designs.{reference, landmark, landmark_strict}` |
| Section 4.4 bootstrap; Table A5 | `pipeline_bootstrap.py` | `pipeline_bootstrap_oulad_{reference,landmark}.{csv,json}`, `repeated_crossfit_oulad_{reference,landmark}.csv` (also the coherence test over 40 fold assignments, column `coherence_p`) |
| Section 5.4 bootstrap; Table A7 | `pipeline_bootstrap.py` | `pipeline_bootstrap_xes_{fractional,fixed}_{A,B2}.{csv,json}`, `repeated_crossfit_xes_{fractional,fixed}_{A,B2}.csv` |
| Section 4.4 full sample; Table A6 | `reanalysis_oulad.py --cohort full` | `full_cohort/oulad_reanalysis.json` |
| Table A8 | both re-analysis scripts with `requirements-lock.txt` | `recorded_versions/`, `xes_elapsed_activity/` |
| Section 5.4, elapsed-time analysis | `reanalysis_xes.py --modes fractional --activity elapsed` | `xes_elapsed_activity/xes_reanalysis.json` |
| Table 6 | both re-analysis scripts | OULAD: `designs.reference.loco`; XES3G5M: `modes.fractional.designs.*.full_panel.loco` |
| Table 7; Section 5.3 | `run_xes3g5m_sensitivity.py` | console and saved JSON |
| Table 8; Section 5.4 | `reanalysis_xes.py` | `modes.fixed` |
| Section 5.2 cleaning counts | `reanalysis_xes.py` | `provenance` |
| Table 9 (binary simulation) | `code/simulations/run_binary_validation.py` | `results/binary_known_truth/summary.csv` (bias, RMSE, coverage and mean interval width; the script writes to `binary_results/` next to itself) |
| Table 10 (Gaussian stress test) | `code/simulations/run_experiments.py` | console |
| Table 11 (binary AIPW stress test) | `code/simulations/run_binary_stress.py` | `results/binary_results/` (seed 20261031) |
| Control-only factor scenario (Section 6.2, Table 9) | `code/simulations/run_control_only_factor.py` | `results/binary_known_truth/control_only_factor.csv` |
| Tables 12–13 (two-factor OULAD experiment) | `code/simulations/run_oulad_two_factors.py` | `results/oulad_two_factors/` |
| Figure 2 | `code/reporting/figure2_real_panels.py` | `results/figure/figure2_audit_summary.png`, from `results/binary_known_truth/` and both re-analysis JSON files |
| Section 3.7, Equation (12) check; Section 4.4 coherence test; Sections 5.2 and 5.4 decomposition | `code/analysis/revision_diagnostics.py` | console, computed from `results/real_data/*.json` |
| Tables A1–A2 | `code/analysis/revision_diagnostics.py` | console, computed from `results/real_data/*.json` |
| Section 6.6; Tables A3–A4 | `code/simulations/run_interval_validity.py`, `signpool_boot.c` | `results/interval_validity/` (seed 20261226) |
| Figure 3 and Figure A1 | `code/reporting/figures_revision.py` | `results/figure/figure3_protocol.png`, `results/figure/figureA1_loco_vs_target.png` |
| Other figures | `code/reporting/` | `results/figure/` |

## Repository structure

- `code/analysis/` — real-data analyses: re-analysis scripts, shared estimator (`nc_common.py`), XES3G5M sensitivity analysis.
- `code/simulations/` — known-truth, stress-test and semi-synthetic experiments.
- `code/reporting/` — table and figure generation.
- `code/data/`, `code/models/` — loaders and models from the larger project this work grew out of. Only `code/data/oulad_loader.py` is needed for the article: it defines the OULAD cohort.
- `results/real_data/` — saved re-analysis outputs used in the article.
- `results/binary_results/`, `results/oulad_two_factors/` — saved simulation outputs.
- `results/interval_validity/` — replication-level output and summaries of the interval-validity simulation.
- `results/figure/` — figures.

## Known limitations

- The re-analysis scripts are the sole source of OULAD and XES3G5M numbers in the article. An earlier pipeline built on processed inputs gave slightly different values (for example, 5,629 instead of 5,563 OULAD registrations on common support); those values are no longer reported.
- Several scripts in `code/reporting/` and `code/analysis/` (for example, `integrate_results.py` and `run_real_data_audit.py`) belong to that earlier pipeline and expect intermediate files that are not included.
- Real-data intervals in Tables 2–8 are nominal. The full-pipeline bootstrap in `code/analysis/pipeline_bootstrap.py` was run for both datasets (Tables A5 and A7). For XES3G5M it estimates the median thresholds and the item difficulties again in every resample. The analysed samples are taken as given. Use this script instead of `reanalysis_oulad.py --pipeline-boot N`, which lets copies of a resampled student fall into different cross-fitting folds.
