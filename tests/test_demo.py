from datetime import date, timedelta

import pytest

from app.demo import seed_demo
from app.services import get_daily_report, get_summary, list_weights


def test_demo_user_has_weight_history(session):
    user = seed_demo(session)
    weights = list_weights(session, user.id)
    assert len(weights) == 11
    assert weights[0].weight_kg > weights[-1].weight_kg       # a downward trend


def test_demo_summary_works(session):
    user = seed_demo(session)
    summary = get_summary(session, user.id)
    assert summary["calorie_target"] == 2242
    assert summary["weight_kg"] == 78.4


def test_demo_week_looks_like_real_life(session):
    user = seed_demo(session)
    today = date.today()
    logged = {ago: get_daily_report(session, user.id, today - timedelta(days=ago)) for ago in range(7)}

    assert logged[4]["meals"] == []                            # one empty day
    assert len(logged[0]["meals"]) == 3                        # today still in progress
    for ago in (1, 2, 3, 5, 6):
        assert 1500 < logged[ago]["eaten"]["calories"] < 2300  # believable daily totals


def test_demo_endpoint_creates_a_usable_profile(client):
    response = client.post("/demo")
    assert response.status_code == 201
    user_id = response.json()["id"]
    assert client.get(f"/users/{user_id}/summary").status_code == 200
    assert len(client.get(f"/users/{user_id}/weights").json()) == 11
