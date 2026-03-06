from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database.session import get_db
from app.models.airport import Airport


router = APIRouter(prefix="/api", tags=["airports"])


@router.get("/airports")
def list_airports(db: Session = Depends(get_db)):
    airports = db.query(Airport).all()
    return [
        {
            "iata_code": a.iata_code,
            "city": a.city,
            "country": a.country,
            "latitude": a.latitude,
            "longitude": a.longitude,
        }
        for a in airports
    ]

