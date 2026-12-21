import smtplib
from email.message import EmailMessage
from traffic_ai.config import settings
from traffic_ai.logger import logger
from traffic_ai.services.ai_predictor import TrafficForecastReport

class AlertEmailer:
    def send_forecast_email(self, report:TrafficForecastReport) -> None:
        interval = f"{settings.interval_start_hour:02d}:00–{settings.interval_end_hour:02d}:00"
        subject = f"Traffic Forecast ({interval}): {settings.route_label}"

        html_body = f"""
        <html>
          <body style="font-family: Arial, sans-serif; color: #222; line-height: 1.5;">
            <h2 style="color: #1a73e8;">Traffic Alert: {settings.route_label}</h2>
            <p><strong>Target Window:</strong> {interval} ({settings.timezone})</p>

            <h3>Today — {report.today_forecast.date_label}</h3>
            <ul>
            <li><strong>Recommended Route:</strong> {report.today_forecast.recommended_route}</li>
              <li><strong>Expected Duration:</strong> {report.today_forecast.expected_duration_minutes}</li>
              <li><strong>Time Saved:</strong> {report.today_forecast.time_saved_vs_alternate}</li>
              <li><strong>Congestion Level:</strong> {report.today_forecast.congestion_level}</li>
              <li><strong>Best Departure:</strong> {report.today_forecast.best_departure_window}</li>
              <li><strong>Insight:</strong> {report.today_forecast.reasoning}</li>
            </ul>

            <h3>Tomorrow — {report.tomorrow_forecast.date_label}</h3>
            <ul>
            <li><strong>Recommended Route:</strong> {report.tomorrow_forecast.recommended_route}</li>
              <li><strong>Expected Duration:</strong> {report.tomorrow_forecast.expected_duration_minutes}</li>
              <li><strong>Time Saved:</strong> {report.tomorrow_forecast.time_saved_vs_alternate}</li>
              <li><strong>Congestion Level:</strong> {report.tomorrow_forecast.congestion_level}</li>
              <li><strong>Best Departure:</strong> {report.tomorrow_forecast.best_departure_window}</li>
              <li><strong>Insight:</strong> {report.tomorrow_forecast.reasoning}</li>
            </ul>

            <hr style="border: none; border-top: 1px solid #ddd;" />
            <p style="font-size: 0.9em; color: #555;">
              <strong>{settings.lookback_days}-Day Trend:</strong> {report.two_week_trend_summary}
            </p>
          </body>
        </html>
        """
        msg= EmailMessage()
        msg["Subject"] =subject
        msg["From"] = settings.smtp_user
        msg["To"] = settings.alert_recipient_email
        msg.set_content(f"Today: {report.today_forecast.expected_duration_minutes} | Tomorrow:{report.tomorrow_forecast.expected_duration_minutes}")
        msg.add_alternative()

        with smtplib.SMTP(settings.smtp_host,settings.smtp_port,timeout=20) as server:
            server.starttls()
            server.login(settings.smtp_user,settings.smtp_password.get_secret_value())
            server.send_message(msg)

        logger.info("alert_email_sent",recipient =settings.alert_recipient_email)