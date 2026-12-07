# FitTrip

A personalized fitness platform that builds workout plans and budget-aware diet plans, tracks calories and BMI, and predicts weight progress using machine learning.

> **Status:** 🚧 In active development. Built step by step, with tests for every feature.

## Features

- [x] BMI calculator with WHO categories
- [x] BMR (Mifflin-St Jeor), TDEE and daily calorie target
- [ ] Macro split (protein, carbs, fat) by goal
- [ ] Calorie tracker (daily meal logging)
- [ ] BMI and weight progress tracking with charts
- [ ] Workout plan generator by body type, goal and days per week
- [ ] Diet planner by food preference and daily budget (linear programming)
- [ ] ML-based weight prediction
- [ ] REST API (FastAPI) and web frontend
- [ ] Deployment (Docker)

## Tech Stack

| Area | Tools |
|------|-------|
| Language | Python 3 |
| Testing | pytest |
| Backend (planned) | FastAPI, SQLAlchemy |
| ML (planned) | scikit-learn, statsmodels, PuLP |
| Frontend (planned) | React or Streamlit |

## Project Structure

```
FitTrip/
├── app/
│   ├── __init__.py
│   └── calculations.py    # BMI, BMR, TDEE, calorie targets
├── tests/
│   └── test_calculations.py
├── requirements.txt
└── README.md
```

## Getting Started

```bash
# 1. Clone the repository
git clone https://github.com/<your-username>/FitTrip.git
cd FitTrip

# 2. Create and activate a virtual environment
python -m venv venv
venv\Scripts\activate          # Windows
# source venv/bin/activate     # macOS / Linux

# 3. Install dependencies
python -m pip install -r requirements.txt

# 4. Run the tests
python -m pytest -v
```

## How the Calorie Engine Works

1. **BMR** is the calories burned at rest, from the Mifflin-St Jeor equation.
2. **TDEE** is BMR multiplied by an activity factor (1.2 to 1.9).
3. **Target** is TDEE adjusted for the goal (-500 to lose, +300 to gain), with a safety minimum.

## Disclaimer

FitTrip is an educational project and does not provide medical advice. Consult a qualified professional before changing your diet or exercise routine.

