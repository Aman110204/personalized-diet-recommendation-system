# knowledge_base/meal_plans.py

MEAL_POOLS = {
    "weight_loss": {
        "breakfast": [
            ["fruit_salad", "curd"],
            ["vegetable_curry"],
            ["curd", "roti"]
        ],
        "lunch": [
            ["roti", "dal", "vegetable_curry"],
            ["rice", "dal"],
            ["roti", "vegetable_curry"]
        ],
        "snacks": [
            ["fruit_salad"],
            ["curd"]
        ],
        "dinner": [
            ["vegetable_curry", "curd"],
            ["roti", "vegetable_curry"]
        ]
    },

    "maintenance": {
        "breakfast": [
            ["roti", "curd"],
            ["paneer", "roti"],
            ["fruit_salad", "curd"]
        ],
        "lunch": [
            ["rice", "dal", "vegetable_curry"],
            ["roti", "paneer", "vegetable_curry"],
            ["rice", "chicken_curry"]
        ],
        "snacks": [
            ["fruit_salad"],
            ["curd", "fruit_salad"]
        ],
        "dinner": [
            ["roti", "paneer"],
            ["rice", "dal"],
            ["roti", "vegetable_curry"]
        ]
    },

    "weight_gain": {
        "breakfast": [
            ["paneer", "roti"],
            ["egg", "roti"],
            ["curd", "banana"]
        ],
        "lunch": [
            ["rice", "dal", "chicken_curry"],
            ["rice", "paneer"],
            ["roti", "fish_curry"]
        ],
        "snacks": [
            ["curd", "fruit_salad"],
            ["paneer"]
        ],
        "dinner": [
            ["roti", "paneer", "vegetable_curry"],
            ["rice", "chicken_curry"]
        ]
    }
}
