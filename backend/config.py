"""Application configuration management using Pydantic Settings.

This module provides centralized configuration management for the application,
loading settings from environment variables and .env files.
"""

from typing import List

from pydantic import Field, PostgresDsn, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application settings loaded from environment variables.

    All settings can be overridden via environment variables or .env file.
    """

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )

    # Database Configuration
    database_url: PostgresDsn = Field(
        default="postgresql+asyncpg://pyai_user:pyai_password@localhost:5432/pyai_db",
        description="PostgreSQL database connection URL",
    )
    database_echo: bool = Field(
        default=False,
        description="Enable SQLAlchemy query logging",
    )

    # Application Configuration
    app_name: str = Field(
        default="PyAI Physics Simulation",
        description="Application name",
    )
    app_version: str = Field(
        default="0.1.0",
        description="Application version",
    )
    debug: bool = Field(
        default=True,
        description="Enable debug mode",
    )
    log_level: str = Field(
        default="INFO",
        description="Logging level (DEBUG, INFO, WARNING, ERROR, CRITICAL)",
    )
    environment: str = Field(
        default="development",
        description="Environment name (development, staging, production)",
    )

    # API Configuration
    api_v1_prefix: str = Field(
        default="/api/v1",
        description="API v1 route prefix",
    )
    cors_origins: List[str] = Field(
        default=["http://localhost:5173", "http://localhost:3000"],
        description="Allowed CORS origins",
    )
    allowed_hosts: List[str] = Field(
        default=["localhost", "127.0.0.1"],
        description="Allowed host names",
    )

    # Simulation Configuration
    max_particles: int = Field(
        default=50,
        ge=1,
        le=1000,
        description="Maximum number of particles in a simulation",
    )
    simulation_fps: int = Field(
        default=60,
        ge=1,
        le=120,
        description="Target frames per second for simulation updates",
    )
    default_canvas_width: int = Field(
        default=800,
        ge=100,
        le=4000,
        description="Default canvas width in pixels",
    )
    default_canvas_height: int = Field(
        default=600,
        ge=100,
        le=4000,
        description="Default canvas height in pixels",
    )

    # WebSocket Configuration
    ws_heartbeat_interval: int = Field(
        default=30,
        ge=5,
        le=300,
        description="WebSocket heartbeat interval in seconds",
    )
    ws_message_queue_size: int = Field(
        default=100,
        ge=10,
        le=1000,
        description="Maximum WebSocket message queue size",
    )

    # Azure Configuration (for future deployment)
    azure_storage_connection_string: str = Field(
        default="",
        description="Azure Storage connection string",
    )
    azure_insights_key: str = Field(
        default="",
        description="Azure Application Insights instrumentation key",
    )
    azure_resource_group: str = Field(
        default="",
        description="Azure resource group name",
    )

    @field_validator("cors_origins", "allowed_hosts", mode="before")
    @classmethod
    def parse_string_list(cls, value: str | List[str]) -> List[str]:
        """Parse comma-separated string into list.

        Args:
            value: Either a list or comma-separated string.

        Returns:
            List of strings.
        """
        if isinstance(value, str):
            return [item.strip() for item in value.split(",")]
        return value

    @property
    def database_url_str(self) -> str:
        """Get database URL as string.

        Returns:
            Database URL string.
        """
        return str(self.database_url)

    @property
    def simulation_tick_interval(self) -> float:
        """Calculate simulation tick interval in seconds.

        Returns:
            Time between simulation ticks in seconds.
        """
        return 1.0 / self.simulation_fps


# Global settings instance
settings = Settings()
