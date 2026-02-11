from app.schemas import UserInput


def test_user_input_accepts_optional_user_id():
    payload = {
        "name": "Aman Kumar",
        "age": 25,
        "height_cm": 172,
        "weight_kg": 71,
        "gender": 1,
        "activity_level": 1,
        "meal_preference": "veg",
        "diet_goal": "auto",
        "health_conditions": ["diabetes", "diabetes", "thyroid"],
    }
    validated = UserInput(**payload)
    assert validated.user_id is None
    assert validated.health_conditions == ["diabetes", "thyroid"]
