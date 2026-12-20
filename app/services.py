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
from app.foods import nutrition_for
from app.models import MealLog, User, WeightLog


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


def list_weights(session: Session, user_id: int) -> list[WeightLog]:
    """Return a user's weight entries, oldest first."""
    user = session.get(User, user_id)
    if user is None:
        raise LookupError(f"No user with id {user_id}.")
    return list(user.weight_logs)  # already ordered by logged_on in the model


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


def log_meal(
    session: Session,
    user_id: int,
    food_name: str,
    grams: float,
    eaten_on: date | None = None,
) -> MealLog:
    """Record a meal, snapshotting its nutrition at the time of logging."""
    user = session.get(User, user_id)
    if user is None:
        raise LookupError(f"No user with id {user_id}.")

    nutrition = nutrition_for(food_name, grams)  # may raise ValueError / LookupError

    entry = MealLog(
        user_id=user_id,
        food_name=food_name.strip().lower(),
        grams=grams,
        eaten_on=eaten_on or date.today(),
        **nutrition,
    )
    session.add(entry)
    session.commit()
    session.refresh(entry)
    return entry


def get_daily_report(session: Session, user_id: int, day: date | None = None) -> dict:
    """Compare what a user ate on a day against their targets."""
    day = day or date.today()
    summary = get_summary(session, user_id)  # raises LookupError / ValueError

    meals = session.scalars(
        select(MealLog)
        .where(MealLog.user_id == user_id, MealLog.eaten_on == day)
        .order_by(MealLog.id)
    ).all()

    keys = ("calories", "protein_g", "carbs_g", "fat_g")
    eaten = {k: round(sum(getattr(m, k) for m in meals), 1) for k in keys}
    target = {"calories": summary["calorie_target"], **summary["macros"]}

    return {
        "date": day,
        "meals": [
            {"food_name": m.food_name, "grams": m.grams, "calories": m.calories}
            for m in meals
        ],
        "eaten": eaten,
        "target": target,
        "remaining_calories": round(target["calories"] - eaten["calories"], 1),
    }
