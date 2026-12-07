from datetime import date

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.calculations import (
    ACTIVITY_MULTIPLIERS,
    GOAL_ADJUSTMENTS,
    bmi_category,
    calculate_bmi,
    calculate_bmr,
    calculate_macros,
    calculate_tdee,
    daily_calorie_target,
)
from app.models import User, WeightLog


def create_user(
    session: Session,
    name: str,
    sex: str,
    age: int,
    height_cm: float,
    activity_level: str,
    goal: str,
) -> User:
    """Validate the inputs, save a new user and return it."""
    if not name.strip():
        raise ValueError("Name cannot be empty.")
    if sex not in ("male", "female"):
        raise ValueError("sex must be 'male' or 'female'.")
    if age <= 0 or height_cm <= 0:
        raise ValueError("Age and height must be positive.")
    if activity_level not in ACTIVITY_MULTIPLIERS:
        raise ValueError(f"activity_level must be one of {list(ACTIVITY_MULTIPLIERS)}")
    if goal not in GOAL_ADJUSTMENTS:
        raise ValueError(f"goal must be one of {list(GOAL_ADJUSTMENTS)}")

    user = User(
        name=name.strip(), sex=sex, age=age, height_cm=height_cm,
        activity_level=activity_level, goal=goal,
    )
    session.add(user)
    session.commit()
    session.refresh(user)  # loads the generated id
    return user


def log_weight(
    session: Session,
    user_id: int,
    weight_kg: float,
    logged_on: date | None = None,
) -> WeightLog:
    """Record a weight entry for a user."""
    if weight_kg <= 0:
        raise ValueError("Weight must be positive.")

    user = session.get(User, user_id)
    if user is None:
        raise LookupError(f"No user with id {user_id}.")

    entry = WeightLog(
        user_id=user_id,
        weight_kg=weight_kg,
        logged_on=logged_on or date.today(),
    )
    session.add(entry)
    session.commit()
    session.refresh(entry)
    return entry


def get_summary(session: Session, user_id: int) -> dict:
    """Combine a user's profile and latest weight into BMI, calories and macros."""
    user = session.get(User, user_id)
    if user is None:
        raise LookupError(f"No user with id {user_id}.")

    latest = session.scalars(
        select(WeightLog)
        .where(WeightLog.user_id == user_id)
        .order_by(WeightLog.logged_on.desc(), WeightLog.id.desc())
    ).first()
    if latest is None:
        raise ValueError("Log a weight first.")

    weight = latest.weight_kg
    bmi = calculate_bmi(weight, user.height_cm)
    bmr = calculate_bmr(weight, user.height_cm, user.age, user.sex)
    tdee = calculate_tdee(bmr, user.activity_level)
    target = daily_calorie_target(tdee, user.goal, user.sex)

    return {
        "name": user.name,
        "weight_kg": weight,
        "bmi": bmi,
        "bmi_category": bmi_category(bmi),
        "bmr": bmr,
        "tdee": tdee,
        "calorie_target": target,
        "macros": calculate_macros(target, weight, user.goal),
    }