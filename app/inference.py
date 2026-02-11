from pathlib import Path
from typing import Optional, Tuple

import joblib
import numpy as np
from tensorflow.keras.models import load_model

from app.config import settings
from rules.rule_engine import generate_meal_plan
from utils.helpers import DIET_LABELS

_model = None
_scaler = None


def _load_artifacts() -> Tuple[object, Optional[object]]:
    global _model, _scaler

    if _model is None:
        _model = load_model(settings.MODEL_PATH)

    if _scaler is None:
        scaler_path = Path(settings.SCALER_PATH)
        if scaler_path.exists():
            _scaler = joblib.load(scaler_path)

    return _model, _scaler


def calculate_bmi(weight: float, height_cm: float) -> float:
    return weight / ((height_cm / 100) ** 2)


def predict_diet(user_input):
    model, scaler = _load_artifacts()
    bmi = calculate_bmi(user_input.weight_kg, user_input.height_cm)

    features = np.array(
        [[
            user_input.age,
            user_input.height_cm,
            user_input.weight_kg,
            user_input.gender,
            user_input.activity_level,
            bmi,
        ]],
        dtype=float,
    )

    model_input = scaler.transform(features) if scaler is not None else features
    prediction = model.predict(model_input, verbose=0)
    ml_label = DIET_LABELS[int(prediction.argmax())]

    final_diet = ml_label if user_input.diet_goal == "auto" else user_input.diet_goal
    meal_plan = generate_meal_plan(
        final_diet,
        user_input.meal_preference,
        user_input.health_conditions,
        user_input.preferred_foods,
        user_input.disliked_foods,
    )
    return final_diet, meal_plan
