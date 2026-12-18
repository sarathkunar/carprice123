# ==========================================
# HIGH ACCURACY AI CAR PRICE PREDICTION
# XGBOOST MODEL
# ==========================================

from pathlib import Path
import pickle
import re

import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.impute import SimpleImputer
from sklearn.metrics import mean_absolute_error, r2_score
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from xgboost import XGBRegressor

BASE_DIR = Path(__file__).resolve().parent
DATA_PATH = BASE_DIR / "cars.csv"
MODEL_PATH = BASE_DIR / "model.pkl"

features = [
    "Make",
    "Model",
    "Variant",
    "Fuel_Type",
    "Body_Type",
    "Power",
    "Torque",
    "Engine_Type",
    "City_Mileage",
    "Gears",
    "Wheelbase",
    "Ground_Clearance",
    "Seating_Capacity",
    "Airbags",
    "Cruise_Control",
    "Android_Auto",
    "Apple_CarPlay",
    "Turbocharger",
    "Battery",
    "Electric_Range",
]

target = "Ex-Showroom_Price"


def clean_price(value):
    try:
        cleaned = str(value).replace("Rs.", "").replace(",", "").strip()
        return float(cleaned)
    except (TypeError, ValueError):
        return np.nan


def extract_number(value):
    if pd.isna(value):
        return np.nan
    matches = re.findall(r"[-+]?(?:\d*\.\d+|\d+)", str(value))
    if matches:
        return float(matches[0])
    return np.nan


def main():
    df = pd.read_csv(DATA_PATH)
    print("Dataset Shape:", df.shape)

    # Use Number_of_Airbags (numeric count) for the Airbags model feature
    if "Number_of_Airbags" in df.columns:
        airbag_counts = df["Number_of_Airbags"].apply(extract_number)
        df["Airbags"] = airbag_counts.fillna(0.0)
    else:
        df["Airbags"] = df["Airbags"].apply(extract_number).fillna(0.0)

    df = df[features + [target]].copy()

    # Clean target price
    df[target] = df[target].apply(clean_price)
    df = df.dropna(subset=[target])

    # Extract numeric values from unit-annotated columns
    numeric_columns = [
        "Power",
        "Torque",
        "City_Mileage",
        "Gears",
        "Wheelbase",
        "Ground_Clearance",
        "Seating_Capacity",
        "Airbags",
        "Electric_Range",
    ]
    for col in numeric_columns:
        df[col] = df[col].apply(extract_number)

    # Non-EV cars have 0 electric range & No Battery
    df["Electric_Range"] = df["Electric_Range"].fillna(0.0)
    df["Battery"] = df["Battery"].fillna("No Battery").astype(str).str.strip()

    # Binary feature flags: missing in dataset means 'No'
    for bool_col in ["Cruise_Control", "Android_Auto", "Apple_CarPlay", "Turbocharger"]:
        df[bool_col] = (
            df[bool_col]
            .fillna("No")
            .astype(str)
            .str.strip()
            .replace({"": "No", "nan": "No"})
        )

    for cat_col in ["Make", "Model", "Variant", "Fuel_Type", "Body_Type", "Engine_Type"]:
        df[cat_col] = df[cat_col].fillna("Unknown").astype(str).str.strip()

    X = df[features]
    y = df[target]

    categorical_cols = [c for c in features if c not in numeric_columns]
    numerical_cols = numeric_columns

    numeric_transformer = Pipeline(
        steps=[
            ("imputer", SimpleImputer(strategy="median")),
            ("scaler", StandardScaler()),
        ]
    )

    categorical_transformer = Pipeline(
        steps=[
            ("imputer", SimpleImputer(strategy="most_frequent")),
            ("onehot", OneHotEncoder(handle_unknown="ignore")),
        ]
    )

    preprocessor = ColumnTransformer(
        transformers=[
            ("num", numeric_transformer, numerical_cols),
            ("cat", categorical_transformer, categorical_cols),
        ]
    )

    model = Pipeline(
        steps=[
            ("preprocessor", preprocessor),
            (
                "regressor",
                XGBRegressor(
                    n_estimators=500,
                    learning_rate=0.05,
                    max_depth=8,
                    subsample=0.8,
                    colsample_bytree=0.8,
                    random_state=42,
                ),
            ),
        ]
    )

    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42
    )

    print("Training High Accuracy Model...")
    model.fit(X_train, y_train)
    print("Training Completed!")

    predictions = model.predict(X_test)
    mae = mean_absolute_error(y_test, predictions)
    r2 = r2_score(y_test, predictions)

    print("\n================================")
    print("Mean Absolute Error:", round(mae, 2))
    print("R2 Score:", round(r2, 4))
    print("Accuracy:", round(r2 * 100, 2), "%")
    print("================================")

    with open(MODEL_PATH, "wb") as f:
        pickle.dump(model, f)

    print("High Accuracy Model Saved:", MODEL_PATH)


if __name__ == "__main__":
    main()
