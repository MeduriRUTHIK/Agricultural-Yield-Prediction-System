from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware

from schemas.request_schema import PredictRequest
from services.faostat_service import get_available_crops
from services.predictor import run_prediction

from database.db import init_db
from database.history_service import save_prediction, get_history

import json

app = FastAPI(title="DataScience Powered Yield Prediction System")

# Allow frontend access
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # restrict in production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize DB
init_db()


@app.get("/")
def home():
    return {"message": "Yield Prediction Backend Running"}


@app.get("/api/crops")
def crops():
    try:
        return {"crops": get_available_crops()}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/model-metrics")
def model_metrics():
    try:
        with open("ml/model_metrics.json") as f:
            return json.load(f)
    except Exception as e:
        raise HTTPException(status_code=500, detail="Model metrics not found")


@app.post("/api/predict")
def predict(req: PredictRequest):
    try:
        result = run_prediction(
            country=req.country,
            crop=req.crop,
            season=req.season,
            year=req.year,
            lat=req.latitude,
            lon=req.longitude
        )

        # Save only if prediction succeeded
        save_prediction(
            country=req.country,
            crop=req.crop,
            season=req.season,
            year=req.year,
            lat=req.latitude,
            lon=req.longitude,
            predicted_yield=result["predicted_yield"],
            confidence=result["confidence"]
        )

        return {
            "country": req.country,
            "crop": req.crop,
            "season": req.season,
            "year": req.year,
            "latitude": req.latitude,
            "longitude": req.longitude,
            **result
        }

    except Exception as e:
        # 🔥 CLEAN ERROR (VERY IMPORTANT)
        raise HTTPException(
            status_code=500,
            detail=f"Prediction failed: {str(e)}"
        )


@app.get("/api/history")
def history():
    try:
        return {"history": get_history()}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))