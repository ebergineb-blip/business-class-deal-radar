from __future__ import annotations

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.models.flight import Flight
from app.models.deal import Deal


def compute_average_price_for_route(db: Session, origin: str, destination: str) -> float | None:
    stmt = (
        select(func.avg(Flight.price))
        .where(
            Flight.origin == origin,
            Flight.destination == destination,
            Flight.cabin_class == "BUSINESS",
        )
    )
    result = db.execute(stmt).scalar()
    return float(result) if result is not None else None


def classify_deal(price: float, avg_price: float | None, destination: str) -> tuple[float, str]:
    deal_score = 0.0
    if avg_price and avg_price > 0:
        deal_score = (avg_price - price) / avg_price

    north_america = {"JFK", "EWR", "BOS", "ORD", "LAX", "SFO", "SEA", "YVR", "YYZ"}
    asia = {"SIN", "HKG", "BKK", "NRT", "HND", "ICN"}
    australia = {"SYD", "MEL", "BNE", "PER"}

    classification = "Normal"

    if destination in north_america and price < 1200:
        classification = "Possible Error Fare"
    elif destination in asia and price < 1500:
        classification = "Possible Error Fare"
    elif destination in australia and price < 2000:
        classification = "Possible Error Fare"
    elif avg_price:
        if price < 0.7 * avg_price:
            classification = "Very Good Deal"
        elif price < 0.85 * avg_price:
            classification = "Good Deal"

    return deal_score, classification


# Ireland = direct from Ireland; feeder = reposition from LHR/MAD/AMS/CDG
IRELAND_ORIGINS = {"DUB", "ORK", "SNN", "BFS"}
FEEDER_ORIGINS = {"LHR", "MAD", "AMS", "CDG"}

CABIN_WEIGHT = {"BUSINESS": 1.0, "PREMIUM_ECONOMY": 0.75, "ECONOMY": 0.4}

def _usefulness_score(
    deal_score: float,
    cabin_class: str,
    num_stops: int | None,
    origin: str,
) -> float:
    weight = CABIN_WEIGHT.get((cabin_class or "BUSINESS").upper(), 0.5)
    stops_penalty = 1.0 / (1 + (num_stops or 0))
    reposition_penalty = 0.85 if origin in FEEDER_ORIGINS else 1.0
    return max(0.0, deal_score * weight * stops_penalty * reposition_penalty)


def _deal_reason(
    classification: str,
    cabin_class: str,
    origin: str,
    destination: str,
) -> str:
    cabin = (cabin_class or "business").replace("_", " ").lower()
    if origin in FEEDER_ORIGINS:
        return f"Strong {cabin} fare ex-{origin}; requires repositioning from Ireland."
    if classification == "Possible Error Fare":
        return f"Exceptional {cabin} price; book quickly."
    if classification == "Very Good Deal":
        return f"Excellent {cabin} fare for school holidays."
    if classification == "Good Deal":
        return f"Good {cabin} fare from Ireland."
    return f"Solid {cabin} option from Ireland."


def create_deal_for_flight(db: Session, flight: Flight) -> Deal:
    avg_price = compute_average_price_for_route(db, flight.origin, flight.destination)
    deal_score, classification = classify_deal(flight.price, avg_price, flight.destination)
    usefulness = _usefulness_score(
        deal_score,
        flight.cabin_class or "BUSINESS",
        getattr(flight, "num_stops", None),
        flight.origin,
    )
    reason = _deal_reason(
        classification,
        flight.cabin_class or "BUSINESS",
        flight.origin,
        flight.destination,
    )
    deal = Deal(
        flight_id=flight.id,
        deal_score=deal_score,
        classification=classification,
        usefulness_score=usefulness,
        deal_reason=reason,
    )
    db.add(deal)
    db.commit()
    db.refresh(deal)
    return deal

