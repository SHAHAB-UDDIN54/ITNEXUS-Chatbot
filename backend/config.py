from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):

    # ==========================================
    # Application
    # ==========================================

    APP_NAME: str = "INTEXUS Office Knowledge Base"

    APP_VERSION: str = "1.0.0"

    DEBUG: bool = True


    # ==========================================
    # API
    # ==========================================

    API_PREFIX: str = "/api"


    # ==========================================
    # Database
    # ==========================================

    DATABASE_URL: str = ""


    # ==========================================
    # Qdrant
    # ==========================================

    QDRANT_URL: str = ""

    QDRANT_API_KEY: str = ""

    QDRANT_COLLECTION: str = "intexus_knowledge"


    # ==========================================
    # LLM
    # ==========================================

    LLM_API_KEY: str = ""

    LLM_MODEL: str = ""


    # ==========================================
    # Settings Configuration
    # ==========================================

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore"
    )


# ==========================================
# Global Settings Object
# ==========================================

settings = Settings()