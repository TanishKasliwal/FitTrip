import pytest

from app.foods import nutrition_for


def test_nutrition_scales_with_grams():
    n = nutrition_for("cooked rice", 200)
    assert n["protein_g"] == pytest.approx(5.4)
    assert n["carbs_g"] == pytest.approx(56.0)
    assert n["fat_g"] == pytest.approx(0.6)
    assert n["calories"] == pytest.approx(251.0)


def test_food_name_is_case_insensitive():
    assert nutrition_for("  PANEER ", 100)["calories"] == pytest.approx(256.8)


def test_unknown_food_raises_lookup_error():
    with pytest.raises(LookupError):
        nutrition_for("unicorn steak", 100)


def test_non_positive_grams_raises_value_error():
    with pytest.raises(ValueError):
        nutrition_for("paneer", 0)
