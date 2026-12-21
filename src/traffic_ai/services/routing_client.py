from dataclasses import dataclass
import httpx
from tenacity import retry,  retry_if_exception_type,stop_after_attempt,wait_exponential

from traffic_ai.config import settings
from traffic_ai.logger import logger

@dataclass(frozen=True)
class RouteMetrics:
    route_variant: str
    travel_time_seconds:int
    traffic_delay_seconds:int
    distance_meters:int

class RoutingClient:
    BASE_URL ="https://api.tomtom.com/routing/1/calculateRoute"
    @retry(
        stop=stop_after_attempt(3),
        wait=wait_exponential(multiplier=1,min=2,max=10),
        retry=retry_if_exception_type((httpx.RequestError,httpx.HTTPStatusError)),
        reraise=True,
    )
    def fetch_live_travel_times(self, origin: str, destination: str) -> list[RouteMetrics]:
        url =f"{self.BASE_URL}/{origin}:{destination}/json"
        params={
            "key":settings.tomtom_api_key.get_secret_value(),
            "traffic":"true",
            "travelMode":"car",
            "routeType": "fastest",
            "maxAlternatives": 1,
            }

        with httpx.Client(timeout=15.0) as client:
            response = client.get(url,params=params)
            response.raise_for_status()
            data = response.json()

        raw_routes = data["routes"][:2]
        # Sort by distance ascending so the shorter route is always index 0
        

        
        by_variant: dict[str, RouteMetrics] = {}
        for route in raw_routes:
            summary = route["summary"]
            distance_m = int(summary["lengthInMeters"])

            variant = (
                settings.short_route_name
                if distance_m <= settings.short_route_max_distance_meters
                else settings.alt_route_name
            )

            metrics = RouteMetrics(
                route_variant=variant,
                travel_time_seconds=int(summary["travelTimeInSeconds"]),
                traffic_delay_seconds=int(summary.get("trafficDelayInSeconds", 0)),
                distance_meters=distance_m,
            )
           # Keep the fastest option if both returned routes fall into the same corridor
            if (
                variant not in by_variant
                or metrics.travel_time_seconds < by_variant[variant].travel_time_seconds
            ):
                by_variant[variant] = metrics

        results = list(by_variant.values())
        for metrics in results:
            logger.info("routing_metrics_fetched", **metrics.__dict__)
        return results

