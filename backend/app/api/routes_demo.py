from datetime import date, timedelta

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database.session import get_db
from app.models.flight import Flight
from app.services.deal_logic import create_deal_for_flight
from app.services.redis_cache import delete_key


router = APIRouter(prefix="/api", tags=["demo"])


@router.post("/demo/seed")
def seed_demo_deals(db: Session = Depends(get_db)):
  """
  Create a small set of demo business-class deals so the UI
  has something to display without real API keys.
  Safe to call multiple times; will just add more sample rows.
  """
  today = date.today()

  samples = [
      # Sample transatlantic
      dict(origin="BUD", destination="JFK", airline="LOT", price=950.0),
      dict(origin="OSL", destination="NRT", airline="ANA", price=1080.0),
      dict(origin="DUB", destination="BOS", airline="Aer Lingus", price=1350.0),
      dict(origin="CAI", destination="BKK", airline="Egyptair", price=890.0),
      dict(origin="DUB", destination="JFK", airline="Delta", price=1250.0),
  ]

  created = []
  for idx, s in enumerate(samples):
      dep = today + timedelta(days=10 + idx * 3)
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
          api_source="demo",
          price_per_km=None,
      )
      db.add(flight)
      db.commit()
      db.refresh(flight)
      deal = create_deal_for_flight(db, flight)
      created.append(
          {
              "origin": flight.origin,
              "destination": flight.destination,
              "airline": flight.airline,
              "price": flight.price,
              "currency": flight.currency,
              "departure_date": flight.departure_date.isoformat(),
              "return_date": flight.return_date.isoformat() if flight.return_date else None,
              "deal_score": deal.deal_score,
              "classification": deal.classification,
          }
      )

  delete_key("deals:top_global")
  delete_key("deals:top_ireland")
  return {"created": created}

