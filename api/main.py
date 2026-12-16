"""Prediction API. Week 7 replaces the baseline rule with the trained LightGBM model.

Run: uvicorn api.main:app --reload
"""
from fastapi import FastAPI
from pydantic import BaseModel, Field

app = FastAPI(title="DB delay predictor", version="0.1.0")


class StopRequest(BaseModel):
    station_eva: str = Field(examples=["8000105"])
    train_type: str = Field(examples=["ICE"])
    planned_arrival: str = Field(description="ISO time, German local time", examples=["2025-09-12T17:42:00"])
    prev_departure_delay_min: float = Field(ge=0, examples=[4])


class Prediction(BaseModel):
    probability_late: float
    is_late: bool
    model: str


@app.get("/health")
def health() -> dict:
    return {"status": "ok"}


@app.post("/predict", response_model=Prediction)
def predict(stop: StopRequest) -> Prediction:
    # Placeholder: previous-stop baseline squashed into a probability.
    prob = min(1.0, stop.prev_departure_delay_min / 12)
    return Prediction(probability_late=round(prob, 3), is_late=stop.prev_departure_delay_min >= 6, model="baseline-previous-stop")
