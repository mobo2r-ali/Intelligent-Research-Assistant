"""Application configuration."""

from pathlib import Path


# Project paths
PROJECT_ROOT = Path(__file__).resolve().parent.parent

DATA_DIR = PROJECT_ROOT / "data"
DATABASE_PATH = DATA_DIR / "research_assistant.db"


# Application settings
APP_TITLE = "Intelligent Research Assistant"
APP_ICON = "🔬"
PAGE_LAYOUT = "wide"


# Search settings
DEFAULT_SEARCH_RESULTS = 5
MAX_SEARCH_RESULTS = 20
DEFAULT_SEMANTIC_TOP_K = 5
