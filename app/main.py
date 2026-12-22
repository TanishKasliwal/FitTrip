from contextlib import asynccontextmanager
from datetime import date
from pathlib import Path
from typing import Literal

from fastapi import Depends, FastAPI, HTTPException
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from app import models  # noqa: F401  (registers the tables on Base)
from app import services
from app.database import Base, engine, get_db
from app.demo import seed_demo
from app.foods import FOODS


@asynccontextmanager
async def lifespan(app: FastAPI):
    Base.metadata.create_all(engine)  # create tables on startup
    yield


app = FastAPI(title="FitTrip", lifespan=lifespan)

STATIC_DIR = Path(__file__).parent / "static"
class NoCacheStatic(StaticFiles):
    """Serve static files but make browsers re-check them, so edits show up on refresh."""

    async def get_response(self, path, scope):
        response = await super().get_response(path, scope)
        response.headers["Cache-Control"] = "no-cache"
        return response


app.mount("/static", NoCacheStatic(directory=STATIC_DIR), name="static")


# ---------- Schemas: the shape of JSON going in and out ----------

class UserCreate(BaseModel):
    name: str = Field(min_length=1, max_length=100)
    sex: Literal["male", "female"]
    age: int = Field(gt=0, lt=120)
    height_cm: float = Field(gt=0, lt=300)
    activity_level: Literal["sedentary", "light", "moderate", "active", "very_active"]
    goal: Literal["lose", "maintain", "gain"]


class UserOut(UserCreate):
    id: int
    model_config = {"from_attributes": True}


class WeightIn(BaseModel):
    weight_kg: float = Field(gt=0, lt=500)
    logged_on: date | None = None


class WeightOut(BaseModel):
    id: int
    user_id: int
    weight_kg: float
    logged_on: date
    model_config = {"from_attributes": True}


class MealIn(BaseModel):
    food_name: str = Field(min_length=1, max_length=100)
    grams: float = Field(gt=0, lt=5000)
    eaten_on: date | None = None


class MealOut(BaseModel):
    id: int
    user_id: int
    food_name: str
    grams: float
    calories: float
    protein_g: float
    carbs_g: float
    fat_g: float
    eaten_on: date
    model_config = {"from_attributes": True}


# ---------- Endpoints ----------

@app.get("/", include_in_schema=False)
def root():
    return FileResponse(STATIC_DIR / "index.html")


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/demo", status_code=201)
def create_demo(db: Session = Depends(get_db)):
    """Create a demo profile with sample weights and meals, so the app can be explored at once."""
    return {"id": seed_demo(db).id}


@app.post("/users", response_model=UserOut, status_code=201)
def create_user(payload: UserCreate, db: Session = Depends(get_db)):
    try:
        return services.create_user(db, **payload.model_dump())
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@app.post("/users/{user_id}/weights", response_model=WeightOut, status_code=201)
def add_weight(user_id: int, payload: WeightIn, db: Session = Depends(get_db)):
    try:
        return services.log_weight(db, user_id, payload.weight_kg, payload.logged_on)
    except LookupError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@app.get("/users/{user_id}/summary")
def get_summary(user_id: int, db: Session = Depends(get_db)):
    try:
        return services.get_summary(db, user_id)
    except LookupError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@app.get("/foods")
def list_foods():
    return sorted(FOODS)


@app.post("/users/{user_id}/meals", response_model=MealOut, status_code=201)
def add_meal(user_id: int, payload: MealIn, db: Session = Depends(get_db)):
    try:
        return services.log_meal(
            db, user_id, payload.food_name, payload.grams, payload.eaten_on
        )
    except LookupError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@app.get("/users/{user_id}/daily")
def daily_report(user_id: int, day: date | None = None, db: Session = Depends(get_db)):
    try:
        return services.get_daily_report(db, user_id, day)
    except LookupError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@app.get("/users/{user_id}/weights", response_model=list[WeightOut])
def weight_history(user_id: int, db: Session = Depends(get_db)):
    try:
        return services.list_weights(db, user_id)
    except LookupError as e:
        raise HTTPException(status_code=404, detail=str(e))
