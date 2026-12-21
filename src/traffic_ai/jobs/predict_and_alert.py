from traffic_ai.config import settings
from traffic_ai.database.repository import TrafficRepository
from traffic_ai.logger import configure_logging,logger
from traffic_ai.services.ai_predictor import TrafficAIPredictor
from traffic_ai.services.emailer import AlertEmailer

def run() -> None:
    configure_logging()
    logger.info("predict_job_started",lookback_days=settings.lookback_days)

    repo = TrafficRepository()
    repo.init_db()

    records = repo.get_recent_records(
        route_label=settings.route_label,
        days= settings.lookback_days,
    )

    predictor = TrafficAIPredictor()
    forecast = predictor.generate_forecast(records)

    emailer = AlertEmailer()
    emailer.send_forecast_email(forecast)

    logger.info("predict_job_completed")

if __name__ =="__main__":
    run()