import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app import models  # noqa: F401
from app.database import Base, get_db
from app.main import app

USER = {
    "name": "Ravi", "sex": "male", "age": 25, "height_cm": 175,
    "activity_level": "moderate", "goal": "lose",
}


def test_health(client):
    assert client.get("/health").json() == {"status": "ok"}


def test_root_serves_the_app(client):
    response = client.get("/")
    assert response.status_code == 200
    assert "text/html" in response.headers["content-type"]


def test_create_user_returns_201(client):
    response = client.post("/users", json=USER)
    assert response.status_code == 201
    assert response.json()["id"] == 1


def test_create_user_rejects_invalid_goal(client):
    response = client.post("/users", json={**USER, "goal": "become_a_wizard"})
    assert response.status_code == 422  # FastAPI's validation error


def test_full_flow_summary(client):
    user_id = client.post("/users", json=USER).json()["id"]
    client.post(f"/users/{user_id}/weights", json={"weight_kg": 70})

    response = client.get(f"/users/{user_id}/summary")

    assert response.status_code == 200
    body = response.json()
    assert body["bmi"] == 22.9
    assert body["calorie_target"] == 2094
    assert body["macros"] == {"protein_g": 140, "fat_g": 58, "carbs_g": 253}


def test_summary_unknown_user_is_404(client):
    assert client.get("/users/999/summary").status_code == 404


def test_summary_without_weight_is_400(client):
    user_id = client.post("/users", json=USER).json()["id"]
    assert client.get(f"/users/{user_id}/summary").status_code == 400


def test_log_meal_and_daily_report(client):
    user_id = client.post("/users", json=USER).json()["id"]
    client.post(f"/users/{user_id}/weights", json={"weight_kg": 70})

    meal = client.post(
        f"/users/{user_id}/meals", json={"food_name": "cooked rice", "grams": 200}
    )
    assert meal.status_code == 201
    assert meal.json()["calories"] == 251.0

    report = client.get(f"/users/{user_id}/daily").json()
    assert report["eaten"]["calories"] == 251.0
    assert report["remaining_calories"] == pytest.approx(1843.0)


def test_log_unknown_food_is_404(client):
    user_id = client.post("/users", json=USER).json()["id"]
    response = client.post(
        f"/users/{user_id}/meals", json={"food_name": "unicorn steak", "grams": 100}
    )
    assert response.status_code == 404


def test_weight_history_endpoint(client):
    user_id = client.post("/users", json=USER).json()["id"]
    client.post(f"/users/{user_id}/weights", json={"weight_kg": 80, "logged_on": "2026-12-01"})
    client.post(f"/users/{user_id}/weights", json={"weight_kg": 78, "logged_on": "2026-12-08"})

    response = client.get(f"/users/{user_id}/weights")

    assert response.status_code == 200
    assert [w["weight_kg"] for w in response.json()] == [80, 78]


@pytest.mark.parametrize("path", ["/static/style.css", "/static/app.js", "/static/story.js", "/static/onboard.js"])
def test_frontend_assets_are_served(client, path):
    assert client.get(path).status_code == 200


def test_static_files_are_revalidated_not_cached(client):
    assert client.get("/static/style.css").headers["cache-control"] == "no-cache"
