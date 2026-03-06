from datetime import date
from typing import Optional

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.api.schemas import DealOut
from app.database.session import get_db
from app.models.deal import Deal
from app.models.flight import Flight
from app.services.redis_cache import get_json


router = APIRouter(prefix="/api", tags=["deals"])

IRELAND_ORIGINS = {"DUB", "ORK", "SNN", "BFS"}


def _deal_row(d, f) -> dict:
    return {
        "origin": f.origin,
        "destination": f.destination,
        "airline": f.airline,
        "price": f.price,
        "currency": f.currency,
        "departure_date": f.departure_date,
        "return_date": f.return_date,
        "deal_score": d.deal_score,
        "classification": d.classification,
    }


def _apply_filters(
    items: list[dict],
    origin: Optional[str],
    destination: Optional[str],
    date_from: Optional[date],
    date_to: Optional[date],
) -> list[dict]:
    if not origin and not destination and not date_from and not date_to:
        return items
    out = []
    for row in items:
        dep = row.get("departure_date")
        if isinstance(dep, str):
            try:
                dep = date.fromisoformat(dep)
            except (TypeError, ValueError):
                dep = None
        if origin and (row.get("origin") or "").upper() != origin.upper():
            continue
        if destination and (row.get("destination") or "").upper() != destination.upper():
            continue
        if date_from and dep and dep < date_from:
            continue
        if date_to and dep and dep > date_to:
            continue
        out.append(row)
    return out


@router.get("/deals", response_model=list[DealOut])
def get_top_deals(
    db: Session = Depends(get_db),
    origin: Optional[str] = Query(None, description="Filter by origin IATA (e.g. DUB)"),
    destination: Optional[str] = Query(None, description="Filter by destination IATA"),
    date_from: Optional[date] = Query(None, description="Departure on or after this date"),
    date_to: Optional[date] = Query(None, description="Departure on or before this date"),
):
    cached = get_json("deals:top_global")
    if cached is not None:
        raw = cached[:200]
    else:
        q = (
            db.query(Deal, Flight)
            .join(Flight, Deal.flight_id == Flight.id)
            .filter(Flight.cabin_class == "BUSINESS")
            .order_by(Deal.deal_score.desc(), Flight.price.asc())
            .limit(200)
        )
        raw = [_deal_row(d, f) for d, f in q.all()]

    filtered = _apply_filters(raw, origin, destination, date_from, date_to)
    return filtered[:100]


@router.get("/deals/ireland", response_model=list[DealOut])
def get_ireland_deals(
    db: Session = Depends(get_db),
    origin: Optional[str] = Query(None, description="Filter by origin IATA (DUB, ORK, SNN, BFS)"),
    destination: Optional[str] = Query(None, description="Filter by destination IATA"),
    date_from: Optional[date] = Query(None, description="Departure on or after this date"),
    date_to: Optional[date] = Query(None, description="Departure on or before this date"),
):
    cached = get_json("deals:top_ireland")
    if cached is not None:
        raw = cached[:200]
    else:
        q = (
            db.query(Deal, Flight)
            .join(Flight, Deal.flight_id == Flight.id)
            .filter(Flight.cabin_class == "BUSINESS", Flight.origin.in_(IRELAND_ORIGINS))
            .order_by(Deal.deal_score.desc(), Flight.price.asc())
            .limit(200)
        )
        raw = [_deal_row(d, f) for d, f in q.all()]

    filtered = _apply_filters(raw, origin, destination, date_from, date_to)
    return filtered[:100]

