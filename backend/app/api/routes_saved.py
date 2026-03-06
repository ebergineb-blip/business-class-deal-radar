from datetime import date, datetime
from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Query
from pydantic import BaseModel
from sqlalchemy.orm import Session

from app.api.schemas import SavedDealOut
from app.database.session import get_db
from app.models.saved_deal import SavedDeal


router = APIRouter(prefix="/api", tags=["saved"])


class SaveDealIn(BaseModel):
    origin: str
    destination: str
    airline: str
    cabin: str
    price_per_pax: float
    family_size: int = 4
    total_price: float
    currency: str = "EUR"
    departure_date: date
    return_date: Optional[date] = None
    holiday_window: Optional[str] = None
    source_airport: str
    booking_link: Optional[str] = None
    deal_reason: Optional[str] = None
    num_stops: Optional[int] = None
    journey_minutes: Optional[int] = None


@router.post("/saved-deals", response_model=SavedDealOut)
def save_deal(body: SaveDealIn, db: Session = Depends(get_db)):
    row = SavedDeal(
        origin=body.origin.upper(),
        destination=body.destination.upper(),
        airline=body.airline,
        cabin=body.cabin,
        price_per_pax=body.price_per_pax,
        family_size=body.family_size,
        total_price=body.total_price,
        currency=body.currency,
        departure_date=body.departure_date,
        return_date=body.return_date,
        holiday_window=body.holiday_window,
        source_airport=body.source_airport.upper(),
        booking_link=body.booking_link,
        deal_reason=body.deal_reason,
        num_stops=body.num_stops,
        journey_minutes=body.journey_minutes,
    )
    db.add(row)
    db.commit()
    db.refresh(row)
    return row


@router.get("/saved-deals", response_model=list[SavedDealOut])
def list_saved_deals(
    db: Session = Depends(get_db),
    limit: int = Query(100, ge=1, le=500),
):
    rows = db.query(SavedDeal).order_by(SavedDeal.created_at.desc()).limit(limit).all()
    return rows


@router.get("/saved-deals/history", response_model=list[SavedDealOut])
def deal_history(
    db: Session = Depends(get_db),
    destination: Optional[str] = Query(None),
    origin: Optional[str] = Query(None),
    limit: int = Query(50, ge=1, le=200),
):
    q = db.query(SavedDeal).order_by(SavedDeal.created_at.desc())
    if destination:
        q = q.filter(SavedDeal.destination == destination.upper())
    if origin:
        q = q.filter(SavedDeal.origin == origin.upper())
    return q.limit(limit).all()


@router.delete("/saved-deals/{saved_id}")
def delete_saved_deal(saved_id: int, db: Session = Depends(get_db)):
    row = db.query(SavedDeal).filter(SavedDeal.id == saved_id).first()
    if not row:
        raise HTTPException(status_code=404, detail="Saved deal not found")
    db.delete(row)
    db.commit()
    return {"ok": True}
