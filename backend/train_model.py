import pandas as pd
import requests
import numpy as np
import json
import joblib

from sklearn.model_selection import train_test_split
from sklearn.metrics import r2_score, mean_squared_error
from sklearn.linear_model import LinearRegression
from sklearn.ensemble import RandomForestRegressor
from xgboost import XGBRegressor

# ---------------------------
# CONFIG
# ---------------------------
LAT = 17.3850
LON = 78.4867

NASA_URL = "https://power.larc.nasa.gov/api/temporal/daily/point"
SOIL_URL = "https://rest.isric.org/soilgrids/v2.0/properties/query"

# ---------------------------
# WEATHER FETCH
# ---------------------------
def get_yearly_weather(year):
    params = {
        "latitude": LAT,
        "longitude": LON,
        "start": f"{year}0101",
        "end": f"{year}1231",
        "parameters": "T2M,PRECTOTCORR",
        "community": "AG",
        "format": "JSON"
    }

    r = requests.get(NASA_URL, params=params)
    data = r.json()

    temps = list(data["properties"]["parameter"]["T2M"].values())
    rains = list(data["properties"]["parameter"]["PRECTOTCORR"].values())

    return np.mean(temps), np.mean(rains)

# ---------------------------
# SOIL FETCH
# ---------------------------
def get_soil_ph():
    params = {
        "lat": LAT,
        "lon": LON,
        "property": "phh2o",
        "depth": "0-5cm"
    }

    r = requests.get(SOIL_URL, params=params)
    data = r.json()

    try:
        return data["properties"]["layers"][0]["depths"][0]["values"]["mean"]
    except:
        return 7.0

# ---------------------------
# TRAIN
# ---------------------------
def train():

    df = pd.read_csv("data/faostat_clean.csv")

    print("Fetching soil...")
    soil_ph = get_soil_ph()

    weather_rows = []

    for year in df["year"].unique():
        print("Fetching weather for:", year)
        avg_temp, avg_rain = get_yearly_weather(year)
        weather_rows.append((year, avg_temp, avg_rain))

    weather_df = pd.DataFrame(weather_rows, columns=["year", "avg_temp", "avg_rain"])

    df = df.merge(weather_df, on="year")
    df["soil_ph"] = soil_ph

    X = df[[
        "area_harvested_ha",
        "production_tonnes",
        "year",
        "avg_temp",
        "avg_rain",
        "soil_ph"
    ]]

    y = df["yield_kg_per_ha"]

    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

    models = {
        "Linear Regression": LinearRegression(),
        "Random Forest": RandomForestRegressor(),
        "XGBoost": XGBRegressor()
    }

    results = {}
    best_model = None
    best_r2 = -999

    for name, model in models.items():
        model.fit(X_train, y_train)
        preds = model.predict(X_test)

        r2 = r2_score(y_test, preds)
        rmse = np.sqrt(mean_squared_error(y_test, preds))

        results[name] = {
            "R2": round(r2, 3),
            "RMSE": round(rmse, 2)
        }

        print(name, "R2:", r2)

        if r2 > best_r2:
            best_r2 = r2
            best_model = model

    joblib.dump(best_model, "ml/model.pkl")

    with open("ml/model_metrics.json", "w") as f:
        json.dump(results, f, indent=4)

    print("Training complete. Best model saved.")

if __name__ == "__main__":
    train()