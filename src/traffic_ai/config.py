from pydantic import Field , SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    origin_coords: str = Field(...,description="Origin 'lat,lon', e.g., '12.9716,77.5946'")
    destination_coords: str = Field(...,description="Destination 'lat,lon', e.g., '12.9352,77.6245'")
    route_label: str = Field(default="Office to Home")

    # Dual-Route Configuration
    short_route_name: str = Field(default="Short Route")
    alt_route_name: str = Field(default="Alternate Route")
    short_route_max_distance_meters: int = Field(
        default = 8300,
        description="Fallback distance threshold (meters) if TomTom returns only 1 route",
    )

    lookback_days:int = Field(default=30,ge=3,le=90)
    interval_start_hour:int = Field(default=17,ge=0,le=23) #5 PM
    interval_end_hour: int = Field(default=18,ge=0,le=23)  #6 PM
    timezone: str = Field(default="Asia/Kolkata")

    database_url: SecretStr = Field(...,description="Neon PostgreSQL Connection details")
    tomtom_api_key: SecretStr = Field(...,description="TomTom Routing API Key")
    gemini_api_key: SecretStr = Field(...,description="Google Gemini API Key")
    gemini_model: str  = Field(default="gemini-2.5-flash") 

    smtp_host: str = Field(default ="smtp.gmail.com")
    smtp_port:int = Field(default =587)
    smtp_user: str= Field(...)
    smtp_password: SecretStr = Field(...,description="Gmail App Password")
    alert_recipient_email:str = Field(...)

settings = Settings()  
    

