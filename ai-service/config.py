
import logging
import os
from dotenv import load_dotenv

load_dotenv()

logger = logging.getLogger("codeguardian.config")


class Settings:
    HOST: str = os.getenv("HOST", "0.0.0.0").strip()
    PORT: int = int(os.getenv("PORT", "8000").strip())

    # Gemini configuration
    GEMINI_API_KEY: str = os.getenv("GEMINI_API_KEY", "").strip()
    GEMINI_MODEL: str = os.getenv(
        "GEMINI_MODEL", "gemini-3.5-flash-lite"
    ).strip()

    # Existing application settings
    CORS_ORIGINS: str = os.getenv("CORS_ORIGINS", "*").strip()
    RATE_LIMIT_PER_MINUTE: int = int(
        os.getenv("RATE_LIMIT_PER_MINUTE", "60").strip()
    )

    @property
    def is_gemini_configured(self) -> bool:
        return bool(self.GEMINI_API_KEY)

    # Compatibility with existing application references
    @property
    def is_watsonx_configured(self) -> bool:
        return self.is_gemini_configured

    @property
    def origins_list(self) -> list[str]:
        if self.CORS_ORIGINS == "*":
            return ["*"]
        return [
            origin.strip()
            for origin in self.CORS_ORIGINS.split(",")
            if origin.strip()
        ]


settings = Settings()
