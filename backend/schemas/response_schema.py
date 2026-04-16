from pydantic import BaseModel
from typing import Dict, List, Optional

class PredictResponse(BaseModel):
    country: str
    crop: str
    season: str
    year: int
    latitude: float
    longitude: float
    predicted_yield: float
    confidence: float
    yield_range: List[float]
    historical_yield: Optional[float]
    weather_data: Dict
    soil_data: Dict
    feature_importance: Dict
