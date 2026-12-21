from traffic_ai.config import settings
from traffic_ai.database.repository import TrafficRepository
from traffic_ai.logger import configure_logging,logger
from traffic_ai.services.routing_client import RoutingClient

def run() -> None:
    configure_logging()
    logger.info("ingest_job_started",route = settings.route_label)   
    repo = TrafficRepository()
    repo.init_db()

    client = RoutingClient()
    metrics = client.fetch_live_travel_time(
        origin=settings.origin_coords,
        destination=settings.destination_coords,
    )

    saved = repo.save_record(
        route_label=settings.route_label,
        origin=settings.origin_coords,
        destination= settings.destination_coords,
        travel_time_sec=metrics.travel_time_seconds,
        travel_delay_sec = metrics.traffic_delay_seconds,
        distance_m = metrics.distance_meters,
    )
    logger.info("ingest_job_completed",record_id =saved.id)

if __name__ == "__main__":
    run()