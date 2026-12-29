# OULAD re-analysis

## Exposure coding audit (manuscript definition)

- registrations: 5859
- on_time_non_banked: 4690
- on_time_banked: 32
- late_submission: 943
- no_submission: 194
- no_submission_withdrew_before_deadline: 79
- withdrew_before_deadline_any: 87
- withdrew_before_deadline_coded_T0: 81
- registered_after_deadline: 0
- banked_any: 32
- early_submitters: 3721
- early_submitters_with_clicks_after_submission: 1727
- median_share_of_window_clicks_after_submission: 0.0
- coding_in_manuscript: T=1 if the first assessment was submitted on or before its deadline (banked included); late, missing and withdrawn-before-deadline registrations coded T=0

## Landmark sample flow

- all: 5859
- registered_by_L: 5857
- not_withdrawn_by_L: 5794
- not_banked: 5763
- not_submitted_by_L: 5292
- strict_no_withdrawal_before_deadline: 5270

## Design: reference (n = 5859, common support = 5581)

| Target | Raw [95% CI] | Corrected | MoM interval | Covariance interval (fixed signs) |
|---|---|---|---|---|
| not_withdrawn | +0.163 [+0.116, +0.210] | +0.151 | [+0.067, +0.236] | [+0.102, +0.201] |
| successful_completion | +0.278 [+0.226, +0.329] | +0.266 | [+0.179, +0.353] | [+0.213, +0.319] |

LOCO null prediction: raw RMSE 0.041, corrected RMSE 0.047, intervals excluding zero 1/6

| Variable | Marginal r | Retention | Residualised r | Retention |
|---|---|---|---|---|
| not_withdrawn | +0.063 | 1.000 | +0.062 | 1.000 |
| successful_completion | +0.114 | 1.000 | +0.112 | 1.000 |
| disability | -0.021 | 0.922 | -0.017 | 0.877 |
| male | +0.156 | 1.000 | +0.155 | 1.000 |
| age_35_plus | +0.125 | 1.000 | +0.125 | 1.000 |
| higher_education | +0.032 | 0.996 | +0.024 | 0.964 |
| imd_50_plus | +0.017 | 0.904 | +0.025 | 0.972 |
| previous_attempts | -0.041 | 1.000 | -0.036 | 1.000 |

Orientation changes for not_withdrawn: any control flips in 0.167 of draws; signed estimate (sign uncertainty only) 95% range [+0.151, +0.167]

Orientation changes for successful_completion: any control flips in 0.167 of draws; signed estimate (sign uncertainty only) 95% range [+0.266, +0.281]

Stable panel (retention >= 0.95): male, age_35_plus, higher_education, previous_attempts
- not_withdrawn: corrected +0.159, MoM [+0.059, +0.259], covariance [+0.107, +0.211]
- successful_completion: corrected +0.273, MoM [+0.171, +0.375], covariance [+0.219, +0.328]

## Design: landmark (n = 5292, common support = 5168)

| Target | Raw [95% CI] | Corrected | MoM interval | Covariance interval (fixed signs) |
|---|---|---|---|---|
| not_withdrawn | +0.133 [+0.085, +0.181] | +0.125 | [+0.043, +0.207] | [+0.074, +0.176] |
| successful_completion | +0.301 [+0.249, +0.352] | +0.293 | [+0.209, +0.377] | [+0.240, +0.345] |

LOCO null prediction: raw RMSE 0.038, corrected RMSE 0.045, intervals excluding zero 2/6

| Variable | Marginal r | Retention | Residualised r | Retention |
|---|---|---|---|---|
| not_withdrawn | +0.048 | 1.000 | +0.041 | 0.999 |
| successful_completion | +0.098 | 1.000 | +0.091 | 1.000 |
| disability | -0.010 | 0.778 | -0.004 | 0.602 |
| male | +0.136 | 1.000 | +0.134 | 1.000 |
| age_35_plus | +0.123 | 1.000 | +0.122 | 1.000 |
| higher_education | +0.034 | 0.997 | +0.027 | 0.979 |
| imd_50_plus | +0.011 | 0.795 | +0.021 | 0.929 |
| previous_attempts | -0.041 | 0.997 | -0.026 | 0.974 |

Orientation changes for not_withdrawn: any control flips in 0.382 of draws; signed estimate (sign uncertainty only) 95% range [+0.124, +0.133]

Orientation changes for successful_completion: any control flips in 0.382 of draws; signed estimate (sign uncertainty only) 95% range [+0.291, +0.300]

Stable panel (retention >= 0.95): male, age_35_plus, higher_education, previous_attempts
- not_withdrawn: corrected +0.126, MoM [+0.023, +0.228], covariance [+0.071, +0.180]
- successful_completion: corrected +0.293, MoM [+0.190, +0.397], covariance [+0.238, +0.349]

## Design: landmark_strict (n = 5270, common support = 5130)

| Target | Raw [95% CI] | Corrected | MoM interval | Covariance interval (fixed signs) |
|---|---|---|---|---|
| not_withdrawn | +0.125 [+0.077, +0.173] | +0.123 | [+0.044, +0.202] | [+0.072, +0.174] |
| successful_completion | +0.269 [+0.211, +0.326] | +0.266 | [+0.182, +0.351] | [+0.206, +0.327] |

LOCO null prediction: raw RMSE 0.037, corrected RMSE 0.045, intervals excluding zero 1/6

| Variable | Marginal r | Retention | Residualised r | Retention |
|---|---|---|---|---|
| not_withdrawn | +0.049 | 1.000 | +0.043 | 0.999 |
| successful_completion | +0.096 | 1.000 | +0.090 | 1.000 |
| disability | -0.008 | 0.727 | -0.001 | 0.559 |
| male | +0.129 | 1.000 | +0.127 | 1.000 |
| age_35_plus | +0.128 | 1.000 | +0.127 | 1.000 |
| higher_education | +0.038 | 0.998 | +0.030 | 0.987 |
| imd_50_plus | +0.014 | 0.850 | +0.024 | 0.957 |
| previous_attempts | -0.044 | 1.000 | -0.029 | 0.989 |

Orientation changes for not_withdrawn: any control flips in 0.372 of draws; signed estimate (sign uncertainty only) 95% range [+0.113, +0.134]

Orientation changes for successful_completion: any control flips in 0.372 of draws; signed estimate (sign uncertainty only) 95% range [+0.257, +0.278]

Stable panel (retention >= 0.95): male, age_35_plus, higher_education, previous_attempts
- not_withdrawn: corrected +0.123, MoM [+0.034, +0.212], covariance [+0.069, +0.178]
- successful_completion: corrected +0.267, MoM [+0.172, +0.361], covariance [+0.205, +0.329]
