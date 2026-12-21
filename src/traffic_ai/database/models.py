from datetime import datetime, timezone
from sqlalchemy import DateTime, Index, Integer, String
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column

class Base(DeclarativeBase):
    pass

class TravelTimeRecord(Base):
    __tablename__ ="travel_time_records"

    id:Mapped[int] = mapped_column(Integer,primary_key=True,autoincrement=True)
    route_label:Mapped[str] = mapped_column(String(120),nullable=False)
    route_variant: Mapped[str] = mapped_column(String(64), nullable=False, default="Unknown")
    origin_coords :Mapped[str] =mapped_column(String(64),nullable=False)
    destination_coords:Mapped[str]=mapped_column(String(64),nullable=False)
    travel_time_seconds :Mapped[int] =mapped_column(Integer,nullable=False)
    traffic_delay_seconds :Mapped[int] =mapped_column(Integer,nullable=False)
    distance_meters :Mapped[int] =mapped_column(Integer,nullable=False)
    recorded_at:Mapped[datetime] =mapped_column(
        DateTime(timezone=True),
        default=lambda:datetime.now(timezone.utc),
        nullable=False,
    )

    __table_args__= (
        Index("ix_route_recorded_at","route_label","recorded_at"),
    )    
