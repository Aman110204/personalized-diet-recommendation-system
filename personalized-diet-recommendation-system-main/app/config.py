import os
from typing import List


def _as_bool(value: str, default: bool = False) -> bool:
    if value is None:
        return default
    return value.strip().lower() in {"1", "true", "yes", "on"}


def _as_list(value: str, default: List[str]) -> List[str]:
    if not value:
        return default
    return [item.strip() for item in value.split(",") if item.strip()]


class Settings:
    APP_NAME = os.getenv("APP_NAME", "Indian Personalized Diet Recommendation System")
    APP_VERSION = os.getenv("APP_VERSION", "1.1.0")
    APP_DESCRIPTION = os.getenv(
        "APP_DESCRIPTION",
        "ML-based diet recommendation using Indian food data",
    )

    API_HOST = os.getenv("API_HOST", "0.0.0.0")
    API_PORT = int(os.getenv("API_PORT", "8010"))

    DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./diet_system.db")

    CORS_ALLOW_ORIGINS = _as_list(
        os.getenv("CORS_ALLOW_ORIGINS"),
        ["http://localhost:3000", "http://127.0.0.1:3000", "null"],
    )
    CORS_ALLOW_CREDENTIALS = _as_bool(os.getenv("CORS_ALLOW_CREDENTIALS"), False)

    MODEL_PATH = os.getenv("MODEL_PATH", "models/diet_model.h5")
    SCALER_PATH = os.getenv("SCALER_PATH", "models/feature_scaler.joblib")
    ADMIN_SIGNUP_KEY = os.getenv("ADMIN_SIGNUP_KEY", "")
    JWT_SECRET_KEY = os.getenv("JWT_SECRET_KEY", "change_this_secret_in_production")


settings = Settings()
