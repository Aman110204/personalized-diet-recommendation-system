# app/inference.py

import numpy as np
from tensorflow.keras.models import load_model

from knowledge_base.indian_foods import INDIAN_FOODS
#from knowledge_base.meal_plans import MEAL_POOLS
from knowledge_base.meal_pools import MEAL_POOLS

from utils.helpers import DIET_LABELS
from rules.rule_engine import generate_meal_plan

MODEL_PATH = "models/diet_model.h5"

model = load_model(MODEL_PATH)


def calculate_bmi(weight, height_cm):
    return weight / ((height_cm / 100) ** 2)


def recommend_foods(diet_type):
    foods = []

    for food, details in INDIAN_FOODS.items():
        if diet_type == "weight_loss" and details["calories"] <= 180:
            foods.append(food)
        elif diet_type == "maintenance":
            foods.append(food)
        elif diet_type == "weight_gain" and details["calories"] >= 180:
            foods.append(food)

    return foods[:5]


def predict_diet(user_input):
    bmi = calculate_bmi(user_input.weight_kg, user_input.height_cm)

    X = np.array([[
    user_input.age,
    user_input.height_cm,
    user_input.weight_kg,
    user_input.gender,
    user_input.activity_level,
    bmi
]], dtype=float)


    pred = model.predict(X)
    ml_label = DIET_LABELS[int(pred.argmax())]

    # Use ML result only if user selected "auto"
    final_diet = ml_label if user_input.diet_goal == "auto" else user_input.diet_goal

    meal_plan = generate_meal_plan(
        final_diet,
        user_input.meal_preference
    )

    return final_diet, meal_plan
