# ReefGuard-ML Scientific Explainer Video

## Reproduce

Run from the repository root:

```bash
.venv/bin/python video_prepare.py
.venv/bin/manim -ql --fps 15 reefguard_video.py ReefGuardExplainer
.venv/bin/manim -qh --fps 30 reefguard_video.py ReefGuardExplainer
```

The low-quality preview is written below `media/videos/reefguard_video/480p15/`.
The high-quality export is written below `media/videos/reefguard_video/1080p60/` by Manim
unless the local render is changed. The approved target is 30 FPS.

## Source preparation

`video_prepare.py` reads only existing repository artifacts and writes
`video_data.json`. It validates:

- 2,394 pilot rows
- 193 test rows
- row-for-row alignment between test data and saved predictions
- saved 2016 MAE values
- required temporal-validation fold rows

It does not retrain models or write to datasets, models, predictions, metrics,
or reports.

## Scientific boundaries

The video presents the median baseline, Linear Regression and Random Forest v1
as an initial 2016 temporal test comparison. RF-2 is presented only as a
separate expanding-window validation candidate.

Residual plots show prediction errors. The video does not claim uncertainty
estimation. Feature importance is presented only as a model-specific
impurity-based chart and is not causal evidence.
