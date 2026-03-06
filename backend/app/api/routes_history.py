from datetime import date

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import func
from sqlalchemy.orm import Session

from app.api.schemas import HistoryOut, HistoryPoint
from app.database.session import get_db
from app.models.flight import Flight


router = APIRouter(prefix="/api", tags=["history"])


@router.get("/history", response_model=HistoryOut)
def get_history(
    origin: str = Query(..., min_length=3, max_length=3),
    destination: str = Query(..., min_length=3, max_length=3),
    db: Session = Depends(get_db),
):
    origin = origin.upper()
    destination = destination.upper()

    q = (
        db.query(
            Flight.departure_date.label("date"),
            func.min(Flight.price).label("min_price"),
            func.avg(Flight.price).label("avg_price"),
            func.max(Flight.price).label("max_price"),
            Flight.currency.label("currency"),
        )
        .filter(
            Flight.origin == origin,
            Flight.destination == destination,
            Flight.cabin_class == "BUSINESS",
        )
        .group_by(Flight.departure_date, Flight.currency)
        .order_by(Flight.departure_date.asc())
    )

    rows = q.all()
    if not rows:
        raise HTTPException(status_code=404, detail="No history for this route")

    currency = rows[0].currency
    points = [
        HistoryPoint(
            date=row.date if isinstance(row.date, date) else row.date.date(),
            min_price=float(row.min_price),
            avg_price=float(row.avg_price),
            max_price=float(row.max_price),
        )
        for row in rows
    ]
    return HistoryOut(origin=origin, destination=destination, currency=currency, points=points)

