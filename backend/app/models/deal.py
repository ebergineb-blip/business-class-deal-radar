from datetime import datetime

from sqlalchemy import DateTime, Float, ForeignKey, Integer, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database.session import Base


class Deal(Base):
    __tablename__ = "deals"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    flight_id: Mapped[int] = mapped_column(ForeignKey("flights.id"), index=True)
    deal_score: Mapped[float] = mapped_column(Float, index=True)
    classification: Mapped[str] = mapped_column(String(50), index=True)
    usefulness_score: Mapped[float | None] = mapped_column(Float, nullable=True, index=True)
    deal_reason: Mapped[str | None] = mapped_column(String(300), nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, index=True)

    flight = relationship("Flight")

