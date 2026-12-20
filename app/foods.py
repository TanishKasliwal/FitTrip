# Approximate nutrition per 100 g (cooked/ready-to-eat). Educational values:
# verify against IFCT or USDA data before treating them as accurate.
FOODS = {
    "cooked rice":    {"protein_g": 2.7,  "carbs_g": 28.0, "fat_g": 0.3},
    "dal":            {"protein_g": 7.0,  "carbs_g": 15.0, "fat_g": 1.5},
    "roti":           {"protein_g": 9.0,  "carbs_g": 50.0, "fat_g": 7.0},
    "paneer":         {"protein_g": 18.0, "carbs_g": 1.2,  "fat_g": 20.0},
    "boiled egg":     {"protein_g": 13.0, "carbs_g": 1.1,  "fat_g": 11.0},
    "banana":         {"protein_g": 1.1,  "carbs_g": 23.0, "fat_g": 0.3},
    "chicken breast": {"protein_g": 31.0, "carbs_g": 0.0,  "fat_g": 3.6},
    "curd":           {"protein_g": 3.5,  "carbs_g": 4.7,  "fat_g": 4.0},
}


def nutrition_for(food_name: str, grams: float) -> dict:
    """Return calories and macros for a portion of a known food."""
    if grams <= 0:
        raise ValueError("Grams must be positive.")

    key = food_name.strip().lower()
    if key not in FOODS:
        raise LookupError(f"Unknown food: '{food_name}'.")

    per_100g = FOODS[key]
    factor = grams / 100

    protein = per_100g["protein_g"] * factor
    carbs = per_100g["carbs_g"] * factor
    fat = per_100g["fat_g"] * factor
    calories = 4 * protein + 4 * carbs + 9 * fat  # same 4/4/9 rule as macros

    return {
        "calories": round(calories, 1),
        "protein_g": round(protein, 1),
        "carbs_g": round(carbs, 1),
        "fat_g": round(fat, 1),
    }
