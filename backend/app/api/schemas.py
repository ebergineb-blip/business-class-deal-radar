from datetime import date, datetime
from typing import Optional

from pydantic import BaseModel


class DealOut(BaseModel):
    origin: str
    destination: str
    airline: str
    price: float
    currency: str
    departure_date: date
    return_date: Optional[date] = None
    deal_score: float
    classification: str


class HolidayDealOut(BaseModel):
    id: Optional[int] = None
    origin: str
    destination: str
    airline: str
    cabin: str
    price: float
    currency: str
    family_size: int = 4
    total_price: float
    price_per_person: float
    departure_date: date
    return_date: Optional[date] = None
    trip_length_days: Optional[int] = None
    routing_summary: Optional[str] = None
    num_stops: Optional[int] = None
    journey_minutes: Optional[int] = None
    deal_score: float
    usefulness_score: Optional[float] = None
    deal_reason: Optional[str] = None
    classification: str
    is_repositioning: bool = False
    booking_link: str
    last_checked: Optional[datetime] = None
    fare_confidence: Optional[str] = None


class SavedDealOut(BaseModel):
    id: int
    origin: str
    destination: str
    airline: str
    cabin: str
    price_per_pax: float
    family_size: int
    total_price: float
    currency: str
    departure_date: date
    return_date: Optional[date] = None
    holiday_window: Optional[str] = None
    source_airport: str
    booking_link: Optional[str] = None
    deal_reason: Optional[str] = None
    num_stops: Optional[int] = None
    journey_minutes: Optional[int] = None
    created_at: datetime


class RouteOut(BaseModel):
    origin: str
    destination: str
    distance_km: float
    priority_score: float


class HistoryPoint(BaseModel):
    date: date
    min_price: float
    avg_price: float
    max_price: float


class HistoryOut(BaseModel):
    origin: str
    destination: str
    currency: str
    points: list[HistoryPoint]

