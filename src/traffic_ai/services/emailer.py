import smtplib
from email.message import EmailMessage
from traffic_ai.config import settings
from traffic_ai.logger import logger
from traffic_ai.services.ai_predictor import TrafficForecastReport