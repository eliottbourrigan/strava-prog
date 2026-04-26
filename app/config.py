from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    strava_client_id: str = ""
    strava_client_secret: str = ""
    strava_redirect_uri: str = "http://localhost:8000/auth/callback"
    secret_key: str = "changeme"
    database_url: str = "sqlite:///./app.db"
    base_url: str = "http://localhost:8000"
    env: str = "dev"

    model_config = {"env_file": ".env", "env_file_encoding": "utf-8"}


settings = Settings()
