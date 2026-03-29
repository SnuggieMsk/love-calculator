import os
from dotenv import load_dotenv

load_dotenv(os.path.join(os.path.dirname(__file__), '..', '.env'))

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "")
MODEL_NAME = "gemini-2.5-flash-lite"
DEBATE_BATCH_SIZE = 5
DEBATE_MAX_TOKENS = 1200
OBSERVER_MAX_TOKENS = 1000
ORCHESTRATOR_MAX_TOKENS = 4000
