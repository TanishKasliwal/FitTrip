def calculate_bmi(weight_kg: float, height_cm: float) -> float:
    """Return BMI rounded to 1 decimal place."""
    if weight_kg <= 0 or height_cm <= 0:
        raise ValueError("Weight and height must be positive numbers.")

    height_m = height_cm / 100
    bmi = weight_kg / (height_m ** 2)
    return round(bmi, 1)


def bmi_category(bmi: float) -> str:
    """Return the WHO category for a BMI value."""
    if bmi < 18.5:
        return "Underweight"
    elif bmi < 25:
        return "Normal"
    elif bmi < 30:
        return "Overweight"
    else:
        return "Obese"


ACTIVITY_MULTIPLIERS = {
    "sedentary": 1.2,     # desk job, little exercise
    "light": 1.375,       # exercise 1-3 days/week
    "moderate": 1.55,     # exercise 3-5 days/week
    "active": 1.725,      # exercise 6-7 days/week
    "very_active": 1.9,   # hard training or physical job
}

GOAL_ADJUSTMENTS = {
    "lose": -500,      # roughly 0.5 kg/week loss
    "maintain": 0,
    "gain": 300,       # slow, mostly-lean gain
}

MIN_CALORIES = {"male": 1500, "female": 1200}


def calculate_bmr(weight_kg: float, height_cm: float, age: int, sex: str) -> float:
    """Basal metabolic rate using the Mifflin-St Jeor equation."""
    if weight_kg <= 0 or height_cm <= 0 or age <= 0:
        raise ValueError("Weight, height and age must be positive.")

    base = 10 * weight_kg + 6.25 * height_cm - 5 * age

    if sex == "male":
        return round(base + 5, 1)
    elif sex == "female":
        return round(base - 161, 1)
    else:
        raise ValueError("sex must be 'male' or 'female'.")


def calculate_tdee(bmr: float, activity_level: str) -> int:
    """Total daily energy expenditure: BMR scaled by activity."""
    if activity_level not in ACTIVITY_MULTIPLIERS:
        raise ValueError(f"activity_level must be one of {list(ACTIVITY_MULTIPLIERS)}")
    return round(bmr * ACTIVITY_MULTIPLIERS[activity_level])


def daily_calorie_target(tdee: int, goal: str, sex: str) -> int:
    """TDEE adjusted for the goal, never below a safe minimum."""
    if goal not in GOAL_ADJUSTMENTS:
        raise ValueError(f"goal must be one of {list(GOAL_ADJUSTMENTS)}")
    target = tdee + GOAL_ADJUSTMENTS[goal]
    return max(target, MIN_CALORIES[sex])


PROTEIN_G_PER_KG = {
    "lose": 2.0,       # higher protein helps preserve muscle in a deficit
    "maintain": 1.6,
    "gain": 1.8,
}

FAT_CALORIE_SHARE = 0.25
KCAL_PER_G = {"protein": 4, "carbs": 4, "fat": 9}


def calculate_macros(calorie_target: int, weight_kg: float, goal: str) -> dict:
    """Split a calorie target into protein, fat and carbs (in grams)."""
    if goal not in PROTEIN_G_PER_KG:
        raise ValueError(f"goal must be one of {list(PROTEIN_G_PER_KG)}")
    if calorie_target <= 0 or weight_kg <= 0:
        raise ValueError("Calories and weight must be positive.")

    protein_g = PROTEIN_G_PER_KG[goal] * weight_kg
    protein_kcal = protein_g * KCAL_PER_G["protein"]

    fat_kcal = calorie_target * FAT_CALORIE_SHARE
    fat_g = fat_kcal / KCAL_PER_G["fat"]

    carbs_kcal = calorie_target - protein_kcal - fat_kcal
    if carbs_kcal < 0:
        raise ValueError("Calorie target is too low for this protein requirement.")
    carbs_g = carbs_kcal / KCAL_PER_G["carbs"]

    return {
        "protein_g": round(protein_g),
        "fat_g": round(fat_g),
        "carbs_g": round(carbs_g),
    }
