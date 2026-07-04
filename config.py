import os
from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    # Gemini API settings (Default to empty string to handle missing key gracefully at runtime)
    gemini_api_key: str = Field("", validation_alias="GEMINI_API_KEY")
    gemini_model: str = Field("gemini-2.5-flash", validation_alias="GEMINI_MODEL")
    
    # API server settings
    api_host: str = Field("127.0.0.1", validation_alias="API_HOST")
    api_port: int = Field(8000, validation_alias="API_PORT")
    
    # Logging settings
    log_level: str = Field("INFO", validation_alias="LOG_LEVEL")

    # Load from .env if present, otherwise read environment variables
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore"
    )

# Try loading settings, fallback to defaults or empty if file is missing
try:
    settings = Settings()
except Exception as e:
    # Create a minimal settings object with fallback default values
    print(f"Warning: Configuration load error ({e}). Using default settings.")
    # Initialize with default constructor
    # Set dummy values if validation failed
    settings = Settings(_env_file=None)
