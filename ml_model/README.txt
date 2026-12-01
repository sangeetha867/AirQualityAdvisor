AIR QUALITY ML + SHAP STARTER

These files are intended for:
  project-root/
    backend/
    ml_model/
      train_model.py
      predict.py
      explain.py
      requirements.txt
      README.txt

The data collector in backend/data_collection.py appends readings to
historical_data.jsonl in the project root. Each line should be one JSON object
with nested air_quality and weather objects.

IMPORTANT DATA LIMITATION
- The ZIP currently contains a sample report, not historical_data.jsonl.
- Training requires at least 30 usable readings and at least two AQI categories.
- The target category is derived from air_quality.us_aqi using the US AQI bands.
- us_aqi is intentionally NOT used as an input feature, to avoid directly
  teaching the model the answer.
- This is a classroom prototype. A real evaluation needs a larger, varied,
  representative dataset and a careful time-based test split.

WINDOWS COMMANDS
Run these from the project root (the folder containing backend and ml_model):

1. Install dependencies:
   py -m pip install -r ml_model/requirements.txt

2. Train after historical_data.jsonl has been created:
   py ml_model/train_model.py

3. Predict using the sample backend JSON:
   py ml_model/predict.py

4. Explain the prediction with SHAP:
   py ml_model/explain.py

If training says historical_data.jsonl is missing or too small, that is expected
until enough readings have been collected. Do not claim the model is trained
or report made-up accuracy values.

For a live API report, save its JSON response to a file and run:
   py ml_model/predict.py --input path\to\live_report.json
   py ml_model/explain.py --input path\to\live_report.json
