from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """
    Application Settings powered by Pydantic Settings.
    Loads variables from system environment or .env file.
    """

    # Server Configuration
    APP_NAME: str = "Auto Parts Marketplace API Gateway"
    PORT: int = 8000
    DEBUG: bool = True

    # Redis & Celery Task Queue
    REDIS_URL: str = "redis://localhost:6379/0"

    # Meta WhatsApp Cloud API (Entry Channel)
    VERIFY_TOKEN: str = "your_custom_webhook_verify_token"
    WHATSAPP_TOKEN: str = "your_meta_access_token"
    WHATSAPP_PHONE_ID: str = "your_phone_number_id"

    # Safaricom Daraja M-Pesa API (External Escrow & Payouts)
    DARAJA_CONSUMER_KEY: str = ""
    DARAJA_CONSUMER_SECRET: str = ""
    DARAJA_SHORTCODE: str = "174379"
    DARAJA_PASSKEY: str = ""

    # Micro-Insurance Partner API
    INSURANCE_API_URL: str = "https://api.insurancepartner.com/v1"
    INSURANCE_API_KEY: str = ""

    # 3PL Carrier Logistics API
    CARRIER_API_URL: str = "https://api.3plcarrier.com/v1"

    # Load configuration from .env file
    model_config = SettingsConfigDict(
        env_file=".env", env_file_encoding="utf-8", extra="ignore"
    )


# Global instance
settings = Settings()