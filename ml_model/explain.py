"""Explain one prediction using SHAP TreeExplainer."""
import argparse
import json
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
import shap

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

    pipeline = bundle["model"]
    transformed = pipeline.named_steps["imputer"].transform(X)
    classifier = pipeline.named_steps["classifier"]
    predicted = pipeline.predict(X)[0]

    explainer = shap.TreeExplainer(classifier)
    shap_values = explainer.shap_values(transformed)

    classes = list(classifier.classes_)
    class_index = classes.index(predicted)

    # SHAP versions return either a list per class or a 3-D array.
    if isinstance(shap_values, list):
        contributions = np.asarray(shap_values[class_index])[0]
    else:
        values_array = np.asarray(shap_values)
        if values_array.ndim == 3:
            # Common layouts: (samples, features, classes) or (classes, samples, features)
            if values_array.shape[-1] == len(classes):
                contributions = values_array[0, :, class_index]
            elif values_array.shape[0] == len(classes):
                contributions = values_array[class_index, 0, :]
            else:
                raise SystemExit("Unexpected SHAP output shape; check installed SHAP version.")
        elif values_array.ndim == 2:
            contributions = values_array[0]
        else:
            raise SystemExit("Unexpected SHAP output format; check installed SHAP version.")

    print("Predicted category:", predicted)
    print("Largest feature contributions for this prediction:")
    ranked = sorted(zip(features, contributions), key=lambda item: abs(item[1]), reverse=True)
    for feature, contribution in ranked[:8]:
        direction = "pushes toward this category" if contribution > 0 else "pushes away from this category"
        print(f"  {feature}: {contribution:+.4f} ({direction})")

    print(
        "\nSHAP values describe how this model's features affect its output. "
        "They do not prove that a feature caused the air-quality condition."
    )

if __name__ == "__main__":
    main()
