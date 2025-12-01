import os
from pathlib import Path
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

# Base directory - resolved from this file location
BASE_DIR = Path(__file__).resolve().parents[2]

# Directory paths (can be overridden by environment variables)
CHROMA_DIR = BASE_DIR / os.getenv("CHROMA_DIR", "chroma")
DATA_DIR = BASE_DIR / os.getenv("DATA_DIR", "data")

# Chroma collections
COLLECTION_GENERAL = "kb_general"
COLLECTION_EXHIBITOR = "kb_exhibitor"
COLLECTION_EVENTS = "kb_events"

# Embeddings and LLM configuration
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "")
EMBEDDING_MODEL = os.getenv("EMBEDDING_MODEL", "text-embedding-3-small")
LLM_MODEL = os.getenv("LLM_MODEL", "gpt-4-1106-preview")

# OpenRouter Configuration (Fallback provider)
OPENROUTER_API_KEY = os.getenv("OPENROUTER_API_KEY", "")
OPENROUTER_BASE_URL = os.getenv("OPENROUTER_BASE_URL", "https://openrouter.ai/api/v1")
OPENROUTER_MODEL = os.getenv("OPENROUTER_MODEL", "anthropic/claude-3-haiku:beta")

# Provider priority order
LLM_PROVIDERS = os.getenv("LLM_PROVIDERS", "openai,openrouter,demo").split(",")

# Time window for "events near me" in months
EVENTS_NEAR_ME_MONTHS = 3

# Scraping configuration
REQUEST_TIMEOUT = 30
MAX_RETRIES = 3

# Text processing configuration
DEFAULT_CHUNK_SIZE = 800
CHUNK_OVERLAP = 100

# Ensure required directories exist
def ensure_directories():
    """Create necessary directories if they don't exist."""
    CHROMA_DIR.mkdir(parents=True, exist_ok=True)
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    (DATA_DIR / "raw_html").mkdir(parents=True, exist_ok=True)
    (DATA_DIR / "processed").mkdir(parents=True, exist_ok=True)

if __name__ == "__main__":
    ensure_directories()
    print(f"Base directory: {BASE_DIR}")
    print(f"Chroma directory: {CHROMA_DIR}")
    print(f"Data directory: {DATA_DIR}")