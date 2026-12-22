"""Seed a realistic demo profile so the app can be explored without typing anything in.

Run it from the command line:   python -m app.demo
The web app also calls seed_demo() when you press "Try the demo" on the setup screen.
"""
from datetime import date, timedelta

from sqlalchemy.orm import Session

from app.services import create_user, log_meal, log_weight

# (days ago, kg): a slow, believable drop over about six weeks
WEIGHTS = [(40, 82.4), (36, 82.0), (32, 81.6), (28, 81.3), (24, 80.6), (20, 80.4),
           (16, 79.8), (12, 79.5), (8, 79.1), (4, 78.7), (0, 78.4)]

# Four day plans, each a list of (food, grams) in the order they are eaten.
MEALS = [
    [("boiled egg", 150), ("banana", 120), ("roti", 200), ("dal", 250), ("cooked rice", 250), ("chicken breast", 200), ("curd", 200)],
    [("boiled egg", 100), ("banana", 120), ("roti", 160), ("paneer", 150), ("cooked rice", 250), ("dal", 250), ("chicken breast", 120), ("curd", 200)],
    [("boiled egg", 150), ("roti", 200), ("chicken breast", 200), ("cooked rice", 300), ("dal", 200), ("banana", 150), ("curd", 150)],
    [("banana", 120), ("paneer", 120), ("roti", 200), ("dal", 250), ("cooked rice", 250), ("boiled egg", 100), ("chicken breast", 150), ("curd", 150)],
]


def seed_demo(session: Session, today: date | None = None):
    """Create a demo user with weight history and a week of meals. Returns the user."""
    today = today or date.today()
    user = create_user(
        session, name="Demo Athlete", sex="male", age=24, height_cm=176,
        activity_level="moderate", goal="lose",
    )
    for ago, kg in WEIGHTS:
        log_weight(session, user.id, kg, today - timedelta(days=ago))

    for ago in range(6, -1, -1):
        if ago == 4:
            continue                      # a day with nothing logged, like real life
        items = MEALS[ago % len(MEALS)]
        if ago == 0:
            items = items[:3]             # today is still in progress
        elif ago == 2:
            items = items[:-2]            # a lighter day
        for food, grams in items:
            log_meal(session, user.id, food, grams, today - timedelta(days=ago))
    return user


if __name__ == "__main__":
    from app import models  # noqa: F401  (registers the tables on Base)
    from app.database import Base, SessionLocal, engine

    Base.metadata.create_all(engine)
    with SessionLocal() as db:
        demo_user = seed_demo(db)
    print(f"Demo profile created with id {demo_user.id}.")
    print("Open the app, press F12, and run in the console:")
    print(f'  localStorage.setItem("fittrip_user", "{demo_user.id}"); location.reload()')
