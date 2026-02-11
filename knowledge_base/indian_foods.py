# knowledge_base/indian_foods.py

INDIAN_FOODS = {
    "roti": {
        "calories": 110,
        "protein": 3,
        "carbs": 22,
        "fat": 1,
        "type": "veg"
    },
    "rice": {
        "calories": 130,
        "protein": 2.5,
        "carbs": 28,
        "fat": 0.4,
        "type": "veg"
    },
    "dal": {
        "calories": 180,
        "protein": 9,
        "carbs": 20,
        "fat": 4,
        "type": "veg"
    },
    "paneer": {
        "calories": 265,
        "protein": 18,
        "carbs": 6,
        "fat": 20,
        "type": "veg"
    },
    "curd": {
        "calories": 98,
        "protein": 11,
        "carbs": 4,
        "fat": 4,
        "type": "veg"
    },
    "vegetable_curry": {
        "calories": 150,
        "protein": 4,
        "carbs": 15,
        "fat": 8,
        "type": "veg"
    },
    "chicken_curry": {
        "calories": 250,
        "protein": 27,
        "carbs": 6,
        "fat": 14,
        "type": "non-veg"
    },
    "egg": {
        "calories": 78,
        "protein": 6,
        "carbs": 1,
        "fat": 5,
        "type": "non-veg"
    },
    "fish_curry": {
        "calories": 220,
        "protein": 22,
        "carbs": 5,
        "fat": 12,
        "type": "non-veg"
    },
    "fruit_salad": {
        "calories": 120,
        "protein": 2,
        "carbs": 30,
        "fat": 0.5,
        "type": "veg"
    }
}

# Diet categories based on calorie requirement
DIET_CATEGORIES = {
    "weight_loss": {
        "max_calories": 1600
    },
    "maintenance": {
        "max_calories": 2200
    },
    "weight_gain": {
        "max_calories": 2800
    }
}
