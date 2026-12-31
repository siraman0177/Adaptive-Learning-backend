# configuration management module

# It stores and loads settings your application needs to run, such as:
# - PostgreSQL database connection URL
# - Application name
# - Debug mode
# - Secret keys
# - AI model configuration
# - API settings
# Instead of hardcoding these values in main.py, database.py, or your agents, you keep them in one place.


from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):

    APP_NAME: str = "Adaptive Learning Engine"
    DEBUG: bool = True

    DATABASE_URL: str
    PINECONE_API_KEY: str

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore"
    )


settings = Settings()
