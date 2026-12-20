import pytest
from app.calculations import (
    calculate_bmi, bmi_category,
    calculate_bmr, calculate_tdee, daily_calorie_target,
    calculate_macros,
)


def test_bmi_normal_case():
    assert calculate_bmi(70, 175) == 22.9


def test_bmi_rejects_zero_height():
    with pytest.raises(ValueError):
        calculate_bmi(70, 0)


@pytest.mark.parametrize("bmi, expected", [
    (17.0, "Underweight"),
    (22.0, "Normal"),
    (27.0, "Overweight"),
    (32.0, "Obese"),
])
def test_bmi_category(bmi, expected):
    assert bmi_category(bmi) == expected


def test_bmr_male():
    # 10*70 + 6.25*175 - 5*25 + 5 = 1673.75
    assert calculate_bmr(70, 175, 25, "male") == pytest.approx(1673.75, abs=0.1)


def test_bmr_female():
    # same body, minus 161 instead of plus 5
    assert calculate_bmr(70, 175, 25, "female") == pytest.approx(1507.75, abs=0.1)


def test_bmr_rejects_invalid_sex():
    with pytest.raises(ValueError):
        calculate_bmr(70, 175, 25, "other")


def test_tdee_moderate():
    assert calculate_tdee(1673.75, "moderate") == 2594


def test_tdee_rejects_unknown_activity():
    with pytest.raises(ValueError):
        calculate_tdee(1673.75, "couch_potato")


@pytest.mark.parametrize("goal, expected", [
    ("lose", 2094),
    ("maintain", 2594),
    ("gain", 2894),
])
def test_calorie_target(goal, expected):
    assert daily_calorie_target(2594, goal, "male") == expected


def test_calorie_target_respects_safety_floor():
    assert daily_calorie_target(1500, "lose", "female") == 1200


def test_macros_lose_goal():
    # protein: 2.0*70 = 140g (560 kcal)
    # fat: 25% of 2094 = 523.5 kcal -> 58g
    # carbs: 2094 - 560 - 523.5 = 1010.5 kcal -> 253g
    assert calculate_macros(2094, 70, "lose") == {
        "protein_g": 140, "fat_g": 58, "carbs_g": 253,
    }


@pytest.mark.parametrize("goal", ["lose", "maintain", "gain"])
def test_macros_add_up_to_target(goal):
    target = 2500
    m = calculate_macros(target, 70, goal)
    total = m["protein_g"] * 4 + m["carbs_g"] * 4 + m["fat_g"] * 9
    assert total == pytest.approx(target, abs=10)  # rounding drift only


def test_macros_reject_unknown_goal():
    with pytest.raises(ValueError):
        calculate_macros(2000, 70, "bulk_like_a_beast")


def test_macros_reject_impossible_target():
    with pytest.raises(ValueError):
        calculate_macros(500, 70, "lose")
