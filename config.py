# c:/Users/Yuvraj chikane/Documents/llm model/AI_Chatbot/config.py
import os
from pathlib import Path

# ----------------------------------------------------------------------
# Project root – resolves to an absolute path irrespective of the OS
# ----------------------------------------------------------------------
PROJECT_ROOT = Path(__file__).resolve().parent

# ----------------------------------------------------------------------
# Model configuration (can be overridden via .env)
# ----------------------------------------------------------------------
MODEL_PATH = str(PROJECT_ROOT / "model" / "Mistral-7B-Instruct-v0.3-Q4_K_M.gguf")

MAX_TOKENS = 512
TEMPERATURE = 0.7
TOP_P = 0.9
REPEAT_PENALTY = 1.1
CONTEXT_WINDOW = 8192

# ----------------------------------------------------------------------
# Logging configuration
# ----------------------------------------------------------------------
LOG_PATH: str = os.getenv(
    "LOG_PATH",
    str(PROJECT_ROOT / "logs" / "app.log"),
)

# Ensure the logs directory exists at import time
Path(LOG_PATH).parent.mkdir(parents=True, exist_ok=True)
