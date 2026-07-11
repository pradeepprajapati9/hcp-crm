import os
from dotenv import load_dotenv

load_dotenv()

GROQ_API_KEY = os.getenv("GROQ_API_KEY", "")
# gemma2-9b-it (assignment's requested model) was decommissioned by Groq,
# so we default to a current Groq model. Override via GROQ_MODEL in .env.
GROQ_MODEL = os.getenv("GROQ_MODEL", "llama-3.3-70b-versatile")

# Default falls back to SQLite so the app boots even without MySQL running.
# Assignment target DB (MySQL) is set via .env DATABASE_URL.
DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./hcp_crm.db")
