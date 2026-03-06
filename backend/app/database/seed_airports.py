from __future__ import annotations

import csv
import io

import httpx
from sqlalchemy.orm import Session

from app.models.airport import Airport


REQUIRED_IATA = {
    "DUB",
    "ORK",
    "SNN",
    "BFS",
    "LHR",
    "CDG",
    "AMS",
    "FRA",
    "MAD",
    "BCN",
    "OSL",
    "ARN",
    "HEL",
    "BUD",
    "PRG",
    "IST",
    "DXB",
    "SIN",
    "HKG",
    "BKK",
    "NRT",
    "HND",
    "ICN",
    "JFK",
    "EWR",
    "BOS",
    "ORD",
    "LAX",
    "SFO",
    "SEA",
    "YVR",
    "YYZ",
    "GRU",
    "CPT",
    "JNB",
    "CAI",
    "DOH",
    "AUH",
    "SYD",
}


def _insert_airports(db: Session, rows: list[dict]) -> None:
    for a in rows:
        code = a["iata_code"].upper()
        if db.query(Airport).filter(Airport.iata_code == code).first():
            continue
        db.add(
            Airport(
                iata_code=code,
                city=a["city"],
                country=a["country"],
                latitude=float(a["latitude"]),
                longitude=float(a["longitude"]),
            )
        )
    db.commit()


def _fallback_seed() -> list[dict]:
    # Minimal safe fallback list (the "important airports" set) in case download fails.
    return [
        {"iata_code": "DUB", "city": "Dublin", "country": "Ireland", "latitude": 53.4213, "longitude": -6.2701},
        {"iata_code": "ORK", "city": "Cork", "country": "Ireland", "latitude": 51.8413, "longitude": -8.4911},
        {"iata_code": "SNN", "city": "Shannon", "country": "Ireland", "latitude": 52.7020, "longitude": -8.9248},
        {"iata_code": "BFS", "city": "Belfast", "country": "United Kingdom", "latitude": 54.6575, "longitude": -6.2158},
        {"iata_code": "LHR", "city": "London", "country": "United Kingdom", "latitude": 51.4706, "longitude": -0.4619},
        {"iata_code": "CDG", "city": "Paris", "country": "France", "latitude": 49.0097, "longitude": 2.5479},
        {"iata_code": "AMS", "city": "Amsterdam", "country": "Netherlands", "latitude": 52.3105, "longitude": 4.7683},
        {"iata_code": "FRA", "city": "Frankfurt", "country": "Germany", "latitude": 50.0379, "longitude": 8.5622},
        {"iata_code": "MAD", "city": "Madrid", "country": "Spain", "latitude": 40.4722, "longitude": -3.5608},
        {"iata_code": "BCN", "city": "Barcelona", "country": "Spain", "latitude": 41.2974, "longitude": 2.0833},
        {"iata_code": "OSL", "city": "Oslo", "country": "Norway", "latitude": 60.1939, "longitude": 11.1004},
        {"iata_code": "ARN", "city": "Stockholm", "country": "Sweden", "latitude": 59.6519, "longitude": 17.9186},
        {"iata_code": "HEL", "city": "Helsinki", "country": "Finland", "latitude": 60.3172, "longitude": 24.9633},
        {"iata_code": "BUD", "city": "Budapest", "country": "Hungary", "latitude": 47.4399, "longitude": 19.2610},
        {"iata_code": "PRG", "city": "Prague", "country": "Czech Republic", "latitude": 50.1008, "longitude": 14.2600},
        {"iata_code": "IST", "city": "Istanbul", "country": "Turkey", "latitude": 41.2753, "longitude": 28.7519},
        {"iata_code": "DXB", "city": "Dubai", "country": "United Arab Emirates", "latitude": 25.2532, "longitude": 55.3657},
        {"iata_code": "DOH", "city": "Doha", "country": "Qatar", "latitude": 25.2731, "longitude": 51.6081},
        {"iata_code": "AUH", "city": "Abu Dhabi", "country": "United Arab Emirates", "latitude": 24.4330, "longitude": 54.6511},
        {"iata_code": "CAI", "city": "Cairo", "country": "Egypt", "latitude": 30.1219, "longitude": 31.4056},
        {"iata_code": "CPT", "city": "Cape Town", "country": "South Africa", "latitude": -33.9693, "longitude": 18.5972},
        {"iata_code": "JNB", "city": "Johannesburg", "country": "South Africa", "latitude": -26.1337, "longitude": 28.2420},
        {"iata_code": "SIN", "city": "Singapore", "country": "Singapore", "latitude": 1.3644, "longitude": 103.9915},
        {"iata_code": "HKG", "city": "Hong Kong", "country": "Hong Kong", "latitude": 22.3080, "longitude": 113.9185},
        {"iata_code": "BKK", "city": "Bangkok", "country": "Thailand", "latitude": 13.6900, "longitude": 100.7500},
        {"iata_code": "NRT", "city": "Tokyo Narita", "country": "Japan", "latitude": 35.7720, "longitude": 140.3920},
        {"iata_code": "HND", "city": "Tokyo Haneda", "country": "Japan", "latitude": 35.5494, "longitude": 139.7798},
        {"iata_code": "ICN", "city": "Seoul", "country": "South Korea", "latitude": 37.4691, "longitude": 126.4505},
        {"iata_code": "JFK", "city": "New York", "country": "USA", "latitude": 40.6413, "longitude": -73.7781},
        {"iata_code": "EWR", "city": "Newark", "country": "USA", "latitude": 40.6895, "longitude": -74.1745},
        {"iata_code": "BOS", "city": "Boston", "country": "USA", "latitude": 42.3656, "longitude": -71.0096},
        {"iata_code": "ORD", "city": "Chicago", "country": "USA", "latitude": 41.9742, "longitude": -87.9073},
        {"iata_code": "LAX", "city": "Los Angeles", "country": "USA", "latitude": 33.9416, "longitude": -118.4085},
        {"iata_code": "SFO", "city": "San Francisco", "country": "USA", "latitude": 37.6213, "longitude": -122.3790},
        {"iata_code": "SEA", "city": "Seattle", "country": "USA", "latitude": 47.4502, "longitude": -122.3088},
        {"iata_code": "YVR", "city": "Vancouver", "country": "Canada", "latitude": 49.1951, "longitude": -123.1779},
        {"iata_code": "YYZ", "city": "Toronto", "country": "Canada", "latitude": 43.6777, "longitude": -79.6248},
        {"iata_code": "GRU", "city": "Sao Paulo", "country": "Brazil", "latitude": -23.4356, "longitude": -46.4731},
        {"iata_code": "SYD", "city": "Sydney", "country": "Australia", "latitude": -33.9399, "longitude": 151.1753},
    ]


def seed_airports(db: Session, target_count: int = 320) -> None:
    """
    Seed 300+ airports into the DB on first run.

    Strategy:
    - Prefer downloading `ourairports.com` dataset and selecting a capped set of
      scheduled-service large/medium airports (keeps route count manageable).
    - Ensure the spec's required airports are present.
    - Fall back to a small built-in list if download is unavailable.
    """
    if db.query(Airport).count() >= 300:
        return

    rows: list[dict] = []
    try:
        url = "https://ourairports.com/data/airports.csv"
        resp = httpx.get(url, timeout=30.0)
        resp.raise_for_status()

        reader = csv.DictReader(io.StringIO(resp.text))
        candidates: list[dict] = []
        for r in reader:
            iata = (r.get("iata_code") or "").strip().upper()
            if not iata:
                continue
            if (r.get("scheduled_service") or "").strip().lower() != "yes":
                continue
            t = (r.get("type") or "").strip().lower()
            if t not in {"large_airport", "medium_airport"}:
                continue
            try:
                lat = float(r.get("latitude_deg") or "")
                lon = float(r.get("longitude_deg") or "")
            except Exception:
                continue
            candidates.append(
                {
                    "iata_code": iata,
                    "city": (r.get("municipality") or "Unknown").strip()[:100] or "Unknown",
                    "country": (r.get("iso_country") or "Unknown").strip()[:100] or "Unknown",
                    "latitude": lat,
                    "longitude": lon,
                    "type": t,
                }
            )

        # Deterministic selection: large first, then medium.
        candidates.sort(key=lambda x: (0 if x["type"] == "large_airport" else 1, x["country"], x["city"], x["iata_code"]))

        selected = candidates[:target_count]
        selected_codes = {x["iata_code"] for x in selected}

        # Ensure required airports are included.
        required_missing = REQUIRED_IATA - selected_codes
        if required_missing:
            extras = [c for c in candidates if c["iata_code"] in required_missing]
            selected.extend(extras)

        # Enforce cap while keeping required airports.
        selected_unique: dict[str, dict] = {}
        for s in selected:
            selected_unique[s["iata_code"]] = s

        # If still too small (rare), just fall back to built-in.
        rows = list(selected_unique.values())
        if len(rows) < 300:
            rows.extend(_fallback_seed())
    except Exception:
        rows = _fallback_seed()

    # Normalize to expected keys
    normalized = [
        {
            "iata_code": r["iata_code"],
            "city": r.get("city", "Unknown"),
            "country": r.get("country", "Unknown"),
            "latitude": r.get("latitude"),
            "longitude": r.get("longitude"),
        }
        for r in rows
        if r.get("iata_code") and r.get("latitude") is not None and r.get("longitude") is not None
    ]

    _insert_airports(db, normalized)

