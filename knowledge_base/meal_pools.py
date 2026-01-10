# knowledge_base/meal_pools.py

MEAL_POOLS = {
    "veg": {
        "breakfast": [
            "idli", "dosa", "upma", "poha", "vegetable_uttapam", "rava_idli",
            "oats_porridge", "moong_dal_chilla", "paneer_paratha", "curd_fruit_bowl",
            "sprouts_chat", "vegetable_sandwich", "besan_chilla", "vermicelli_upma",
            "millet_dosa", "banana_pancake", "cornflakes_milk", "methi_thepla",
            "vegetable_poha", "carrot_idli"
        ],
        "lunch": [
            "roti", "dal", "vegetable_curry", "rajma", "chole", "curd_rice",
            "lemon_rice", "vegetable_pulao", "sambar_rice", "khichdi",
            "palak_paneer", "mixed_veg", "cabbage_sabzi", "bhindi_fry",
            "beans_poriyal", "veg_biryani", "curd", "rasam_rice",
            "dal_tadka", "paneer_bhurji"
        ],
        "snacks": [
            "fruit_salad", "roasted_chana", "buttermilk", "sprouts",
            "vegetable_cutlets", "corn_chat", "peanuts", "vegetable_soup",
            "makhana", "idli", "banana", "apple", "papaya",
            "carrot_sticks", "cucumber_slices"
        ],
        "dinner": [
            "roti", "vegetable_curry", "dal", "curd",
            "paneer_curry", "vegetable_pulao", "khichdi",
            "tomato_soup", "veg_stir_fry", "palak_dal",
            "lauki_sabzi", "tinda_sabzi", "capsicum_sabzi",
            "mushroom_masala", "vegetable_upma"
        ]
    },

    "eggetarian": {
        "breakfast": [
            "boiled_egg", "egg_omelette", "egg_sandwich", "egg_bhurji",
            "scrambled_eggs", "vegetable_omelette", "egg_paratha"
        ],
        "lunch": [
            "egg_curry", "egg_fried_rice", "egg_biryani", "egg_masala",
            "egg_pulao", "egg_roti"
        ],
        "snacks": [
            "boiled_egg", "egg_roll", "egg_cutlet"
        ],
        "dinner": [
            "egg_curry", "egg_bhurji", "egg_omelette", "egg_roti"
        ]
    },

    "non_veg": {
        "breakfast": [
            "chicken_sandwich", "egg_omelette", "egg_bhurji"
        ],
        "lunch": [
            "chicken_curry", "chicken_biryani", "fish_curry",
            "mutton_curry", "chicken_pulao", "fish_fry"
        ],
        "snacks": [
            "chicken_soup", "egg_roll", "fish_cutlet"
        ],
        "dinner": [
            "chicken_curry", "fish_curry", "egg_bhurji",
            "chicken_stir_fry"
        ]
    }
}
