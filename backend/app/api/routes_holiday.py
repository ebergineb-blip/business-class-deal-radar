import logging
from datetime import date, datetime
from typing import Optional

from fastapi import APIRouter, Depends, Query

logger = logging.getLogger(__name__)
from sqlalchemy.orm import Session

from app.api.schemas import HolidayDealOut
from app.database.session import get_db
from app.holidays import deal_fits_holiday, get_holiday_windows
from app.models.deal import Deal
from app.models.flight import Flight
from app.services.booking_links import fallback_booking_url
from app.services.deal_logic import FEEDER_ORIGINS, IRELAND_ORIGINS, create_deal_for_flight
from app.services.redis_cache import get_json


router = APIRouter(prefix="/api", tags=["holiday"])


def _row_to_holiday_deal(d: Deal, f: Flight, family_size: int = 4) -> dict:
    dep = f.departure_date
    ret = f.return_date
    price = float(f.price)
    total = price * family_size
    booking = f.booking_url or fallback_booking_url(
        f.origin, f.destination,
        dep.isoformat() if hasattr(dep, "isoformat") else str(dep),
        ret.isoformat() if ret and hasattr(ret, "isoformat") else (str(ret) if ret else None),
    )
    trip_days = (ret - dep).days if ret and dep else None
    usefulness = getattr(d, "usefulness_score", None)
    if usefulness is None:
        usefulness = d.deal_score
    return {
        "id": d.id,
        "origin": f.origin,
        "destination": f.destination,
        "airline": f.airline or "",
        "cabin": f.cabin_class or "BUSINESS",
        "price": price,
        "currency": f.currency or "EUR",
        "family_size": family_size,
        "total_price": total,
        "price_per_person": price,
        "departure_date": dep,
        "return_date": ret,
        "trip_length_days": trip_days,
        "routing_summary": getattr(f, "routing_summary", None),
        "num_stops": getattr(f, "num_stops", None),
        "journey_minutes": getattr(f, "journey_minutes", None),
        "deal_score": d.deal_score,
        "usefulness_score": usefulness,
        "deal_reason": getattr(d, "deal_reason", None),
        "classification": d.classification or "Normal",
        "is_repositioning": f.origin in FEEDER_ORIGINS,
        "booking_link": booking,
        "last_checked": f.created_at,
        "fare_confidence": "Live" if f.api_source and f.api_source != "demo" else "Recently verified",
    }


@router.get("/holiday-windows")
def list_holiday_windows(year: Optional[int] = Query(None)):
    return get_holiday_windows(year)


@router.get("/deals/status")
def deals_status(db: Session = Depends(get_db)):
    """Return whether the app has any deals (so the UI can show 'no data yet' vs 'no matches')."""
    try:
        any_row = (
            db.query(Deal.id)
            .join(Flight, Deal.flight_id == Flight.id)
            .filter(
                Flight.cabin_class.in_(["BUSINESS", "PREMIUM_ECONOMY", "PREMIUM ECONOMY"]),
                (Flight.api_source.is_(None)) | (Flight.api_source != "demo"),
            )
            .limit(1)
            .first()
        )
        return {"has_any_deals": any_row is not None}
    except Exception as e:
        logger.exception("deals_status failed: %s", e)
        return {"has_any_deals": False}


@router.post("/deals/seed-sample")
def seed_sample_deals(db: Session = Depends(get_db)):
    """Insert a few sample fares so you can see the table without live API keys. Uses api_source='sample' so they appear in holiday deals."""
    from datetime import timedelta

    today = date.today()
    samples = [
        {"origin": "DUB", "destination": "BOS", "airline": "Aer Lingus", "price": 1350.0},
        {"origin": "DUB", "destination": "JFK", "airline": "Delta", "price": 1250.0},
        {"origin": "LHR", "destination": "JFK", "airline": "British Airways", "price": 980.0},
        {"origin": "CDG", "destination": "SIN", "airline": "Air France", "price": 1450.0},
        {"origin": "ORK", "destination": "LHR", "airline": "Aer Lingus", "price": 420.0},
    ]
    # Spread dates: some near-term, one in Easter 2026 window (March 20)
    easter_2026 = date(2026, 3, 20)
    dates = [
        today + timedelta(days=14),
        today + timedelta(days=21),
        today + timedelta(days=28),
        easter_2026,
        today + timedelta(days=45),
    ]
    created = []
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
        created.append({"origin": flight.origin, "destination": flight.destination, "price": flight.price})
    return {"created": len(created)}


@router.get("/deals/holiday", response_model=list[HolidayDealOut])
def get_holiday_deals(
    db: Session = Depends(get_db),
    holiday_window_id: Optional[str] = Query(None, description="e.g. summer-2026"),
    family_size: int = Query(4, ge=1, le=9),
    cabin: Optional[str] = Query(None),
    max_stops: Optional[int] = Query(None, ge=0),
    origin_group: Optional[str] = Query(None, description="ireland | feeder | all"),
    min_usefulness: Optional[float] = Query(None, ge=0, le=1),
    limit: int = Query(80, ge=1, le=200),
):
    try:
        q = (
            db.query(Deal, Flight)
            .join(Flight, Deal.flight_id == Flight.id)
            .filter(
                Flight.cabin_class.in_(["BUSINESS", "PREMIUM_ECONOMY", "PREMIUM ECONOMY"]),
                (Flight.api_source.is_(None)) | (Flight.api_source != "demo"),
            )
        )
        if origin_group == "ireland":
            q = q.filter(Flight.origin.in_(IRELAND_ORIGINS))
        elif origin_group == "feeder":
            q = q.filter(Flight.origin.in_(FEEDER_ORIGINS))
        if cabin:
            q = q.filter(Flight.cabin_class.ilike(f"%{cabin}%"))
        if max_stops is not None:
            q = q.filter((Flight.num_stops.is_(None)) | (Flight.num_stops <= max_stops))
        try:
            q = q.order_by(
                Deal.usefulness_score.desc().nulls_last(),
                Deal.deal_score.desc(),
                Flight.price.asc(),
            )
        except Exception:
            q = q.order_by(Deal.deal_score.desc(), Flight.price.asc())
        q = q.limit(limit * 2)

        rows = []
        for d, f in q.all():
            if holiday_window_id and not deal_fits_holiday(f.departure_date, holiday_window_id):
                continue
            if min_usefulness is not None:
                u = getattr(d, "usefulness_score", None) if hasattr(d, "usefulness_score") else d.deal_score
                if u is None or u < min_usefulness:
                    continue
            rows.append(_row_to_holiday_deal(d, f, family_size))
            if len(rows) >= limit:
                break

        return rows[:limit]
    except Exception as e:
        logger.exception("get_holiday_deals failed: %s", e)
        return []
