import pandas as pd
import joblib
import numpy as np

from services.nasa_power import fetch_nasa_power
from services.soilgrids import fetch_soilgrids
from services.faostat_service import get_crop_year_data, get_historical_yield_avg
from utils.confidence import calculate_confidence, calculate_yield_range

# Load FULL pipeline (preprocessor + model)
model = joblib.load("ml/model.pkl")


def run_prediction(country, crop, season, year, lat, lon):

    # 1️⃣ Real-time weather
    weather = fetch_nasa_power(lat, lon, year)

    # 2️⃣ Real-time soil
    soil = fetch_soilgrids(lat, lon)

    # 3️⃣ FAOSTAT baseline data
    crop_data = get_crop_year_data(country, crop, year)
    historical_avg = get_historical_yield_avg(country, crop)

    if crop_data is None:
        raise ValueError("FAOSTAT data not found for this crop/year/country")

    # 4️⃣ Build full feature input matching training features
    input_df = pd.DataFrame([{
        "crop": crop,
        "year": year,
        "area_harvested_ha": crop_data["area_harvested_ha"],
        "production_tonnes": crop_data["production_tonnes"],
        "avg_temp": weather["avg_temperature"],
        "avg_rain": weather["avg_rainfall"],
        "avg_humidity": weather["avg_humidity"],
        "soil_ph": soil["soil_ph"]
    }])

    # 5️⃣ Direct predict (pipeline handles preprocessing)
    predicted = float(model.predict(input_df)[0])

    # 6️⃣ Confidence + range
    confidence = calculate_confidence(predicted, historical_avg)
    yield_range = calculate_yield_range(predicted)

    # 7️⃣ Feature importance (only if RF or XGB)
    feature_importance = {}

    if hasattr(model.named_steps["model"], "feature_importances_"):

        preprocessor = model.named_steps["preprocessor"]
        feature_names = preprocessor.get_feature_names_out()

        importances = model.named_steps["model"].feature_importances_

        top_idx = np.argsort(importances)[::-1][:8]

        for i in top_idx:
            feature_importance[feature_names[i]] = round(float(importances[i]), 4)

    return {
        "predicted_yield": round(predicted, 2),
        "confidence": confidence,
        "yield_range": yield_range,
        "historical_yield": round(historical_avg, 2) if historical_avg else None,
        "weather_data": weather,
        "soil_data": soil,
        "feature_importance": feature_importance
    }