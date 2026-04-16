from pydantic import BaseModel

class PredictRequest(BaseModel):
    latitude: float
    longitude: float
    crop: str
    season: str
    year: int
    country: str = "India"
