import pandas as pd
import requests
import numpy as np
import json
import joblib

from sklearn.model_selection import train_test_split
from sklearn.metrics import r2_score, mean_squared_error
from sklearn.compose import ColumnTransformer
from sklearn.preprocessing import OneHotEncoder
from sklearn.pipeline import Pipeline
from sklearn.linear_model import LinearRegression
from sklearn.ensemble import RandomForestRegressor
from xgboost import XGBRegressor
from sklearn.impute import SimpleImputer


LAT = 17.3850
LON = 78.4867

NASA_URL = "https://power.larc.nasa.gov/api/temporal/daily/point"
SOIL_URL = "https://rest.isric.org/soilgrids/v2.0/properties/query"


# ----------------------------
# NASA WEATHER
# ----------------------------
def get_yearly_weather(year):
    params = {
        "latitude": LAT,
        "longitude": LON,
        "start": f"{year}0101",
        "end": f"{year}1231",
        "parameters": "T2M,PRECTOTCORR,RH2M",
        "community": "AG",
        "format": "JSON"
    }

    try:
        r = requests.get(NASA_URL, params=params, timeout=20)

        if r.status_code != 200:
            print(f"NASA API failed for {year}")
            return 28, 5, 70

        data = r.json()

        temps = [v for v in data["properties"]["parameter"]["T2M"].values() if v is not None]
        rains = [v for v in data["properties"]["parameter"]["PRECTOTCORR"].values() if v is not None]
        humidity = [v for v in data["properties"]["parameter"]["RH2M"].values() if v is not None]

        avg_temp = np.mean(temps) if temps else 28
        avg_rain = np.mean(rains) if rains else 5
        avg_humidity = np.mean(humidity) if humidity else 70

        return avg_temp, avg_rain, avg_humidity

    except Exception as e:
        print(f"NASA Exception for {year}: {e}")
        return 28, 5, 70


# ----------------------------
# SOIL DATA
# ----------------------------
def get_soil_ph():
    try:
        r = requests.get(
            SOIL_URL,
            params={
                "lat": LAT,
                "lon": LON,
                "property": "phh2o",
                "depth": "0-5cm"
            },
            timeout=20
        )

        if r.status_code != 200:
            print("Soil API failed")
            return 7.0

        data = r.json()
        return data["properties"]["layers"][0]["depths"][0]["values"]["mean"]

    except Exception as e:
        print("Soil API Exception:", e)
        return 7.0


# ----------------------------
# TRAIN FUNCTION
# ----------------------------
def train():

    print("Loading FAOSTAT data...")
    df = pd.read_csv("data/faostat_clean.csv")
    df["year"] = df["year"].astype(int)

    print("Rows before climate merge:", len(df))

    soil_ph = get_soil_ph()
    print("Soil pH:", soil_ph)

    # Fetch weather per year
    weather_rows = []
    for year in sorted(df["year"].unique()):
        print(f"Fetching NASA weather for {year}")
        avg_temp, avg_rain, avg_humidity = get_yearly_weather(year)
        weather_rows.append((year, avg_temp, avg_rain, avg_humidity))

    weather_df = pd.DataFrame(
        weather_rows,
        columns=["year", "avg_temp", "avg_rain", "avg_humidity"]
    )

    # Force datatype consistency
    weather_df["year"] = weather_df["year"].astype(int)

    print("Weather rows fetched:", len(weather_df))

    # LEFT JOIN (safe)
    df = df.merge(weather_df, on="year", how="left")

    # Add soil column
    df["soil_ph"] = soil_ph

    # Fill any missing climate values
    df["avg_temp"] = df["avg_temp"].fillna(28)
    df["avg_rain"] = df["avg_rain"].fillna(5)
    df["avg_humidity"] = df["avg_humidity"].fillna(70)

    print("Rows after merge:", len(df))

    if len(df) < 5:
        print("❌ Not enough data to train model.")
        return

    # ----------------------------
    # FEATURES
    # ----------------------------
    X = df[
        [
            "crop",
            "year",
            "area_harvested_ha",
            "production_tonnes",
            "avg_temp",
            "avg_rain",
            "avg_humidity",
            "soil_ph"
        ]
    ]

    y = df["yield_kg_per_ha"]

    cat_cols = ["crop"]
    num_cols = [
        "year",
        "area_harvested_ha",
        "production_tonnes",
        "avg_temp",
        "avg_rain",
        "avg_humidity",
        "soil_ph"
    ]

    numeric_transformer = Pipeline(steps=[
        ("imputer", SimpleImputer(strategy="mean"))
    ])

    categorical_transformer = Pipeline(steps=[
        ("imputer", SimpleImputer(strategy="most_frequent")),
        ("encoder", OneHotEncoder(handle_unknown="ignore"))
    ])

    preprocessor = ColumnTransformer(
        transformers=[
            ("cat", categorical_transformer, cat_cols),
            ("num", numeric_transformer, num_cols)
        ]
    )

    models = {
        "Linear Regression": LinearRegression(),
        "Random Forest": RandomForestRegressor(n_estimators=300, random_state=42),
        "XGBoost": XGBRegressor(n_estimators=300, random_state=42, verbosity=0)
    }

    results = {}
    best_pipeline = None
    best_r2 = -999

    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42
    )

    # ----------------------------
    # MODEL TRAINING LOOP
    # ----------------------------
    for name, model in models.items():

        pipeline = Pipeline(steps=[
            ("preprocessor", preprocessor),
            ("model", model)
        ])

        pipeline.fit(X_train, y_train)
        preds = pipeline.predict(X_test)

        r2 = r2_score(y_test, preds)
        rmse = np.sqrt(mean_squared_error(y_test, preds))

        results[name] = {
            "R2": round(r2, 4),
            "RMSE": round(rmse, 2)
        }

        print(f"{name} -> R2: {r2:.4f}, RMSE: {rmse:.2f}")

        if r2 > best_r2:
            best_r2 = r2
            best_pipeline = pipeline

    # Save best model
    joblib.dump(best_pipeline, "ml/model.pkl")

    # Save metrics
    with open("ml/model_metrics.json", "w") as f:
        json.dump(results, f, indent=4)

    print("\n✅ Training complete.")
    print("✅ Best model saved to ml/model.pkl")
    print("✅ Metrics saved to ml/model_metrics.json")


if __name__ == "__main__":
    train()