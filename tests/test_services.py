from datetime import date

import pytest

from app.services import (
    create_user, get_daily_report, get_summary, list_weights, log_meal, log_weight,
)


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


def test_log_meal_unknown_food(session):
    user = make_user(session)
    with pytest.raises(LookupError):
        log_meal(session, user.id, "unicorn steak", 100)


def test_daily_report_totals(session):
    user = make_user(session)
    log_weight(session, user.id, 70)
    log_meal(session, user.id, "cooked rice", 200)
    log_meal(session, user.id, "paneer", 100)

    report = get_daily_report(session, user.id)

    assert report["eaten"]["calories"] == pytest.approx(507.8)
    assert report["eaten"]["protein_g"] == pytest.approx(23.4)
    assert report["target"]["calories"] == 2094
    assert report["remaining_calories"] == pytest.approx(1586.2)


def test_daily_report_only_counts_that_day(session):
    user = make_user(session)
    log_weight(session, user.id, 70)
    log_meal(session, user.id, "cooked rice", 200, eaten_on=date(2026, 12, 1))
    log_meal(session, user.id, "paneer", 100, eaten_on=date(2026, 12, 2))

    report = get_daily_report(session, user.id, date(2026, 12, 2))

    assert len(report["meals"]) == 1
    assert report["eaten"]["calories"] == pytest.approx(256.8)


def test_list_weights_oldest_first(session):
    user = make_user(session)
    log_weight(session, user.id, 78, logged_on=date(2026, 12, 8))
    log_weight(session, user.id, 80, logged_on=date(2026, 12, 1))

    assert [w.weight_kg for w in list_weights(session, user.id)] == [80, 78]
