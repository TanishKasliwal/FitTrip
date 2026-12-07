import pytest
from app.calculations import calculate_bmi, bmi_category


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