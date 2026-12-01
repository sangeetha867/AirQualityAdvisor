"""Train an air-quality category classifier from backend historical JSONL data."""
import json
from pathlib import Path

import joblib
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.impute import SimpleImputer
from sklearn.metrics import accuracy_score, classification_report
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline

ROOT = Path(__file__).resolve().parents[1]
DATA_FILE = ROOT / "historical_data.jsonl"
MODEL_FILE = Path(__file__).resolve().parent / "air_quality_model.joblib"

FEATURES = [
    "pm2_5", "pm10", "carbon_monoxide", "nitrogen_dioxide",
    "sulphur_dioxide", "ozone", "temperature_2m",
    "relative_humidity_2m", "wind_speed_10m",
]

def category_from_us_aqi(aqi):
    """US AQI category bands used by this project."""
    if aqi is None:
        return None
    if aqi <= 50:
        return "Good"
    if aqi <= 100:
        return "Moderate"
    if aqi <= 150:
        return "Unhealthy for Sensitive Groups"
    if aqi <= 200:
        return "Unhealthy"
    if aqi <= 300:
        return "Very Unhealthy"
    return "Hazardous"

def flatten_record(record):
    air = record.get("air_quality") or {}
    weather = record.get("weather") or {}
    row = {name: air.get(name) for name in FEATURES if name in air}
    for name in FEATURES:
        if name in weather:
            row[name] = weather.get(name)
    aqi = air.get("us_aqi")
    row["target"] = category_from_us_aqi(aqi)
    return row

def main():
    if not DATA_FILE.exists():
        raise SystemExit(
            f"Historical data not found: {DATA_FILE}\n"
            "Run the data collector/scheduler first. It writes one JSON record per line."
        )

    records = []
    with DATA_FILE.open("r", encoding="utf-8") as f:
        for line_number, line in enumerate(f, start=1):
            if not line.strip():
                continue
            try:
                records.append(flatten_record(json.loads(line)))
            except json.JSONDecodeError:
                print(f"Skipping invalid JSON on line {line_number}.")

    df = pd.DataFrame(records)
    if "target" not in df:
        raise SystemExit("No AQI values found. Expected air_quality.us_aqi in each record.")
    df = df.dropna(subset=["target"])
    if len(df) < 30:
        raise SystemExit(
            f"Only {len(df)} usable readings found. Collect more readings before training "
            "(the 30-row minimum is a basic demo safeguard, not a scientific threshold)."
        )

    X = df[FEATURES].apply(pd.to_numeric, errors="coerce")
    y = df["target"]
    if y.nunique() < 2:
        raise SystemExit(
            "Only one AQI category is present. Collect readings covering more than one "
            "category before evaluating a classifier."
        )

    counts = y.value_counts()
    stratify = y if counts.min() >= 2 else None
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.25, random_state=42, stratify=stratify
    )

    model = Pipeline([
        ("imputer", SimpleImputer(strategy="median")),
        ("classifier", RandomForestClassifier(
            n_estimators=200, random_state=42, class_weight="balanced"
        )),
    ])
    model.fit(X_train, y_train)
    predictions = model.predict(X_test)

    print(f"Usable readings: {len(df)}")
    print(f"Features: {', '.join(FEATURES)}")
    print(f"Accuracy on held-out readings: {accuracy_score(y_test, predictions):.3f}")
    print(classification_report(y_test, predictions, zero_division=0))

    joblib.dump({"model": model, "features": FEATURES}, MODEL_FILE)
    print(f"Saved model to: {MODEL_FILE}")

    print(
        "\nImportant: target categories are derived from US AQI breakpoints. "
        "US AQI itself is deliberately excluded from model inputs to avoid "
        "direct target leakage. This is a classroom prototype, not a validated "
        "health or medical prediction system."
    )

if __name__ == "__main__":
    main()
