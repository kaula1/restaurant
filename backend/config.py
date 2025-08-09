"""
Configuration settings for the Restaurant Table Ordering System backend.
"""

import os
from typing import Optional
from pydantic_settings import BaseSettings
from pydantic import Field, validator


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""
    
    # Application settings
    app_name: str = "Restaurant Table Ordering System"
    app_version: str = "1.0.0"
    debug: bool = Field(default=False, env="DEBUG")
    environment: str = Field(default="development", env="ENVIRONMENT")
    
    # Server settings
    host: str = Field(default="0.0.0.0", env="HOST")
    port: int = Field(default=8000, env="PORT")
    reload: bool = Field(default=True, env="RELOAD")
    
    # Security settings
    secret_key: str = Field(..., env="SECRET_KEY")
    algorithm: str = Field(default="HS256", env="ALGORITHM")
    access_token_expire_minutes: int = Field(default=30, env="ACCESS_TOKEN_EXPIRE_MINUTES")
    
    # Database settings
    database_url: str = Field(..., env="DATABASE_URL")
    database_echo: bool = Field(default=False, env="DATABASE_ECHO")
    
    # Supabase settings
    supabase_url: str = Field(..., env="SUPABASE_URL")
    supabase_anon_key: str = Field(..., env="SUPABASE_ANON_KEY")
    supabase_service_role_key: str = Field(..., env="SUPABASE_SERVICE_ROLE_KEY")
    
    # Firebase settings
    firebase_credentials_path: Optional[str] = Field(default=None, env="FIREBASE_CREDENTIALS_PATH")
    firebase_project_id: str = Field(..., env="FIREBASE_PROJECT_ID")
    firebase_storage_bucket: Optional[str] = Field(default=None, env="FIREBASE_STORAGE_BUCKET")
    
    # Redis settings (for caching and background tasks)
    redis_url: str = Field(default="redis://localhost:6379", env="REDIS_URL")
    
    # CORS settings
    cors_origins: list[str] = Field(
        default=[
            "http://localhost:3000",
            "http://localhost:8080",
            "http://127.0.0.1:3000",
            "http://127.0.0.1:8080",
        ],
        env="CORS_ORIGINS"
    )
    
    # Restaurant settings
    restaurant_name: str = Field(default="The Golden Fork", env="RESTAURANT_NAME")
    restaurant_timezone: str = Field(default="America/New_York", env="RESTAURANT_TIMEZONE")
    tax_rate: float = Field(default=0.10, env="TAX_RATE")
    service_charge_rate: float = Field(default=0.05, env="SERVICE_CHARGE_RATE")
    currency: str = Field(default="USD", env="CURRENCY")
    
    # Order settings
    order_timeout_minutes: int = Field(default=30, env="ORDER_TIMEOUT_MINUTES")
    max_items_per_order: int = Field(default=50, env="MAX_ITEMS_PER_ORDER")
    
    # Notification settings
    enable_push_notifications: bool = Field(default=True, env="ENABLE_PUSH_NOTIFICATIONS")
    notification_retry_attempts: int = Field(default=3, env="NOTIFICATION_RETRY_ATTEMPTS")
    
    # File upload settings
    max_file_size_mb: int = Field(default=10, env="MAX_FILE_SIZE_MB")
    allowed_image_extensions: list[str] = Field(
        default=[".jpg", ".jpeg", ".png", ".gif", ".webp"],
        env="ALLOWED_IMAGE_EXTENSIONS"
    )
    
    # Logging settings
    log_level: str = Field(default="INFO", env="LOG_LEVEL")
    log_format: str = Field(default="json", env="LOG_FORMAT")
    
    # Rate limiting
    rate_limit_requests: int = Field(default=100, env="RATE_LIMIT_REQUESTS")
    rate_limit_window: int = Field(default=60, env="RATE_LIMIT_WINDOW")  # seconds
    
    # Health check settings
    health_check_interval: int = Field(default=30, env="HEALTH_CHECK_INTERVAL")  # seconds
    
    @validator("cors_origins", pre=True)
    def parse_cors_origins(cls, v):
        """Parse CORS origins from string or list."""
        if isinstance(v, str):
            return [origin.strip() for origin in v.split(",")]
        return v
    
    @validator("allowed_image_extensions", pre=True)
    def parse_allowed_extensions(cls, v):
        """Parse allowed extensions from string or list."""
        if isinstance(v, str):
            return [ext.strip() for ext in v.split(",")]
        return v
    
    @validator("database_url")
    def validate_database_url(cls, v):
        """Validate database URL format."""
        if not v.startswith(("postgresql://", "postgres://")):
            raise ValueError("Database URL must start with postgresql:// or postgres://")
        return v
    
    @validator("supabase_url")
    def validate_supabase_url(cls, v):
        """Validate Supabase URL format."""
        if not v.startswith("https://"):
            raise ValueError("Supabase URL must start with https://")
        return v
    
    @property
    def database_url_sync(self) -> str:
        """Get synchronous database URL for SQLAlchemy."""
        return self.database_url.replace("postgresql://", "postgresql+psycopg2://")
    
    @property
    def is_production(self) -> bool:
        """Check if running in production environment."""
        return self.environment.lower() == "production"
    
    @property
    def is_development(self) -> bool:
        """Check if running in development environment."""
        return self.environment.lower() == "development"
    
    @property
    def max_file_size_bytes(self) -> int:
        """Get max file size in bytes."""
        return self.max_file_size_mb * 1024 * 1024
    
    class Config:
        """Pydantic configuration."""
        env_file = ".env"
        env_file_encoding = "utf-8"
        case_sensitive = False


# Global settings instance
settings = Settings()


def get_settings() -> Settings:
    """Get application settings."""
    return settings


# Environment-specific configurations
class DevelopmentSettings(Settings):
    """Development environment settings."""
    debug: bool = True
    reload: bool = True
    database_echo: bool = True
    log_level: str = "DEBUG"


class ProductionSettings(Settings):
    """Production environment settings."""
    debug: bool = False
    reload: bool = False
    database_echo: bool = False
    log_level: str = "INFO"
    
    # Stricter CORS in production
    cors_origins: list[str] = []  # Should be set via environment variable


class TestingSettings(Settings):
    """Testing environment settings."""
    debug: bool = True
    database_url: str = "sqlite:///./test.db"
    secret_key: str = "test-secret-key"
    access_token_expire_minutes: int = 5


def get_environment_settings() -> Settings:
    """Get settings based on environment."""
    env = os.getenv("ENVIRONMENT", "development").lower()
    
    if env == "production":
        return ProductionSettings()
    elif env == "testing":
        return TestingSettings()
    else:
        return DevelopmentSettings()


# Export commonly used settings
__all__ = [
    "Settings",
    "settings",
    "get_settings",
    "get_environment_settings",
    "DevelopmentSettings",
    "ProductionSettings",
    "TestingSettings",
]

