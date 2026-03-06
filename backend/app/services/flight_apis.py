from __future__ import annotations

from datetime import date, datetime, timedelta
from typing import Iterable

import httpx

from app.core.config import get_settings


NormalizedOffer = dict

settings = get_settings()

_amadeus_token: str | None = None
_amadeus_token_expiry: datetime | None = None


async def _get_amadeus_token(client: httpx.AsyncClient) -> str | None:
    """
    Fetch and cache an OAuth2 token for the Amadeus Self-Service API.
    Returns None if credentials are not configured.
    """
    global _amadeus_token, _amadeus_token_expiry

    if not settings.amadeus_api_key or not settings.amadeus_secret:
        return None

    if _amadeus_token and _amadeus_token_expiry and _amadeus_token_expiry > datetime.utcnow():
        return _amadeus_token

    token_url = "https://test.api.amadeus.com/v1/security/oauth2/token"
    data = {
        "grant_type": "client_credentials",
        "client_id": settings.amadeus_api_key,
        "client_secret": settings.amadeus_secret,
    }
    resp = await client.post(token_url, data=data, timeout=15.0)
    resp.raise_for_status()
    body = resp.json()
    access_token = body.get("access_token")
    expires_in = int(body.get("expires_in", 1800))

    if not access_token:
        return None

    _amadeus_token = access_token
    _amadeus_token_expiry = datetime.utcnow() + timedelta(seconds=expires_in - 60)
    return _amadeus_token


async def fetch_from_amadeus(
    client: httpx.AsyncClient,
    origin: str,
    destination: str,
    departure_date: date,
    return_date: date,
) -> Iterable[NormalizedOffer]:
    """
    Query Amadeus Flight Offers Search for round-trip BUSINESS fares.
    Uses test environment by default. Requires AMADEUS_API_KEY and AMADEUS_SECRET.
    """
    token = await _get_amadeus_token(client)
    if not token:
        return []

    url = "https://test.api.amadeus.com/v2/shopping/flight-offers"
    params = {
        "originLocationCode": origin,
        "destinationLocationCode": destination,
        "departureDate": departure_date.isoformat(),
        "returnDate": return_date.isoformat(),
        "adults": 1,
        "travelClass": "BUSINESS",
        "currencyCode": "EUR",
        "max": 10,
    }

    headers = {"Authorization": f"Bearer {token}"}

    resp = await client.get(url, params=params, headers=headers, timeout=20.0)
    resp.raise_for_status()
    data = resp.json()
    offers_raw = data.get("data") or []

    offers: list[NormalizedOffer] = []
    for offer in offers_raw:
        price_info = offer.get("price") or {}
        total_str = price_info.get("total")
        currency = price_info.get("currency", "EUR")
        if not total_str:
            continue

        try:
            total = float(total_str)
        except (TypeError, ValueError):
            continue

        itineraries = offer.get("itineraries") or []
        airline_code = "UNK"
        if itineraries:
            first_itin = itineraries[0]
            segments = first_itin.get("segments") or []
            if segments:
                seg0 = segments[0]
                airline_code = seg0.get("carrierCode") or airline_code

        offers.append(
            {
                "origin": origin,
                "destination": destination,
                "airline": airline_code,
                "cabin_class": "BUSINESS",
                "price": total,
                "currency": currency,
                "departure_date": departure_date,
                "return_date": return_date,
                "api_source": "amadeus",
            }
        )

    return offers


async def fetch_from_kiwi(
    client: httpx.AsyncClient,
    origin: str,
    destination: str,
    departure_date: date,
    return_date: date,
) -> Iterable[NormalizedOffer]:
    # TODO: implement Kiwi Tequila API integration.
    return []


async def fetch_from_skyscanner(
    client: httpx.AsyncClient,
    origin: str,
    destination: str,
    departure_date: date,
    return_date: date,
) -> Iterable[NormalizedOffer]:
    # TODO: implement Skyscanner API integration.
    return []


async def fetch_all_sources(
    origin: str,
    destination: str,
    departure_date: date,
    return_date: date,
) -> list[NormalizedOffer]:
    import httpx

    async with httpx.AsyncClient(timeout=20.0) as client:
        offers: list[NormalizedOffer] = []
        for func in (fetch_from_amadeus, fetch_from_kiwi, fetch_from_skyscanner):
            try:
                results = await func(client, origin, destination, departure_date, return_date)
                offers.extend(results)
            except Exception:
                continue
        return offers

