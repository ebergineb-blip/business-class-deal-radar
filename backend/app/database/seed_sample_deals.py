"""
Seed sample flight deals when the database has none, so the dashboard shows data out of the box.
"""
from datetime import date, timedelta

from sqlalchemy.orm import Session

from app.models.deal import Deal
from app.models.flight import Flight
from app.services.deal_logic import create_deal_for_flight


def ensure_sample_deals(db: Session) -> int:
    """
    If there are no deals in the DB, insert sample fares (Easter 2026 and near-term).
    Returns the number of deals created (0 if already had data).
    """
    existing = db.query(Deal.id).limit(1).first()
    if existing is not None:
        return 0

    today = date.today()
    samples = [
        {"origin": "DUB", "destination": "BOS", "airline": "Aer Lingus", "price": 1350.0},
        {"origin": "DUB", "destination": "JFK", "airline": "Delta", "price": 1250.0},
        {"origin": "LHR", "destination": "JFK", "airline": "British Airways", "price": 980.0},
        {"origin": "CDG", "destination": "SIN", "airline": "Air France", "price": 1450.0},
        {"origin": "ORK", "destination": "LHR", "airline": "Aer Lingus", "price": 420.0},
    ]
    easter_2026 = date(2026, 3, 20)
    dates = [
        today + timedelta(days=14),
        today + timedelta(days=21),
        today + timedelta(days=28),
        easter_2026,
        today + timedelta(days=45),
    ]
    for i, s in enumerate(samples):
        dep = dates[i] if i < len(dates) else (today + timedelta(days=30 + i * 7))
        ret = dep + timedelta(days=7)
        flight = Flight(
            origin=s["origin"],
            destination=s["destination"],
            airline=s["airline"],
            cabin_class="BUSINESS",
            price=s["price"],
            currency="EUR",
            departure_date=dep,
            return_date=ret,
            api_source="sample",
        )
        db.add(flight)
        db.commit()
        db.refresh(flight)
        create_deal_for_flight(db, flight)
    return len(samples)
