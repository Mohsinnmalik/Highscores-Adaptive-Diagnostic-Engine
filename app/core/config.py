from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    MONGODB_URI: str = "mongodb://localhost:27017"
    DATABASE_NAME: str = "adaptive_diagnostic_engine"
    GEMINI_API_KEY: str = ""

    class Config:
        env_file = ".env"

settings = Settings()
