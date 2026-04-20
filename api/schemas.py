from datetime import datetime

from pydantic import BaseModel, Field


class CitiesResponse(BaseModel):
    cities: list[str]


class PollutantSnapshot(BaseModel):
    pollutant: str
    value: float
    timestamp: datetime


class ImpactResponse(BaseModel):
    city: str
    score: float
    risk_level: str
    current_pollution_level: float = Field(description="Sum of the latest PM2.5, CO, and NO2 values.")
    calculated_at: datetime
    pollutant_breakdown: list[PollutantSnapshot]


class TopPollutedCity(BaseModel):
    city: str
    score: float
    risk_level: str
    calculated_at: datetime


class TopPollutedResponse(BaseModel):
    cities: list[TopPollutedCity]


class TrendPoint(BaseModel):
    pollutant: str
    value: float
    timestamp: datetime
    is_anomaly: bool


class TrendResponse(BaseModel):
    city: str
    points: list[TrendPoint]

