from datetime import datetime, date

from sqlalchemy import Date, DateTime, Float, Integer, String  # noqa: F401 - Integer for num_stops
from sqlalchemy.orm import Mapped, mapped_column

from app.database.session import Base


class Flight(Base):
    __tablename__ = "flights"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    origin: Mapped[str] = mapped_column(String(3), index=True)
    destination: Mapped[str] = mapped_column(String(3), index=True)
    airline: Mapped[str] = mapped_column(String(100))
    cabin_class: Mapped[str] = mapped_column(String(20), index=True)
    price: Mapped[float] = mapped_column(Float, index=True)
    currency: Mapped[str] = mapped_column(String(3))
    departure_date: Mapped[date] = mapped_column(Date, index=True)
    return_date: Mapped[date | None] = mapped_column(Date, nullable=True)
    api_source: Mapped[str] = mapped_column(String(50))
    price_per_km: Mapped[float | None] = mapped_column(Float, nullable=True, index=True)
    num_stops: Mapped[int | None] = mapped_column(Integer, nullable=True)
    journey_minutes: Mapped[int | None] = mapped_column(Integer, nullable=True)
    booking_url: Mapped[str | None] = mapped_column(String(500), nullable=True)
    routing_summary: Mapped[str | None] = mapped_column(String(200), nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, index=True)

