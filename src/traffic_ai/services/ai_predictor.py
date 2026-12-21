from datetime import datetime, timedelta
from zoneinfo import ZoneInfo
from google import genai
from google.genai import types
from pydantic import BaseModel,Field

from traffic_ai.config import settings
from traffic_ai.database.models import TravelTimeRecord
from traffic_ai.logger import logger

class DayForecast(BaseModel):
    date_label: str=Field(...,description="Date and Day of week, eg:'Monday,Dec 7'")
    recommended_route: str = Field(..., description="Recommended route name to take")
    expected_duration_minutes:str=Field(...,description="Predicted range, eg:'30-35 mins'")
        time_saved_vs_alternate: str = Field(..., description="Estimated time saved vs the other route, e.g., 'Saves ~8–12 mins' or 'Negligible (~1 min); take shorter route'")
    congestion_level:str=Field(...,description="Low, Moderate, High or Severe")
    best_departure_window: str= Field(...,description="Optimal 15 min slot within the interval")
    reasoning:str=Field(...,description="Brief data-backed rationale referencing historical patterns")

class TrafficForecastReport(BaseModel):
    today_forecast : DayForecast
    tomorrow_forecast :DayForecast
    two_week_trend_summary: str = Field(...,description="Key pattern observed over the lookback period")

class TrafficAIPredictor:
    def __init__(self) -> None:
        self.client =genai.Client(api_key=settings.gemini_api_key.get_secret_value())
        self.tz = ZoneInfo(settings.timezone)

    def __format_history(self, records : list[TravelTimeRecord]) -> str:
        lines   = []
        for r in records:
            local_dt = r.recorded_at.astimezone(self.tz)    
            mins = round(r.travel_time_seconds/60,1)
            delay_mins = round(r.traffic_delay_seconds/60,1)
            dist_km = round(r.distance_meters / 1000, 1)
            lines.append(
                f"{local_dt.strftime('%Y-%m-%d (%a) %H:%M')} | "
                f"Route: {r.route_variant} ({dist_km} km) | "
                f"Duration: {mins} min | Traffic Delay: {delay_mins} min"
            )
        return "\n".join(lines)
    
    def generate_forecast(self, records: list[TravelTimeRecord]) -> TrafficForecastReport:
        now_local = datetime.now(self.tz)
        today_str = now_local.strftime("%A, %Y-%m-%d")
        tomorrow_str = (now_local + timedelta(days=1)).strftime("%A, %Y-%m-%d")
        interval_str = f"{settings.interval_start_hour:02d}:00 to {settings.interval_end_hour:02d}:00"

        history_text = self.__format_history(records)
        if not history_text:
            history_text ="No historical records available yet. Provide a cautious baseline estimate."

        prompt = f"""
        You are a senior traffic analytics AI. Analyze the historical travel time data for the commute "{settings.route_label}"
        collected over the past {settings.lookback_days} days during the {interval_str} ({settings.timezone}) window.
        Both routes ("{settings.short_route_name}" and "{settings.alt_route_name}") were recorded at each timestamp for direct comparison.

        Historical Data:
        {history_text}

        Task:
        Predict traffic conditions for the {interval_str} window for :
        1.Today :{today_str}
        2.Tomorrow : {tomorrow_str}

        For BOTH today and tomorrow:
        - Compare "{settings.short_route_name}" vs "{settings.alt_route_name}" and recommend which route to take.
        - Quantify the expected time saved compared to the other route. If the time difference is under 3 minutes, prefer "{settings.short_route_name}" to save distance.
        - Recommend the best departure window within {interval_str}.
        
        Weight same-day-of-week-patterns (eg, Mondays vs Fridays) and recent trend shifts heavily.
        Be concise, specific and actionable.
        """
        logger.info("invoking_gemini_forecast",record_count=len(records),model=settings.gemini_model)

        response = self.client.models.generate_content(
            model = settings.gemini_model,
            contents = prompt,
            config = types.GenerateContentConfig(
                response_mime_type="application/json",
                response_schema = TrafficForecastReport,
                temperature =0.2,
            )
        )
        return TrafficForecastReport.model_validate_json(response.text)
            