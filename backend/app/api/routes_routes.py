from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.api.schemas import RouteOut
from app.database.session import get_db
from app.models.airport import Airport
from app.models.route import Route


router = APIRouter(prefix="/api", tags=["routes"])


@router.get("/routes", response_model=list[RouteOut])
def list_routes(db: Session = Depends(get_db)):
    origin_alias = Airport.__table__.alias("origin_airport")
    dest_alias = Airport.__table__.alias("dest_airport")

    q = (
        db.query(
            origin_alias.c.iata_code.label("origin"),
            dest_alias.c.iata_code.label("destination"),
            Route.distance_km,
            Route.priority_score,
        )
        .join(origin_alias, Route.origin_airport_id == origin_alias.c.id)
        .join(dest_alias, Route.destination_airport_id == dest_alias.c.id)
    )

    rows = q.all()
    return [
        RouteOut(
            origin=r.origin,
            destination=r.destination,
            distance_km=r.distance_km,
            priority_score=r.priority_score,
        )
        for r in rows
    ]

