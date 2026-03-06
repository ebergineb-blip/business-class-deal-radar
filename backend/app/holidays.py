"""
Irish primary school holiday windows with 2–3 day padding for travel.
Used to filter and rank family deals.
"""
from datetime import date, timedelta
from typing import Optional

# Padding days either side of official holiday (travel flexibility)
PADDING_DAYS = 3

# Irish primary school holiday windows (approximate; adjust for your year/region).
# Format: (name, start, end). We expose start - PADDING, end + PADDING.
def _w(year: int) -> list[tuple[str, date, date]]:
    return [
        ("Easter", date(year, 3, 15), date(year, 4, 15)),   # ~2 weeks
        ("Summer", date(year, 6, 25), date(year, 8, 31)), # ~8 weeks
        ("October midterm", date(year, 10, 26), date(year, 11, 2)),
        ("Christmas", date(year, 12, 22), date(year, 12, 31)),
        ("February midterm", date(year, 2, 12), date(year, 2, 16)),
        ("Bank holiday Easter Mon", date(year, 4, 1), date(year, 4, 5)),
        ("Bank holiday May", date(year, 5, 1), date(year, 5, 5)),
        ("Bank holiday June", date(year, 6, 1), date(year, 6, 2)),
        ("Bank holiday August", date(year, 8, 1), date(year, 8, 4)),
        ("Bank holiday October", date(year, 10, 28), date(year, 10, 28)),
    ]


def get_holiday_windows(year: Optional[int] = None) -> list[dict]:
    """Return holiday windows with padded start/end for the given year (default current)."""
    y = year or date.today().year
    out = []
    for name, start, end in _w(y):
        padded_start = start - timedelta(days=PADDING_DAYS)
        padded_end = end + timedelta(days=PADDING_DAYS)
        out.append({
            "id": f"{name.lower().replace(' ', '-')}-{y}",
            "name": name,
            "year": y,
            "depart_from": padded_start.isoformat(),
            "depart_by": padded_end.isoformat(),
            "start": start.isoformat(),
            "end": end.isoformat(),
        })
    # Also next year
    for name, start, end in _w(y + 1):
        padded_start = start - timedelta(days=PADDING_DAYS)
        padded_end = end + timedelta(days=PADDING_DAYS)
        out.append({
            "id": f"{name.lower().replace(' ', '-')}-{y+1}",
            "name": name,
            "year": y + 1,
            "depart_from": padded_start.isoformat(),
            "depart_by": padded_end.isoformat(),
            "start": start.isoformat(),
            "end": end.isoformat(),
        })
    return out


def deal_fits_holiday(departure_date: date, holiday_window_id: str) -> bool:
    """Check if a departure date falls within a padded holiday window."""
    for w in get_holiday_windows():
        if w["id"] != holiday_window_id:
            continue
        try:
            from_d = date.fromisoformat(w["depart_from"])
            to_d = date.fromisoformat(w["depart_by"])
        except (TypeError, ValueError):
            return False
        return from_d <= departure_date <= to_d
    return False
