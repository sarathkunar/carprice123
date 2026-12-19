# carprice123 — AI Car Price Prediction

**Live Web App:** https://carprice123.onrender.com

An interactive Machine Learning web application built with **Flask**, **XGBoost**, and **scikit-learn** to estimate Indian showroom car prices across 1,276 vehicles and 39 brands.

## Features
- **Driver Login & Start Race Landing Page (`/`)** with an animated racing highway and sports car backdrop.
- **Car Data Types & Estimator (`/estimator` / `/car-types`)**:
  - 1-click quick vehicle presets (Hatchback, Compact SUV, Sedan, Electric EV, Full-Size SUV).
  - Smart cascading `Make → Model → Variant` picker that auto-fills all 20 specifications from `cars.csv`.
  - Real-time INR & Lakh/Crore price prediction via `/api/predict` and `/predict`.

## Run Locally

```bash
pip install -r requirements.txt
python train_model.py   # optional: retrains model.pkl from cars.csv
python app.py
```

Open http://127.0.0.1:5000/ in your browser.

## Deploy on Render (Web Service)
- **Build Command:** `pip install -r requirements.txt`
- **Start Command:** `gunicorn app:app --bind 0.0.0.0:$PORT --workers 1 --threads 4 --timeout 120`
