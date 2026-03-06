from sqlalchemy import Float, ForeignKey, Integer
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database.session import Base


class Route(Base):
    __tablename__ = "routes"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    origin_airport_id: Mapped[int] = mapped_column(ForeignKey("airports.id"), index=True)
    destination_airport_id: Mapped[int] = mapped_column(ForeignKey("airports.id"), index=True)
    distance_km: Mapped[float] = mapped_column(Float)
    priority_score: Mapped[float] = mapped_column(Float, default=3.0, index=True)

    origin_airport = relationship("Airport", foreign_keys=[origin_airport_id])
    destination_airport = relationship("Airport", foreign_keys=[destination_airport_id])

