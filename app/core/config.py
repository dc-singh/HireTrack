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


settings = Settings()