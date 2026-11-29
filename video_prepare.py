import csv
import json
from collections import Counter
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parent
PILOT_PATH = PROJECT_ROOT / "data" / "frrp_baseline_pilot_v0_1.csv"
TEST_PATH = PROJECT_ROOT / "data" / "modeling" / "test_v1.csv"
PREDICTIONS_PATH = PROJECT_ROOT / "data" / "modeling" / "model_predictions_v1.csv"
COMPARISON_PATH = PROJECT_ROOT / "reports" / "model_comparison_v1.csv"
VALIDATION_PATH = PROJECT_ROOT / "reports" / "time_aware_validation_summary_v1.csv"
IMPORTANCE_PATH = PROJECT_ROOT / "reports" / "random_forest_feature_importance_v1.csv"
OUTPUT_PATH = PROJECT_ROOT / "video_data.json"


def read_csv(path):
    with path.open("r", newline="", encoding="utf-8-sig") as source:
        return list(csv.DictReader(source))


def quantile(values, q):
    values = sorted(values)
    position = (len(values) - 1) * q
    lower = int(position)
    upper = min(lower + 1, len(values) - 1)
    fraction = position - lower
    return values[lower] * (1 - fraction) + values[upper] * fraction


def histogram(values, minimum, maximum, bin_count):
    width = (maximum - minimum) / bin_count
    counts = [0] * bin_count
    for value in values:
        index = int((value - minimum) / width)
        if index >= bin_count:
            index = bin_count - 1
        counts[index] += 1
    return [
        {"left": minimum + index * width, "right": minimum + (index + 1) * width, "count": count}
        for index, count in enumerate(counts)
    ]


pilot = read_csv(PILOT_PATH)
test = read_csv(TEST_PATH)
predictions = read_csv(PREDICTIONS_PATH)
comparison = read_csv(COMPARISON_PATH)
validation = read_csv(VALIDATION_PATH)
importance = read_csv(IMPORTANCE_PATH)

if len(pilot) != 2394:
    raise ValueError(f"Expected 2394 pilot observations, found {len(pilot)}")
if len(test) != 193:
    raise ValueError(f"Expected 193 test observations, found {len(test)}")
if len(predictions) != len(test):
    raise ValueError("Prediction and test row counts differ")

bleaching = [float(row["Percent_Bleached"]) for row in pilot]
test_actual = [float(row["Percent_Bleached"]) for row in test]
prediction_actual = [float(row["Actual Percent_Bleached"]) for row in predictions]
if test_actual != prediction_actual:
    raise ValueError("Saved prediction actual values are not aligned row-for-row with test_v1.csv")

year_counts = Counter(int(float(row["Date_Year"])) for row in pilot)
train_year_counts = {year: count for year, count in year_counts.items() if year < 2016}
test_year_counts = {year: count for year, count in year_counts.items() if year == 2016}

train_rows = [row for row in pilot if int(float(row["Date_Year"])) < 2016]
test_rows = [row for row in pilot if int(float(row["Date_Year"])) == 2016]
train_sites = {row["Site_ID"] for row in train_rows}
test_sites = {row["Site_ID"] for row in test_rows}

model_columns = {
    "Median Baseline": "Median baseline prediction",
    "Linear Regression": "Linear Regression prediction",
    "Random Forest v1": "Random Forest prediction",
}
prediction_series = {}
for model_name, column in model_columns.items():
    values = [float(row[column]) for row in predictions]
    if any(value != value for value in values):
        raise ValueError(f"{model_name} contains an invalid prediction")
    prediction_series[model_name] = values

comparison_by_model = {row["Model"]: row for row in comparison}
expected_comparison = {
    "Median Baseline": 7.368445595854923,
    "Linear Regression": 9.041619374581241,
    "Random Forest": 9.75212224210399,
}
for model_name, expected_mae in expected_comparison.items():
    actual_mae = float(comparison_by_model[model_name]["MAE"])
    if abs(actual_mae - expected_mae) > 1e-9:
        raise ValueError(f"Unexpected MAE for {model_name}: {actual_mae}")

validation_fold_rows = [
    row for row in validation
    if row["Fold"].startswith("Fold ")
]
fold_mae = {}
for row in validation_fold_rows:
    key = row["Fold"]
    fold_mae.setdefault(key, {})
    series_name = "Median Baseline" if row["Model"] == "Median Baseline" else row["Configuration"]
    fold_mae[key][series_name] = float(row["MAE"])

residuals = {}
for model_name, predicted in prediction_series.items():
    residuals[model_name] = [
        actual - estimate for actual, estimate in zip(test_actual, predicted)
    ]

mean_bleaching = sum(bleaching) / len(bleaching)
median_bleaching = quantile(bleaching, 0.5)
data = {
    "dataset": {
        "observations": len(pilot),
        "years": [min(year_counts), max(year_counts)],
        "year_counts": dict(sorted(year_counts.items())),
        "train_observations": len(train_rows),
        "test_observations": len(test_rows),
        "target_mean": mean_bleaching,
        "target_median": median_bleaching,
        "target_q1": quantile(bleaching, 0.25),
        "target_q3": quantile(bleaching, 0.75),
        "target_min": min(bleaching),
        "target_max": max(bleaching),
        "bleaching_histogram": histogram(bleaching, 0.0, 100.0, 20),
        "clim_sst_26215": sum(float(row["ClimSST"]) == 262.15 for row in pilot),
        "overlapping_sites": len(train_sites & test_sites),
        "high_bleaching_test_observations": sum(value > 30 for value in test_actual),
    },
    "predictions": {
        "actual": test_actual,
        "series": prediction_series,
    },
    "comparison": {
        "Median Baseline": float(comparison_by_model["Median Baseline"]["MAE"]),
        "Linear Regression": float(comparison_by_model["Linear Regression"]["MAE"]),
        "Random Forest v1": float(comparison_by_model["Random Forest"]["MAE"]),
    },
    "residuals": residuals,
    "temporal_validation": {
        "folds": fold_mae,
        "baseline_mean": 13.9795,
        "rf2_mean": 12.6002,
        "rf2_wins": 1,
    },
    "feature_importance": [
        {"feature": row["Feature"], "importance": float(row["Importance"])}
        for row in sorted(importance, key=lambda item: float(item["Importance"]), reverse=True)
    ],
}

OUTPUT_PATH.write_text(json.dumps(data, indent=2), encoding="utf-8")
print(f"Verified and prepared video data: {OUTPUT_PATH}")
