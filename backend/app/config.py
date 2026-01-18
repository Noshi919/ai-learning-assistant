from pydantic_settings import BaseSettings, SettingsConfigDict
from typing import Optional


class Settings(BaseSettings):
    """Application configuration settings."""
    
    # Supabase Configuration
    supabase_url: Optional[str] = None
    supabase_key: Optional[str] = None
    
    # OpenAI Configuration
    openai_api_key: Optional[str] = None
    
    # Gemini Configuration
    gemini_api_key: Optional[str] = None
    
    # Application Settings
    app_env: str = "development"
    debug: bool = True
    demo_mode: bool = False  # Set to True for running without API keys
    
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore"  # Allow extra fields or missing fields in demo mode
    )


# Global settings instance
settings = Settings()
