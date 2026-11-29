import json
import joblib
import pandas as pd
from django.conf import settings

ARTIFACTS = settings.BASE_DIR / "ml" / "artifacts"

# loaded once when Django starts, not on every request
MODEL = joblib.load(ARTIFACTS / "model.joblib")
META = json.loads((ARTIFACTS / "model_meta.json").read_text())
FEATURES = META["features"]


def predict_probability(data: dict) -> float:
    """Takes raw form values, returns approval probability (0 to 1)."""
    row = pd.DataFrame([data])[FEATURES]
    return float(MODEL.predict_proba(row)[0][1])


def out_of_range_fields(data: dict) -> list:
    """Fields outside the range the model was trained on."""
    flagged = []
    for field, (low, high) in META["train_ranges"].items():
        if field in data and not (low <= float(data[field]) <= high):
            flagged.append(field)
    return flagged