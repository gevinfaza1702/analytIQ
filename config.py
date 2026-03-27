"""
AnalytIQ - Configuration
Centralized configuration for LLM models, file handling, and app settings.
"""

import os
from dotenv import load_dotenv

load_dotenv(override=True)

# ============================================================
# LLM Configuration (Ollama - Local)
# ============================================================
OLLAMA_MODEL = os.getenv("OLLAMA_MODEL", "qwen2:7b-instruct-q4_K_M")
OLLAMA_BASE_URL = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")
OLLAMA_TEMPERATURE = 0.3

# ============================================================
# File Upload Configuration
# ============================================================
MAX_FILE_SIZE_MB = 200
SUPPORTED_EXTENSIONS = {
    "tabular": [".csv", ".xlsx", ".xls"],
    "document": [".pdf", ".docx", ".pptx"],
}
ALL_EXTENSIONS = [ext for exts in SUPPORTED_EXTENSIONS.values() for ext in exts]

# ============================================================
# Data Directory
# ============================================================
DATA_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data")
os.makedirs(DATA_DIR, exist_ok=True)

# ============================================================
# Agent Configuration
# ============================================================
AGENT_VERBOSE = True
MAX_AGENT_ITERATIONS = 15

# ============================================================
# SMTP Email Configuration (Optional)
# ============================================================
SMTP_EMAIL = os.getenv("SMTP_EMAIL", "")
SMTP_PASSWORD = os.getenv("SMTP_PASSWORD", "")
SMTP_SERVER = os.getenv("SMTP_SERVER", "smtp.gmail.com")
SMTP_PORT = int(os.getenv("SMTP_PORT", "587"))

# ============================================================
# App Metadata
# ============================================================
APP_NAME = "AnalytIQ"
APP_ICON = "📊"
APP_VERSION = "2.0.0"
