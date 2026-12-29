# XES3G5M re-analysis

## Source and cleaning

- source: XES3G5M/question_level/train_valid_sequences_quelevel.csv
- sha256: 52bb050fbdb3f35cab3fe9e50f58d258d0e8e1794231f9b9026416917166ec83
- source_rows: 30965
- users: 14453
- padding_or_invalid_removed: 1746626
- duplicate_events_removed: 45472
- conflicting_event_keys: 662

## Windows: fractional

- eligible: 14453
- sampled: 6000
- development: 4800
- holdout: 1200

### Design A

- development_after_design_filter: 4800
- holdout_after_design_filter: 1200
- development_common_support: 4592
- holdout_common_support: 1158

| Panel | Raw | Corrected | MoM interval | Cov. interval | LOCO dev raw→corr | LOCO holdout raw→corr | Excl. 0 (dev/hold) |
|---|---|---|---|---|---|---|---|
| full_panel | +0.443 | +0.178 | [+0.082, +0.274] | [+0.140, +0.216] | 0.268→0.055 | 0.253→0.060 | 0/4, 0/4 |
| without_accuracy_and_ability | +0.443 | +0.137 | [+0.101, +0.173] | [+0.096, +0.178] | 0.306→0.002 | 0.293→0.013 | 0/2, 0/2 |

Proxy-sign retention (development common support): late_accuracy +0.507 (1.000), early_accuracy +0.744 (1.000), early_ability +0.775 (1.000), early_activity +0.227 (1.000), early_concept_diversity +0.177 (1.000)

### Design B2

- development_after_design_filter: 4782
- holdout_after_design_filter: 1194
- development_common_support: 4782
- holdout_common_support: 1194

| Panel | Raw | Corrected | MoM interval | Cov. interval | LOCO dev raw→corr | LOCO holdout raw→corr | Excl. 0 (dev/hold) |
|---|---|---|---|---|---|---|---|
| full_panel | -0.006 | +0.021 | [-0.004, +0.045] | [-0.005, +0.046] | 0.028→0.012 | 0.042→0.019 | 0/4, 0/4 |
| without_accuracy_and_ability | -0.006 | +0.018 | [-0.006, +0.043] | [-0.012, +0.048] | 0.026→0.012 | 0.052→0.029 | 0/2, 0/2 |

Proxy-sign retention (development common support): late_accuracy +0.529 (1.000), early_accuracy +0.748 (1.000), early_ability +0.776 (1.000), early_activity +0.185 (1.000), early_concept_diversity +0.135 (1.000)

## Windows: fixed

- eligible: 14453
- sampled: 6000
- development: 4800
- holdout: 1200

### Design A

- development_after_design_filter: 4800
- holdout_after_design_filter: 1200
- development_common_support: 4791
- holdout_common_support: 1200

| Panel | Raw | Corrected | MoM interval | Cov. interval | LOCO dev raw→corr | LOCO holdout raw→corr | Excl. 0 (dev/hold) |
|---|---|---|---|---|---|---|---|
| full_panel | +0.366 | +0.351 | [+0.195, +0.507] | [+0.312, +0.390] | 0.070→0.091 | 0.075→0.099 | 0/4, 0/4 |
| without_accuracy_and_ability | +0.366 | +0.418 | [+0.383, +0.453] | [+0.370, +0.466] | 0.052→0.008 | 0.079→0.044 | 0/2, 0/2 |

Proxy-sign retention (development common support): late_accuracy +0.464 (1.000), early_accuracy +0.751 (1.000), early_ability +0.792 (1.000), early_activity -0.055 (1.000), early_concept_diversity -0.055 (1.000)

### Design B2

- development_after_design_filter: 4329
- holdout_after_design_filter: 1080
- development_common_support: 4329
- holdout_common_support: 1080

| Panel | Raw | Corrected | MoM interval | Cov. interval | LOCO dev raw→corr | LOCO holdout raw→corr | Excl. 0 (dev/hold) |
|---|---|---|---|---|---|---|---|
| full_panel | +0.011 | +0.068 | [-0.173, +0.310] | [+0.039, +0.098] | 0.121→0.142 | 0.123→0.151 | 1/4, 1/4 |
| without_accuracy_and_ability | +0.011 | +0.094 | [-0.308, +0.496] | [+0.057, +0.131] | 0.167→0.290 | 0.171→0.297 | 2/2, 2/2 |

Proxy-sign retention (development common support): late_accuracy +0.471 (1.000), early_accuracy +0.758 (1.000), early_ability +0.793 (1.000), early_activity -0.056 (1.000), early_concept_diversity -0.056 (1.000)
