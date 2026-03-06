"""Build booking/deep links when not provided by the API source."""
from urllib.parse import urlencode


def fallback_booking_url(origin: str, destination: str, departure: str, return_date: str | None) -> str:
    """Google Flights search as fallback when no deep link exists."""
    params = {
        "curr": "EUR",
        "departure": departure,
        "destination": destination,
        "origin": origin,
    }
    if return_date:
        params["return"] = return_date
    return "https://www.google.com/travel/flights?" + urlencode(params)
