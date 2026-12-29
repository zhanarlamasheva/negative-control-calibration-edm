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
| full_panel | +0.443 | +0.230 | [+0.064, +0.395] | [+0.192, +0.267] | 0.225→0.097 | 0.208→0.113 | 1/4, 1/4 |
| without_accuracy_and_ability | +0.443 | +0.240 | [-0.042, +0.522] | [+0.199, +0.281] | 0.227→0.203 | 0.210→0.223 | 2/2, 2/2 |

Proxy-sign retention (development common support): late_accuracy +0.507 (1.000), early_accuracy +0.744 (1.000), early_ability +0.775 (1.000), early_activity +0.020 (0.922), early_concept_diversity +0.177 (1.000)

### Design B2

- development_after_design_filter: 4782
- holdout_after_design_filter: 1194
- development_common_support: 4782
- holdout_common_support: 1194

| Panel | Raw | Corrected | MoM interval | Cov. interval | LOCO dev raw→corr | LOCO holdout raw→corr | Excl. 0 (dev/hold) |
|---|---|---|---|---|---|---|---|
| full_panel | -0.006 | +0.061 | [-0.088, +0.211] | [+0.036, +0.086] | 0.095→0.088 | 0.059→0.052 | 1/4, 1/4 |
| without_accuracy_and_ability | -0.006 | +0.100 | [-0.109, +0.308] | [+0.070, +0.129] | 0.130→0.151 | 0.079→0.100 | 2/2, 2/2 |

Proxy-sign retention (development common support): late_accuracy +0.529 (1.000), early_accuracy +0.748 (1.000), early_ability +0.776 (1.000), early_activity +0.014 (0.836), early_concept_diversity +0.135 (1.000)
