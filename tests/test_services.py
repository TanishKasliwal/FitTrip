from datetime import date

import pytest

from app.services import create_user, get_summary, log_weight


def make_user(session, **overrides):
    data = dict(
        name="Ravi", sex="male", age=25, height_cm=175,
        activity_level="moderate", goal="lose",
    )
    data.update(overrides)
    return create_user(session, **data)


def test_create_user_saves_and_returns_user(session):
    user = make_user(session)
    assert user.id is not None
    assert user.name == "Ravi"


def test_create_user_rejects_bad_goal(session):
    with pytest.raises(ValueError):
        make_user(session, goal="become_a_wizard")


def test_log_weight_unknown_user(session):
    with pytest.raises(LookupError):
        log_weight(session, user_id=999, weight_kg=70)


def test_summary_values(session):
    user = make_user(session)
    log_weight(session, user.id, 70)

    summary = get_summary(session, user.id)

    assert summary["bmi"] == 22.9
    assert summary["bmi_category"] == "Normal"
    assert summary["tdee"] == 2594
    assert summary["calorie_target"] == 2094
    assert summary["macros"] == {"protein_g": 140, "fat_g": 58, "carbs_g": 253}


def test_summary_uses_latest_weight(session):
    user = make_user(session)
    log_weight(session, user.id, 80, logged_on=date(2026, 12, 1))
    log_weight(session, user.id, 78, logged_on=date(2026, 12, 8))

    assert get_summary(session, user.id)["weight_kg"] == 78


def test_summary_without_weight_raises(session):
    user = make_user(session)
    with pytest.raises(ValueError):
        get_summary(session, user.id)