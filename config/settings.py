"""
Configuration Settings Module
Loads environment variables safely using python-dotenv.
"""

import os
from pathlib import Path
from dotenv import load_dotenv

# Locate base directory (project root)
BASE_DIR = Path(__file__).resolve().parent.parent

# Load environment variables from .env file
ENV_PATH = BASE_DIR / ".env"
load_dotenv(dotenv_path=ENV_PATH)


class Settings:
    """Application settings class."""
    
    DB_URI: str = os.getenv("DB_URI", f"sqlite:///{BASE_DIR}/data/financial_data.db")
    TICKERS: list[str] = os.getenv("TICKERS", "AAPL,MSFT,GOOGL").split(",")
    DATA_PERIOD: str = os.getenv("DATA_PERIOD", "1y")
    DATA_INTERVAL: str = os.getenv("DATA_INTERVAL", "1d")


# Instantiate settings instance for import across the project
settings = Settings()