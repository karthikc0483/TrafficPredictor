from datetime import datetime, timedelta,timezone
from sqlalchemy import create_engine, select
from sqlalchemy.orm import sessionmaker

from traffic_ai.config import settings
from traffic_ai.database.models import Base, TravelTimeRecord

class TrafficRepository:
    def __init__(self) ->  None:
        db_url = settings.database_url.get_secret_value()
        if db_url.startswith("postgresql://"):
            db_url = db_url.replace("postgresql://","postgresql+psycopg://",1)

        self.engine = create_engine(
            db_url,
            pool_pre_ping=True,
            pool_size=2,
            max_overflow=3
        ) 
        self.SessionLocal = sessionmaker(bind=self.engine, expire_on_commit=False)   

    def init_db(self) -> None:   
        Base.metadata.create_all(bind=self.engine)

    def save_record(
            self,
            route_label: str,
            route_variant: str,
            origin:str,
            destination:str,
            travel_time_sec:int,
            traffic_delay_sec:int,
            distance_m:int,
    ) -> TravelTimeRecord:
        record = TravelTimeRecord(
            route_label = route_label,
            route_variant=route_variant,
            origin_coords=origin,
            destination_coords = destination,
            travel_time_seconds = travel_time_sec,
            traffic_delay_seconds = traffic_delay_sec,
            distance_meters = distance_m,
        )
        with self.SessionLocal() as session:
            session.add(record)
            session.commit()
            session.refresh(record)
            return record

    def get_recent_records(self,route_label:str,days:int) -> list[TravelTimeRecord]:
            cutoff = datetime.now(timezone.utc) -timedelta(days=days)
            stmt = (
                 select(TravelTimeRecord)
                 .where(
                      TravelTimeRecord.route_label == route_label,
                      TravelTimeRecord.recorded_at >=cutoff,
                 )
                 .order_by(TravelTimeRecord.recorded_at.asc())
            )
            with self.SessionLocal() as session:
                return list(session.scalars(stmt).all())
       