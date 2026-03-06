from __future__ import annotations

import asyncio
from datetime import date, timedelta

from sqlalchemy.orm import Session
from sqlalchemy.orm import aliased

from app.database.session import SessionLocal
from app.models.airport import Airport
from app.models.deal import Deal
from app.models.flight import Flight
from app.models.route import Route
from app.services.deal_logic import create_deal_for_flight
from app.services.flight_apis import fetch_all_sources
from app.services.redis_cache import set_json
from app.workers.celery_app import celery_app
from app.workers.route_utils import generate_routes as generate_routes_impl


def _price_per_km_for_offer(db: Session, origin: str, destination: str, price: float) -> float | None:
    origin_airport = aliased(Airport)
    dest_airport = aliased(Airport)
    route = (
        db.query(Route)
        .join(origin_airport, Route.origin_airport_id == origin_airport.id)
        .join(dest_airport, Route.destination_airport_id == dest_airport.id)
        .filter(origin_airport.iata_code == origin, dest_airport.iata_code == destination)
        .first()
    )
    if route and route.distance_km > 0:
        return price / route.distance_km
    return None


def _store_offer(db: Session, offer: dict) -> None:
    price = float(offer["price"])
    origin = offer["origin"]
    destination = offer["destination"]

    price_per_km = _price_per_km_for_offer(db, origin, destination, price)

    flight = Flight(
        origin=origin,
        destination=destination,
        airline=offer["airline"],
        cabin_class=offer.get("cabin_class", "BUSINESS"),
        price=price,
        currency=offer.get("currency", "EUR"),
        departure_date=offer["departure_date"],
        return_date=offer.get("return_date"),
        api_source=offer.get("api_source", "unknown"),
        price_per_km=price_per_km,
    )
    db.add(flight)
    db.commit()
    db.refresh(flight)
    create_deal_for_flight(db, flight)


@celery_app.task(name="app.workers.tasks.generate_routes")
def generate_routes():
    db = SessionLocal()
    try:
        generate_routes_impl(db)
    finally:
        db.close()


@celery_app.task(name="app.workers.tasks.scan_prices")
def scan_prices():
    db = SessionLocal()
    try:
        routes = db.query(Route).order_by(Route.priority_score.asc()).limit(1000).all()

        today = date.today()
        end = today + timedelta(days=30 * 11)

        date_windows: list[tuple[date, date]] = []
        current = today
        while current <= end and len(date_windows) < 60:
            for stay in range(5, 11):
                date_windows.append((current, current + timedelta(days=stay)))
            current += timedelta(days=7)

        async def run():
            for route in routes:
                origin = route.origin_airport.iata_code
                destination = route.destination_airport.iata_code
                for dep, ret in date_windows:
                    offers = await fetch_all_sources(origin, destination, dep, ret)
                    for offer in offers:
                        _store_offer(db, offer)

        asyncio.run(run())
    finally:
        db.close()


@celery_app.task(name="app.workers.tasks.build_deal_cache")
def build_deal_cache():
    db = SessionLocal()
    try:
        ireland_origins = {"DUB", "ORK", "SNN", "BFS"}

        # Top global deals by deal_score then price
        global_q = (
            db.query(Deal, Flight)
            .join(Flight, Deal.flight_id == Flight.id)
            .filter(Flight.cabin_class == "BUSINESS")
            .order_by(Deal.deal_score.desc(), Flight.price.asc())
            .limit(200)
        )
        global_deals = [
            {
                "origin": f.origin,
                "destination": f.destination,
                "airline": f.airline,
                "price": f.price,
                "currency": f.currency,
                "departure_date": f.departure_date.isoformat(),
                "return_date": f.return_date.isoformat() if f.return_date else None,
                "deal_score": d.deal_score,
                "classification": d.classification,
            }
            for d, f in global_q.all()
        ]

        ireland_q = (
            db.query(Deal, Flight)
            .join(Flight, Deal.flight_id == Flight.id)
            .filter(Flight.cabin_class == "BUSINESS", Flight.origin.in_(ireland_origins))
            .order_by(Deal.deal_score.desc(), Flight.price.asc())
            .limit(200)
        )
        ireland_deals = [
            {
                "origin": f.origin,
                "destination": f.destination,
                "airline": f.airline,
                "price": f.price,
                "currency": f.currency,
                "departure_date": f.departure_date.isoformat(),
                "return_date": f.return_date.isoformat() if f.return_date else None,
                "deal_score": d.deal_score,
                "classification": d.classification,
            }
            for d, f in ireland_q.all()
        ]

        set_json("deals:top_global", global_deals, ttl_seconds=4 * 60 * 60)
        set_json("deals:top_ireland", ireland_deals, ttl_seconds=4 * 60 * 60)
    finally:
        db.close()

