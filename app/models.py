from datetime import date

from sqlalchemy import ForeignKey, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base


class User(Base):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(100))
    sex: Mapped[str] = mapped_column(String(10))
    age: Mapped[int]
    height_cm: Mapped[float]
    activity_level: Mapped[str] = mapped_column(String(20))
    goal: Mapped[str] = mapped_column(String(10))

    weight_logs: Mapped[list["WeightLog"]] = relationship(
        back_populates="user",
        cascade="all, delete-orphan",
        order_by="WeightLog.logged_on",
    )
    meal_logs: Mapped[list["MealLog"]] = relationship(
        back_populates="user",
        cascade="all, delete-orphan",
    )


class WeightLog(Base):
    __tablename__ = "weight_logs"

    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"))
    weight_kg: Mapped[float]
    logged_on: Mapped[date] = mapped_column(default=date.today)

    user: Mapped["User"] = relationship(back_populates="weight_logs")


class MealLog(Base):
    __tablename__ = "meal_logs"

    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"))
    food_name: Mapped[str] = mapped_column(String(100))
    grams: Mapped[float]
    calories: Mapped[float]
    protein_g: Mapped[float]
    carbs_g: Mapped[float]
    fat_g: Mapped[float]
    eaten_on: Mapped[date] = mapped_column(default=date.today)

    user: Mapped["User"] = relationship(back_populates="meal_logs")
