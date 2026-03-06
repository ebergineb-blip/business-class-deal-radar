from datetime import date, datetime

from sqlalchemy import Date, DateTime, Float, Integer, String
from sqlalchemy.orm import Mapped, mapped_column

from app.database.session import Base


class SavedDeal(Base):
    __tablename__ = "saved_deals"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    origin: Mapped[str] = mapped_column(String(3), index=True)
    destination: Mapped[str] = mapped_column(String(3), index=True)
    airline: Mapped[str] = mapped_column(String(100))
    cabin: Mapped[str] = mapped_column(String(30), index=True)
    price_per_pax: Mapped[float] = mapped_column(Float)
    family_size: Mapped[int] = mapped_column(Integer, default=4)
    total_price: Mapped[float] = mapped_column(Float, index=True)
    currency: Mapped[str] = mapped_column(String(3))
    departure_date: Mapped[date] = mapped_column(Date, index=True)
    return_date: Mapped[date | None] = mapped_column(Date, nullable=True)
    holiday_window: Mapped[str | None] = mapped_column(String(80), nullable=True, index=True)
    source_airport: Mapped[str] = mapped_column(String(3), index=True)  # actual departure airport
    booking_link: Mapped[str | None] = mapped_column(String(500), nullable=True)
    deal_reason: Mapped[str | None] = mapped_column(String(300), nullable=True)
    num_stops: Mapped[int | None] = mapped_column(Integer, nullable=True)
    journey_minutes: Mapped[int | None] = mapped_column(Integer, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, index=True)
