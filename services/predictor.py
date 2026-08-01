import joblib
import pandas as pd
import numpy as np

_model_data = None

def load_model():
    global _model_data
    if _model_data is None:
        _model_data = joblib.load("ml/diabetes_xgb_model.pkl")
    return _model_data

def _safe_float_conversion(value):
    try:
        return float(value) if value is not None else np.nan
    except ValueError:
        return np.nan

def _safe_int_conversion(value):
    try:
        return int(value) if value is not None else np.nan
    except ValueError:
        return np.nan

def predict_diabetes(data: dict) -> dict:
    model_data = load_model()
    pipeline  = model_data["pipeline"]
    threshold = model_data["threshold"]

    df = pd.DataFrame([{
        "gender":              data["gender"],
        "age":                 _safe_float_conversion(data["age"]),
        "hypertension":        _safe_int_conversion(data["hypertension"]),
        "heart_disease":       _safe_int_conversion(data["heart_disease"]),
        "smoking_history":     data["smoking_history"],
        "bmi":                 _safe_float_conversion(data["bmi"]),
        "HbA1c_level":         _safe_float_conversion(data["HbA1c_level"]),
        "blood_glucose_level": _safe_int_conversion(data["blood_glucose_level"]),
    }])

    proba      = pipeline.predict_proba(df)[0][1]
    prediction = int(proba >= threshold)
    label      = "Diabetic" if prediction == 1 else "Healthy"
    confidence = round(float(proba) * 100 if prediction == 1 else (1 - float(proba)) * 100, 2)

    return {"diagnosis": label, "confidence": confidence}
