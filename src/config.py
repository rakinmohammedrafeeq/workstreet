"""Configuration management for workstreet."""

import os
from pathlib import Path

from dotenv import load_dotenv

# Load environment variables
load_dotenv()


class Config:
    """Application configuration."""

    # API Keys
    GOOGLE_API_KEY: str = os.getenv("GOOGLE_API_KEY", "")
    ADZUNA_APP_ID: str = os.getenv("ADZUNA_APP_ID", "")
    ADZUNA_APP_KEY: str = os.getenv("ADZUNA_APP_KEY", "")

    # Model configuration
    GEMINI_MODEL: str = os.getenv("GEMINI_MODEL", "gemini-3.1-flash-lite")

    # LangSmith (optional)
    LANGSMITH_API_KEY: str | None = os.getenv("LANGSMITH_API_KEY")
    LANGSMITH_PROJECT: str = os.getenv("LANGSMITH_PROJECT", "workstreet")

    # Application settings
    MIN_POSTINGS_THRESHOLD: int = 20  # Minimum postings for sufficient evidence
    MAX_SEARCH_RETRIES: int = 2  # Maximum search broadening attempts
    BATCH_SIZE: int = 50  # Postings per batch for LLM analysis
    MAX_POSTINGS_PER_SEARCH: int = 100  # Limit per API call

    # Confidence thresholds
    CONFIDENCE_HIGH_THRESHOLD: int = 50  # High confidence: 50+ postings
    CONFIDENCE_MEDIUM_THRESHOLD: int = 20  # Medium: 20-49 postings

    # Paths
    PROJECT_ROOT: Path = Path(__file__).parent.parent
    SAMPLES_DIR: Path = PROJECT_ROOT / "samples"

    @classmethod
    def validate(cls) -> list[str]:
        """Validate configuration and return list of missing required keys."""
        missing = []

        if not cls.GOOGLE_API_KEY:
            missing.append("GOOGLE_API_KEY")
        if not cls.ADZUNA_APP_ID:
            missing.append("ADZUNA_APP_ID")
        if not cls.ADZUNA_APP_KEY:
            missing.append("ADZUNA_APP_KEY")

        return missing

    @classmethod
    def is_valid(cls) -> bool:
        """Check if all required configuration is present."""
        return len(cls.validate()) == 0


# Global config instance
config = Config()
