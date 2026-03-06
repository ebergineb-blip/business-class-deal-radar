from __future__ import annotations

from math import asin, cos, radians, sin, sqrt

from sqlalchemy.orm import Session

from app.models.airport import Airport
from app.models.route import Route


IRELAND_ORIGINS = {"DUB", "ORK", "SNN", "BFS"}
EUROPE_ORIGINS = {"LHR", "CDG", "AMS", "FRA", "MAD", "OSL", "BUD", "PRG"}


def haversine_km(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    r = 6371.0
    dlat = radians(lat2 - lat1)
    dlon = radians(lon2 - lon1)
    a = sin(dlat / 2) ** 2 + cos(radians(lat1)) * cos(radians(lat2)) * sin(dlon / 2) ** 2
    c = 2 * asin(sqrt(a))
    return r * c


def generate_routes(db: Session) -> None:
    airports = db.query(Airport).all()
    by_code = {a.iata_code: a for a in airports}
    codes = list(by_code.keys())

    existing = {
        (r.origin_airport_id, r.destination_airport_id)
        for r in db.query(Route.origin_airport_id, Route.destination_airport_id).all()
    }

    new_routes: list[Route] = []

    for origin_code in codes:
        for dest_code in codes:
            if origin_code == dest_code:
                continue

            origin = by_code[origin_code]
            dest = by_code[dest_code]

            if (origin.id, dest.id) in existing:
                continue

            distance = haversine_km(origin.latitude, origin.longitude, dest.latitude, dest.longitude)

            if origin_code in IRELAND_ORIGINS:
                priority = 1.0
            elif origin_code in EUROPE_ORIGINS:
                priority = 2.0
            else:
                priority = 3.0

            route = Route(
                origin_airport_id=origin.id,
                destination_airport_id=dest.id,
                distance_km=distance,
                priority_score=priority,
            )
            new_routes.append(route)

    if new_routes:
        db.bulk_save_objects(new_routes)
        db.commit()

