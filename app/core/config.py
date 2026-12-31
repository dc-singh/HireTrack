from pydantic import field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    app_name: str = "HireTrack"
    environment: str = "Development"
    api_v1_prefix: str = "/api/v1"
    access_token_expire_minutes: int = 30

    # Required — no default, no fallback, nothing published.
    database_url: str
    secret_key: str

    @field_validator("database_url")
    @classmethod
    def use_psycopg2_driver(cls, v: str) -> str:
        # Render/Neon hand out "postgresql://..." which SQLAlchemy maps to psycopg (v3).
        # This project installs psycopg2-binary, so force the psycopg2 driver.
        if v.startswith("postgresql://"):
            return "postgresql+psycopg2://" + v[len("postgresql://"):]
        if v.startswith("postgres://"):
            return "postgresql+psycopg2://" + v[len("postgres://"):]
        return v


settings = Settings()