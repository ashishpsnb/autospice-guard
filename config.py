import os
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

# Gemini configuration
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "")

# Confluence configuration (if real is used)
CONFLUENCE_URL = os.getenv("CONFLUENCE_URL", "")
CONFLUENCE_USERNAME = os.getenv("CONFLUENCE_USERNAME", "")
CONFLUENCE_API_TOKEN = os.getenv("CONFLUENCE_API_TOKEN", "")
CONFLUENCE_SPACE_KEY = os.getenv("CONFLUENCE_SPACE_KEY", "ADAS")

# Use mock mode if no API keys are provided
USE_MOCK_CONFLUENCE = not (CONFLUENCE_URL and CONFLUENCE_USERNAME and CONFLUENCE_API_TOKEN)
IS_GEMINI_CONFIGURED = bool(GEMINI_API_KEY)

def print_config_status():
    print("--- AutoSPICE-Guard Configuration Status ---")
    print(f"Gemini API Key Configured: {'Yes' if IS_GEMINI_CONFIGURED else 'No (Demo mode will use mock responses)'}")
    print(f"Real Confluence Mode: {'No (Using mock ADAS workspace data)' if USE_MOCK_CONFLUENCE else 'Yes'}")
    if not USE_MOCK_CONFLUENCE:
        print(f"  URL: {CONFLUENCE_URL}")
        print(f"  Space Key: {CONFLUENCE_SPACE_KEY}")
    print("--------------------------------------------")
