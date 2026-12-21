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
    metrics_list = client.fetch_live_travel_times(
        origin=settings.origin_coords,
        destination=settings.destination_coords,    
    )

    saved_ids: list[int] = []
    for metrics in metrics_list:
        saved = repo.save_record(
            route_label=settings.route_label,
            route_variant=metrics.route_variant,
            origin=settings.origin_coords,
            destination=settings.destination_coords,
            travel_time_sec=metrics.travel_time_seconds,
            traffic_delay_sec=metrics.traffic_delay_seconds,
            distance_m=metrics.distance_meters,
        )
        saved_ids.append(saved.id)

    logger.info("ingest_job_completed", saved_record_ids=saved_ids)

if __name__ == "__main__":
    run()