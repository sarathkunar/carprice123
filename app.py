# =========================
# app.py
# =========================

import os
from pathlib import Path
import pickle
import re

from flask import Flask, jsonify, redirect, render_template, request, session, url_for
import pandas as pd

BASE_DIR = Path(__file__).resolve().parent
TEMPLATE_DIR = BASE_DIR / "templates"
STATIC_DIR = BASE_DIR / "statics"
MODEL_PATH = BASE_DIR / "model.pkl"
DATA_PATH = BASE_DIR / "cars.csv"

FEATURE_COLUMNS = [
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

NUMERIC_FIELDS = {
    "Power": "Power (bhp)",
    "Torque": "Torque (Nm)",
    "Gears": "Gears",
    "City_Mileage": "City Mileage",
    "Wheelbase": "Wheelbase",
    "Ground_Clearance": "Ground Clearance",
    "Seating_Capacity": "Seating Capacity",
    "Airbags": "Airbags",
}


def extract_number(value):
    if pd.isna(value):
        return None
    matches = re.findall(r"[-+]?(?:\d*\.\d+|\d+)", str(value))
    return float(matches[0]) if matches else None


def clean_price(value):
    try:
        cleaned = str(value).replace("Rs.", "").replace(",", "").strip()
        return float(cleaned)
    except (TypeError, ValueError):
        return None


def format_indian_currency(amount):
    """Format an amount in INR with Indian lakh/crore grouping."""
    rounded = round(float(amount))
    s = str(abs(rounded))
    if len(s) <= 3:
        grouped = s
    else:
        last3 = s[-3:]
        rest = s[:-3]
        parts = []
        while len(rest) > 2:
            parts.append(rest[-2:])
            rest = rest[:-2]
        if rest:
            parts.append(rest)
        grouped = ",".join(reversed(parts)) + "," + last3
    prefix = "-" if rounded < 0 else ""
    if amount >= 10000000:
        unit_text = f"~₹ {amount / 10000000:.2f} Crore"
    elif amount >= 100000:
        unit_text = f"~₹ {amount / 100000:.2f} Lakh"
    else:
        unit_text = ""
    return f"{prefix}₹ {grouped}", unit_text


def build_vehicle_catalog():
    """Load cars.csv to power Make->Model->Variant auto-fill and dropdown types."""
    if not DATA_PATH.exists():
        return {}, {}, {}

    df = pd.read_csv(DATA_PATH)
    df["Airbags_Num"] = (
        df["Number_of_Airbags"].apply(extract_number)
        if "Number_of_Airbags" in df.columns
        else df["Airbags"].apply(extract_number)
    )

    numeric_medians = {}
    for col in ["Power", "Torque", "City_Mileage", "Gears", "Wheelbase", "Ground_Clearance", "Seating_Capacity"]:
        series = df[col].apply(extract_number).dropna()
        numeric_medians[col] = round(float(series.median()), 1) if not series.empty else 0.0

    catalog = {}
    makes_set = set()
    fuels_set = set()
    bodies_set = set()
    engines_set = set()
    batteries_set = set()

    for _, r in df.iterrows():
        make = str(r.get("Make") or "").strip()
        model_name = str(r.get("Model") or "").strip()
        variant = str(r.get("Variant") or "").strip()
        if not make or make.lower() == "nan" or not model_name or model_name.lower() == "nan":
            continue
        if not variant or variant.lower() == "nan":
            variant = "Standard"

        fuel = str(r.get("Fuel_Type") or "Petrol").strip()
        if fuel.lower() == "nan" or not fuel:
            fuel = "Petrol"
        body = str(r.get("Body_Type") or "SUV").strip()
        if body.lower() == "nan" or not body:
            body = "SUV"
        engine = str(r.get("Engine_Type") or "Petrol Engine").strip()
        if engine.lower() == "nan" or not engine:
            engine = f"{fuel} Engine"
        battery = str(r.get("Battery") or "No Battery").strip()
        if battery.lower() == "nan" or not battery:
            battery = "No Battery"

        makes_set.add(make)
        fuels_set.add(fuel)
        bodies_set.add(body)
        engines_set.add(engine)
        batteries_set.add(battery)

        def clean_bool(col_name):
            val = str(r.get(col_name) or "").strip()
            return "Yes" if val.lower() == "yes" else "No"

        def clean_num(col_name, fallback):
            num = extract_number(r.get(col_name))
            return round(num, 1) if num is not None else fallback

        gears_val = clean_num("Gears", numeric_medians["Gears"])
        seat_val = clean_num("Seating_Capacity", numeric_medians["Seating_Capacity"])
        airbags_val = extract_number(r.get("Airbags_Num"))
        airbags_int = int(airbags_val) if airbags_val is not None else 2
        ev_range = extract_number(r.get("Electric_Range"))
        ref_price = clean_price(r.get("Ex-Showroom_Price"))

        entry = {
            "Make": make,
            "Model": model_name,
            "Variant": variant,
            "Fuel_Type": fuel,
            "Body_Type": body,
            "Engine_Type": engine,
            "Power": clean_num("Power", numeric_medians["Power"]),
            "Torque": clean_num("Torque", numeric_medians["Torque"]),
            "Gears": str(int(round(gears_val))),
            "City_Mileage": clean_num("City_Mileage", numeric_medians["City_Mileage"]),
            "Wheelbase": int(round(clean_num("Wheelbase", numeric_medians["Wheelbase"]))),
            "Ground_Clearance": int(round(clean_num("Ground_Clearance", numeric_medians["Ground_Clearance"]))),
            "Seating_Capacity": str(int(round(seat_val))),
            "Airbags": str(airbags_int),
            "Cruise_Control": clean_bool("Cruise_Control"),
            "Android_Auto": clean_bool("Android_Auto"),
            "Apple_CarPlay": clean_bool("Apple_CarPlay"),
            "Turbocharger": clean_bool("Turbocharger"),
            "Battery": battery,
            "Electric_Range": round(ev_range, 1) if ev_range is not None else 0,
            "Reference_Price": ref_price,
        }

        catalog.setdefault(make, {}).setdefault(model_name, []).append(entry)

    options = {
        "makes": sorted(makes_set),
        "fuel_types": sorted(fuels_set),
        "body_types": sorted(bodies_set),
        "engine_types": sorted(engines_set)[:30],
        "batteries": sorted(batteries_set),
    }

    presets = []
    preset_targets = [
        ("Hatchback", "Maruti Suzuki", "Swift", "Vxi"),
        ("Compact SUV", "Hyundai", "Creta", "1.4 Crdi E Plus"),
        ("Sedan", "Honda", "City", "V Mt Petrol"),
        ("Electric (EV)", "Tata", "Nexon Ev", "Xz Plus"),
        ("Full-Size SUV", "Toyota", "Fortuner", "2.8 4X2 At"),
    ]
    for label, mk, md, vr in preset_targets:
        variants = catalog.get(mk, {}).get(md, [])
        match = next((v for v in variants if v["Variant"] == vr), variants[0] if variants else None)
        if match:
            presets.append({"label": label, "spec": match})

    return catalog, options, presets


app = Flask(
    __name__,
    template_folder=str(TEMPLATE_DIR),
    static_folder=str(STATIC_DIR),
)
app.secret_key = os.environ.get("FLASK_SECRET_KEY", "carprice123-race-session-secret")

with open(MODEL_PATH, "rb") as model_file:
    model = pickle.load(model_file)

VEHICLE_CATALOG, VEHICLE_OPTIONS, VEHICLE_PRESETS = build_vehicle_catalog()


def parse_float(value, field_label, default=None):
    text = str(value if value is not None else "").strip()
    if not text:
        if default is not None:
            return float(default)
        raise ValueError(f"Please enter a valid number for {field_label}.")
    return float(text)


def run_prediction(payload):
    """Validate input dictionary, predict price, and return formatted response dict."""
    row = {
        "Make": str(payload.get("Make", "Hyundai")).strip() or "Unknown",
        "Model": str(payload.get("Model", "")).strip(),
        "Variant": str(payload.get("Variant", "")).strip(),
        "Fuel_Type": str(payload.get("Fuel_Type", "Petrol")).strip() or "Petrol",
        "Body_Type": str(payload.get("Body_Type", "SUV")).strip() or "SUV",
        "Engine_Type": str(payload.get("Engine_Type", "Petrol Engine")).strip() or "Unknown",
        "Cruise_Control": str(payload.get("Cruise_Control", "No")).strip() or "No",
        "Android_Auto": str(payload.get("Android_Auto", "No")).strip() or "No",
        "Apple_CarPlay": str(payload.get("Apple_CarPlay", "No")).strip() or "No",
        "Turbocharger": str(payload.get("Turbocharger", "No")).strip() or "No",
        "Battery": str(payload.get("Battery", "No Battery")).strip() or "No Battery",
        "Electric_Range": parse_float(
            payload.get("Electric_Range"), "Electric Range", default=0.0
        ),
    }

    if not row["Model"]:
        raise ValueError("Please enter or select a car Model.")
    if not row["Variant"]:
        raise ValueError("Please enter or select a car Variant.")

    for field, label in NUMERIC_FIELDS.items():
        row[field] = parse_float(payload.get(field), label)

    input_df = pd.DataFrame([row], columns=FEATURE_COLUMNS)
    prediction = max(0.0, float(model.predict(input_df)[0]))
    formatted_price, unit_text = format_indian_currency(prediction)

    return {
        "predicted_price": round(prediction, 2),
        "formatted_price": formatted_price,
        "unit_text": unit_text,
        "summary": f"{row['Make']} {row['Model']} ({row['Variant']}) • {row['Body_Type']} • {row['Fuel_Type']}",
    }


def validate_login_payload(payload):
    """Validate login credentials and return clean user dict."""
    name = str(payload.get("name", "")).strip()
    email = str(payload.get("email", "")).strip()
    password = str(payload.get("password", ""))

    if len(name) < 2:
        raise ValueError("Please enter your name (at least 2 characters).")
    if not re.match(r"^[^@\s]+@[^@\s]+\.[^@\s]+$", email):
        raise ValueError("Please enter a valid email address.")
    if len(password) < 4:
        raise ValueError("Please enter a password (at least 4 characters).")

    return {"name": name, "email": email}


@app.route("/")
def home():
    return render_template(
        "landing.html",
        user=session.get("user"),
        error="",
        form_data={},
        makes_count=len(VEHICLE_CATALOG),
        body_types=VEHICLE_OPTIONS.get("body_types", []),
        fuel_types=VEHICLE_OPTIONS.get("fuel_types", []),
        presets=VEHICLE_PRESETS,
    )


@app.route("/login", methods=["POST"])
def login():
    form_data = request.form.to_dict()
    try:
        user = validate_login_payload(form_data)
        session["user"] = user
        return redirect(url_for("estimator"))
    except ValueError as exc:
        return (
            render_template(
                "landing.html",
                user=None,
                error=str(exc),
                form_data=form_data,
                makes_count=len(VEHICLE_CATALOG),
                body_types=VEHICLE_OPTIONS.get("body_types", []),
                fuel_types=VEHICLE_OPTIONS.get("fuel_types", []),
                presets=VEHICLE_PRESETS,
            ),
            400,
        )


@app.route("/api/login", methods=["POST"])
def api_login():
    payload = request.get_json(silent=True) or request.form.to_dict()
    try:
        user = validate_login_payload(payload)
        session["user"] = user
        return jsonify({"ok": True, "user": user, "redirect": url_for("estimator")})
    except ValueError as exc:
        return jsonify({"ok": False, "error": str(exc)}), 400


@app.route("/logout")
def logout():
    session.pop("user", None)
    return redirect(url_for("home"))


@app.route("/estimator")
@app.route("/car-types")
def estimator():
    user = session.get("user")
    if not user:
        return redirect(url_for("home"))
    default_form = VEHICLE_PRESETS[1]["spec"] if len(VEHICLE_PRESETS) > 1 else {}
    return render_template(
        "index.html",
        user=user,
        form_data=default_form,
        options=VEHICLE_OPTIONS,
        presets=VEHICLE_PRESETS,
        prediction_text="",
        unit_text="",
        prediction_summary="",
        is_error=False,
    )


@app.route("/health")
def health():
    return jsonify(
        {
            "status": "ok",
            "model_loaded": model is not None,
            "features": len(FEATURE_COLUMNS),
            "makes_count": len(VEHICLE_CATALOG),
        }
    )


@app.route("/api/catalog")
def api_catalog():
    return jsonify(
        {
            "catalog": VEHICLE_CATALOG,
            "options": VEHICLE_OPTIONS,
            "presets": VEHICLE_PRESETS,
        }
    )


@app.route("/api/predict", methods=["POST"])
def api_predict():
    payload = request.get_json(silent=True) or request.form.to_dict()
    try:
        result = run_prediction(payload)
        return jsonify({"ok": True, **result})
    except Exception as exc:
        return jsonify({"ok": False, "error": str(exc)}), 400


@app.route("/predict", methods=["POST"])
def predict():
    user = session.get("user")
    form_data = request.form.to_dict()
    try:
        result = run_prediction(form_data)
        return render_template(
            "index.html",
            user=user,
            form_data=form_data,
            options=VEHICLE_OPTIONS,
            presets=VEHICLE_PRESETS,
            prediction_text=f"Estimated Car Price: {result['formatted_price']}",
            unit_text=result["unit_text"],
            prediction_summary=result["summary"],
            is_error=False,
        )
    except Exception as exc:
        return (
            render_template(
                "index.html",
                user=user,
                form_data=form_data,
                options=VEHICLE_OPTIONS,
                presets=VEHICLE_PRESETS,
                prediction_text=f"Error: {exc}",
                unit_text="",
                prediction_summary="",
                is_error=True,
            ),
            400,
        )


if __name__ == "__main__":
    port = int(os.environ.get("PORT", "5000"))
    app.run(host="127.0.0.1", port=port, debug=True, use_reloader=False)
