from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_name: str = "Articles API"
    debug: bool = False
    database_url: str = "sqlite:///./articles.db"

    model_config = SettingsConfigDict(env_file=".env")


settings = Settings()