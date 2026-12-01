"""Predict the AQI category from a current backend JSON report."""
import argparse
import json
from pathlib import Path

import joblib
import pandas as pd

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--input",
        default=str(ROOT / "backend" / "collected_data.json"),
        help="Path to a JSON report in the project's nested backend format",
    )
    args = parser.parse_args()

    bundle_path = HERE / "air_quality_model.joblib"
    if not bundle_path.exists():
        raise SystemExit("Model file not found. Run: python ml_model/train_model.py")

    with open(args.input, "r", encoding="utf-8") as f:
        report = json.load(f)

    air = report.get("air_quality") or {}
    weather = report.get("weather") or {}
    bundle = joblib.load(bundle_path)
    features = bundle["features"]
    values = {name: air.get(name, weather.get(name)) for name in features}
    X = pd.DataFrame([values]).apply(pd.to_numeric, errors="coerce")

    model = bundle["model"]
    prediction = model.predict(X)[0]
    print("Predicted air-quality category:", prediction)
    if hasattr(model, "predict_proba"):
        probabilities = model.predict_proba(X)[0]
        classes = model.named_steps["classifier"].classes_
        confidence = max(probabilities)
        print(f"Model confidence for predicted category: {confidence:.1%}")
        print("Class probabilities:")
        for label, probability in sorted(zip(classes, probabilities), key=lambda x: -x[1]):
            print(f"  {label}: {probability:.1%}")
    print("Note: this is a prototype prediction, not medical advice.")

if __name__ == "__main__":
    main()
