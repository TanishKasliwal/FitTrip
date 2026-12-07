from datetime import date

from sqlalchemy import select

from app.models import User, WeightLog





def make_user():
    return User(
        name="Asha", sex="female", age=22,
        height_cm=165, activity_level="moderate", goal="lose",
    )


def test_create_and_read_user(session):
    session.add(make_user())
    session.commit()

    user = session.scalars(select(User)).first()
    assert user.name == "Asha"
    assert user.id is not None


def test_weight_logs_are_ordered_by_date(session):
    user = make_user()
    user.weight_logs.append(WeightLog(weight_kg=59.5, logged_on=date(2026, 12, 8)))
    user.weight_logs.append(WeightLog(weight_kg=60.0, logged_on=date(2026, 12, 1)))
    session.add(user)
    session.commit()

    saved = session.scalars(select(User)).first()
    assert [w.weight_kg for w in saved.weight_logs] == [60.0, 59.5]


def test_deleting_user_deletes_their_logs(session):
    user = make_user()
    user.weight_logs.append(WeightLog(weight_kg=60.0))
    session.add(user)
    session.commit()

    session.delete(user)
    session.commit()

    assert session.scalars(select(WeightLog)).all() == []
