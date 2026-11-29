# Video numerical verification

All values below were verified directly against the repository or the existing
saved CSV artifacts.

| Annotation | Source |
|---|---|
| 2,394 pilot observations | `data/frrp_baseline_pilot_v0_1.csv` |
| 2005–2016 | Source CSV `Date_Year` |
| Mean bleaching 15.3055% | Direct calculation from source CSV |
| Median bleaching 10.26% | Direct calculation from source CSV |
| Q1 4.3125%; Q3 20.4% | Direct calculation from source CSV |
| Range 0–100% | Direct calculation from source CSV |
| 2,201 training observations | `data/modeling/train_v1.csv` |
| 193 test observations | `data/modeling/test_v1.csv` |
| 22 overlapping `Site_ID` values | `src/prepare_dataset.py` and split metadata |
| Median baseline MAE 7.3684 | `reports/model_comparison_v1.csv` |
| Linear Regression MAE 9.0416 | `reports/model_comparison_v1.csv` |
| Random Forest v1 MAE 9.7521 | `reports/model_comparison_v1.csv` |
| Actual/predicted rows | `data/modeling/model_predictions_v1.csv` matched to `test_v1.csv` |
| Baseline mean fold MAE 13.9795 | `reports/time_aware_validation_summary_v1.csv` |
| RF-2 mean fold MAE 12.6002 | `reports/time_aware_validation_summary_v1.csv` |
| RF-2 wins one of three folds | `reports/time_aware_validation_v1.md` |
| `ClimSST = 262.15` in 187 observations | Source CSV and preparation report |
| Six 2016 observations above 30% | Direct calculation from 2016 test rows |

Residuals use `actual - predicted` from the saved prediction artifact.
The actual-versus-predicted plot uses all 193 test observations.

## Rendering limitations

The implementation uses 2D Manim scenes only. No 3D, stock footage, model
retraining, or application screenshots are included.

## Deviations and rationale

- The corrected preview duration is 99.46 seconds.
- Feature-importance context is not added as a separate scene. The approved
  100-second storyboard prioritizes actual predictions and validation, and the
  repository already classifies feature importance as impurity-based and
  non-causal.
- The Streamlit application scene is omitted exactly because the approved
  implementation direction does not require unreliable screenshot capture.
