from pathlib import Path
import numpy as np

MODEL_PATH = Path(__file__).parent.parent.parent / "model.joblib"


def _clamp(value, lo, hi):
    return max(lo, min(hi, value))


def _ph_risk(ph):
    if 6.5 <= ph <= 8.5:
        return 0.0
    if ph < 6.5:
        return _clamp((6.5 - ph) / 6.5 * 100, 0, 100)
    return _clamp((ph - 8.5) / 5.5 * 100, 0, 100)


def _tds_risk(tds):
    if tds <= 300:
        return 0.0
    if tds <= 600:
        return _clamp((tds - 300) / 300 * 50, 0, 50)
    return _clamp(50 + (tds - 600) / 400 * 50, 0, 100)


def _turbidity_risk(turbidity):
    if turbidity <= 1:
        return 0.0
    if turbidity <= 5:
        return _clamp((turbidity - 1) / 4 * 40, 0, 40)
    if turbidity <= 25:
        return _clamp(40 + (turbidity - 5) / 20 * 40, 0, 80)
    return _clamp(80 + (turbidity - 25) / 75 * 20, 0, 100)


def _temperature_risk(temp):
    if 15 <= temp <= 30:
        return 0.0
    if temp < 15:
        return _clamp((15 - temp) / 15 * 60, 0, 60)
    return _clamp((temp - 30) / 20 * 100, 0, 100)


def _rule_based_score(ph, tds, turbidity, temperature):
    score = (
        _ph_risk(ph) * 0.30
        + _tds_risk(tds) * 0.25
        + _turbidity_risk(turbidity) * 0.30
        + _temperature_risk(temperature) * 0.15
    )
    return round(score, 1)


def compute_risk(ph: float, tds: float, turbidity: float, temperature: float):
    if MODEL_PATH.exists():
        try:
            import joblib
            model = joblib.load(MODEL_PATH)
            features = np.array([[ph, tds, turbidity, temperature]])
            prediction = model.predict_proba(features)[0][1] * 100
            risk_score = round(float(prediction), 1)
        except Exception:
            risk_score = _rule_based_score(ph, tds, turbidity, temperature)
    else:
        risk_score = _rule_based_score(ph, tds, turbidity, temperature)

    if risk_score <= 40:
        risk_level = "SAFE"
    elif risk_score <= 75:
        risk_level = "MODERATE"
    else:
        risk_level = "HAZARDOUS"

    return risk_score, risk_level
