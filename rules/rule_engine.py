import random
from knowledge_base.health_rules import HEALTH_RULES

# Protein classification (used for enforcing diet rules)
PROTEIN_TYPES = {
    # Veg proteins
    "Paneer": "veg",
    "Dal": "veg",
    "Chana": "veg",
    "Rajma": "veg",
    "Tofu": "veg",

    # Egg
    "Boiled Egg": "egg",
    "Egg Bhurji": "egg",
    "Egg Curry": "egg",

    # Non-veg
    "Chicken Curry": "non_veg",
    "Grilled Chicken": "non_veg",
    "Fish Curry": "non_veg",
    "Egg Curry": "egg"
}


# Larger, realistic Indian food pools
MEAL_STRUCTURE = {
    "breakfast": {
        "main": [
            "Idli", "Dosa", "Poha", "Upma", "Vegetable Uttapam",
            "Oats Porridge", "Ragi Dosa", "Millet Upma",
            "Paneer Paratha", "Vegetable Sandwich"
        ],
        "protein": [
            "Curd", "Paneer", "Sprouts", "Boiled Egg", "Peanut Chutney"
        ],
        "fiber": [
            "Fruit Bowl", "Papaya", "Apple", "Vegetable Salad"
        ],
        "side": [
            "Chutney", "Buttermilk", "Coconut Chutney"
        ]
    },

    "lunch": {
        "main": [
            "Roti", "Brown Rice", "Jeera Rice", "Vegetable Pulao"
        ],
        "protein": [
            "Dal", "Rajma", "Chole", "Paneer Curry",
            "Egg Curry", "Chicken Curry", "Grilled Fish"
        ],
        "fiber": [
            "Mixed Vegetable Sabzi", "Bhindi Fry",
            "Cabbage Sabzi", "Salad"
        ],
        "side": [
            "Curd", "Buttermilk", "Raita"
        ]
    },

    "snacks": {
        "main": [
            "Fruit Salad", "Roasted Chana", "Sprouts Chat",
            "Corn Chaat", "Makhana"
        ],
        "protein": [
            "Paneer Cubes", "Boiled Egg", "Peanut Mix"
        ],
        "fiber": [
            "Vegetable Soup", "Carrot Sticks"
        ],
        "side": [
            "Green Tea", "Lemon Water"
        ]
    },

    "dinner": {
        "main": [
            "Roti", "Vegetable Khichdi", "Millet Khichdi"
        ],
        "protein": [
            "Dal", "Paneer Curry", "Egg Bhurji",
            "Grilled Chicken", "Fish Curry"
        ],
        "fiber": [
            "Steamed Vegetables", "Vegetable Stir Fry"
        ],
        "side": [
            "Soup", "Buttermilk"
        ]
    }
}

# Preference-based filtering
BLOCKED_BY_PREFERENCE = {
    "veg": ["Egg", "Chicken", "Fish"],
    "eggetarian": ["Chicken", "Fish"],
    "non_veg": []
}

# Diet goal biasing (soft control, not strict)
GOAL_BIAS = {
    "weight_loss": {
        "avoid": ["Paratha", "Rice", "Pulao"]
    },
    "weight_gain": {
        "prefer": ["Rice", "Paratha", "Paneer"]
    },
    "maintenance": {}
}


def filter_by_preference(items, preference):
    blocked = BLOCKED_BY_PREFERENCE.get(preference, [])
    return [
        item for item in items
        if not any(b.lower() in item.lower() for b in blocked)
    ]


def filter_by_goal(items, diet_goal):
    rules = GOAL_BIAS.get(diet_goal, {})
    avoid = rules.get("avoid", [])

    if avoid:
        filtered = [
            i for i in items
            if not any(a.lower() in i.lower() for a in avoid)
        ]
        return filtered if filtered else items

    return items


def filter_by_health(items, health_conditions):
    if not health_conditions:
        return items

    avoid_keywords = set()
    for condition in health_conditions:
        condition_rules = HEALTH_RULES.get(condition, {})
        for keyword in condition_rules.get("avoid", []):
            avoid_keywords.add(keyword.lower())

    if not avoid_keywords:
        return items

    filtered = []
    for item in items:
        normalized = item.lower().replace(" ", "_")
        if not any(keyword in normalized for keyword in avoid_keywords):
            filtered.append(item)

    return filtered if filtered else items


def choose_item(items, used_items):
    choices = [i for i in items if i not in used_items]
    return random.choice(choices) if choices else random.choice(items)


def apply_food_preferences(items, preferred_foods, disliked_foods):
    preferred_foods = [f.lower() for f in (preferred_foods or [])]
    disliked_foods = [f.lower() for f in (disliked_foods or [])]

    filtered = [
        item
        for item in items
        if not any(disliked in item.lower() for disliked in disliked_foods)
    ]
    if not filtered:
        filtered = items

    preferred_hits = [
        item
        for item in filtered
        if any(preferred in item.lower() for preferred in preferred_foods)
    ]
    return preferred_hits + [item for item in filtered if item not in preferred_hits]


def generate_meal(
    meal_type,
    preference,
    diet_goal,
    used_items,
    health_conditions=None,
    preferred_foods=None,
    disliked_foods=None,
):
    meal = []

    for component in ["main", "protein", "fiber", "side"]:
        options = MEAL_STRUCTURE[meal_type][component]
        options = filter_by_preference(options, preference)
        options = filter_by_goal(options, diet_goal)
        options = filter_by_health(options, health_conditions or [])
        options = apply_food_preferences(options, preferred_foods, disliked_foods)

        if options:
            choice = choose_item(options, used_items)
            meal.append(choice)
            used_items.add(choice)

    return meal


def generate_meal_plan(
    diet_type,
    preference,
    health_conditions=None,
    preferred_foods=None,
    disliked_foods=None,
):
    used_items = set()
    plan = {}
    non_veg_present = False

    for meal_type in ["breakfast", "lunch", "snacks", "dinner"]:
        meal = generate_meal(
            meal_type,
            preference,
            diet_type,
            used_items,
            health_conditions,
            preferred_foods,
            disliked_foods,
        )

        # Check if non-veg protein exists
        for item in meal:
            if PROTEIN_TYPES.get(item) == "non_veg":
                non_veg_present = True

        plan[meal_type] = meal

    # 🔒 ENFORCE non-veg presence if selected
    if preference == "non_veg" and not non_veg_present:
        plan["lunch"] = [
            i for i in plan["lunch"]
            if PROTEIN_TYPES.get(i, "veg") != "veg"
        ] or plan["lunch"]

        plan["lunch"].insert(1, "Chicken Curry")

    return plan


# 🚨 FAILURE DETECTION LOGIC
def is_diet_failing(goal, prev_weight, curr_weight):
    """
    Determines whether a diet plan is failing based on goal and weight change
    """

    if goal == "weight_loss":
        return curr_weight >= prev_weight

    if goal == "weight_gain":
        return curr_weight <= prev_weight

    if goal == "maintenance":
        return abs(curr_weight - prev_weight) > 2

    return False
