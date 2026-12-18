from dataclasses import dataclass
import httpx
from tenacity import retry,  retry_if_exception_type,stop_after_attempt,wait_exponential

from traffic_ai.config import settings
from traffic_ai.logger import logger

@dataclass(frozen=True)
class RouteMetrics:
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
    def fetch_live_travel_time(self,origin:str, destination:str) -> RouteMetrics:
        url =f"{self.BASE_URL}/{origin}:{destination}/json"
        params={
            "key":settings.tomtom_api_key.get_secret_value(),
            "traffic":"true",
            "travelMode":"car",
            }

        with httpx.Client(timeout=15.0) as client:
            response = client.get(url,params=params)
            response.raise_for_status()
            data = response.json()

        summary =data["routes"][0]["summary"]
        metrics = RouteMetrics(
            travel_time_seconds = int(summary["travelTimeInSeconds"]),
            traffic_delay_seconds=int(summary.get("trafficDelayInSeconds",0)),
            distance_meters=int(summary["lengthInMeters"]),
        )
        logger.info("routing_metrics_fetched", **metrics.__dict__)
        return metrics

