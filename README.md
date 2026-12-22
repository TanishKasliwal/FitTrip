# FitTrip

A fitness tracker with a red-and-black dashboard. Enter a few details about yourself and FitTrip works out your daily calorie target and macros, lets you log meals and weight, and shows your progress as a glowing segmented ring, charts and a swipeable "story" recap.

Built with Python (FastAPI + SQLAlchemy) and plain HTML, CSS and JavaScript. No front-end build step, and every calculation is covered by automated tests.

| Dashboard | Story mode |
|---|---|
| ![Dashboard](docs/screenshots/dashboard.png) | ![Story mode](docs/screenshots/story.png) |

| Setup with a live preview | On a phone |
|---|---|
| ![Setup](docs/screenshots/setup.png) | <img src="docs/screenshots/mobile.png" width="260" alt="Mobile dashboard"> |

## Try it in 30 seconds

```bash
git clone https://github.com/TanishKasliwal/FitTrip.git
cd FitTrip
python -m venv venv
venv\Scripts\activate            # macOS / Linux: source venv/bin/activate
python -m pip install -r requirements.txt
python -m uvicorn app.main:app --reload
```

Open http://127.0.0.1:8000 and press **Try the demo**. It loads a sample profile with six weeks of weigh-ins and a week of meals, so every screen has something to show. Interactive API docs are at `/docs`.

## Features

- **Personal targets.** Calories and macros calculated from age, height, weight, sex, activity level and goal (lose, maintain or gain).
- **Live preview during setup.** A three-step setup flow with a ring that fills as you type, showing your estimated daily calories.
- **Calorie tracker.** Log meals from a built-in food table (grams in, calories and macros out), step back through previous days, and see eaten against target.
- **Weight tracking.** Log weigh-ins, see an interactive trend chart with hover details, and a history with the change since the last entry.
- **BMI.** Current BMI on a colour-coded scale with its WHO category.
- **Story mode.** A tap-through recap in six slides: days on your trip, weight change, today's energy, a seven-day bar chart, your plan, and a finale. It auto-advances, pauses when you hold, and supports tap, arrow keys and Escape.
- **Responsive.** Side navigation on desktop and a bottom tab bar on phones. Respects reduced-motion settings.

## How the numbers work

| Step | Formula |
|---|---|
| BMR (calories burned at rest) | Mifflin-St Jeor: `10 x kg + 6.25 x cm - 5 x age + 5` (men) or `- 161` (women) |
| TDEE (calories burned in a day) | BMR x activity factor: 1.2 sedentary, 1.375 light, 1.55 moderate, 1.725 active, 1.9 very active |
| Daily target | TDEE - 500 to lose, + 300 to gain, never below 1,500 (men) or 1,200 (women) |
| Protein | 2.0 g/kg to lose, 1.6 g/kg to maintain, 1.8 g/kg to gain |
| Fat | 25% of target calories (9 kcal per gram) |
| Carbs | Whatever calories remain (4 kcal per gram) |

These are general estimates for healthy adults, not medical advice. Consult a professional before making big changes to your diet or exercise.

## Tech stack

| Area | Tools |
|---|---|
| Backend | Python, FastAPI, Pydantic |
| Database | SQLite through SQLAlchemy 2.0 |
| Frontend | HTML, CSS and vanilla JavaScript (SVG charts, no libraries, no build step) |
| Testing | pytest, FastAPI TestClient, in-memory SQLite |

## Architecture

```
Browser (static HTML/CSS/JS)
   |  JSON over HTTP
FastAPI routes ........ app/main.py        validation, status codes
   |
Services .............. app/services.py    business rules, ties everything together
   |            \
Calculations           Database models     app/calculations.py, app/models.py
(pure functions)       (SQLAlchemy)
```

- **Calculations** are pure functions with no database or web code, so they are trivial to test.
- **Services** validate rules, query the database and call the calculations.
- **Routes** only translate HTTP to service calls. A bad value becomes a `400`, a missing user a `404`, and a malformed body a `422`.

### API

| Method | Path | Purpose |
|---|---|---|
| `POST` | `/users` | Create a profile |
| `POST` | `/users/{id}/weights` | Log a weight (optional date) |
| `GET` | `/users/{id}/weights` | Weight history, oldest first |
| `GET` | `/users/{id}/summary` | BMI, BMR, TDEE, calorie target and macros |
| `GET` | `/foods` | Names of the built-in foods |
| `POST` | `/users/{id}/meals` | Log a meal (food, grams, optional date) |
| `GET` | `/users/{id}/daily?day=YYYY-MM-DD` | Eaten against target for a day |
| `POST` | `/demo` | Create a sample profile with data |
| `GET` | `/health` | Health check |

## Running the tests

```bash
python -m pytest -v
```

The suite has 57 tests across calculations, database models, services, the API and the demo data. Tests use an in-memory database, so they never touch `fittrip.db`.

## Demo data

```bash
python -m app.demo
```

creates the same sample profile from the command line. See [docs/DEMO.md](docs/DEMO.md) for a two-minute walkthrough and recording tips.

## Project structure

```
FitTrip/
├── app/
│   ├── main.py            FastAPI app, schemas, routes
│   ├── services.py        create user, log weight/meal, summaries, daily report
│   ├── calculations.py    BMI, BMR, TDEE, calorie target, macros
│   ├── foods.py           nutrition table and portion maths
│   ├── models.py          User, WeightLog, MealLog
│   ├── database.py        engine, session, get_db dependency
│   ├── demo.py            sample profile generator
│   └── static/            index.html, style.css, app.js, story.js, onboard.js
├── tests/                 pytest suite
├── docs/                  demo guide and screenshots
└── requirements.txt
```

## Design decisions

- **Meals store a snapshot of their nutrition.** If a food's values are corrected later, past logs keep the numbers from the day they were eaten.
- **One source of truth for targets.** The daily report reuses the summary instead of repeating its maths.
- **The setup preview repeats the formula in JavaScript.** It is only an estimate, and the server's numbers are the ones saved and shown everywhere else.
- **No front-end framework.** The interface is small enough for plain JavaScript, which keeps the project free of build tooling.
- **Static files are always revalidated,** so edits show up on refresh instead of being served stale from the browser cache.

## Limitations and roadmap

Known limitations: there is no login, so a profile lives in the browser that created it and the API trusts user ids; the food table has eight items; meals cannot be deleted yet; and SQLite with `create_all` has no migrations.

Planned: user accounts, meal editing and deletion, a larger food database, a budget-aware diet planner, workout plans by goal, weight-trend prediction, and deployment with a public demo link.

## License

MIT. See [LICENSE](LICENSE).
