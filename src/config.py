"""Configuration, paths, and official India cybercrime safety constants."""

from __future__ import annotations

import os
from pathlib import Path
from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent.parent
load_dotenv(BASE_DIR / ".env", override=False)

DATA_DIR = BASE_DIR / "data"
EVIDENCE_DIR = DATA_DIR / "evidence"
DB_PATH = DATA_DIR / "scamshield.db"

DEFAULT_GEMINI_MODEL = os.getenv("GEMINI_MODEL", "gemini-3.5-flash")

OFFICIAL_RESOURCES = {
    "helpline": "1930",
    "portal_url": "https://cybercrime.gov.in/",
    "chakshu_url": "https://sancharsaathi.gov.in/sfc/",
    "rbi_sachet_url": "https://sachet.rbi.org.in/",
    "npci_upi_info": "Contact your bank immediately via its official toll-free number (found on the back of your debit card or official bank app) to freeze/dispute unauthorized transactions.",
}

NAV_ITEMS = [
    ("home", "Home Dashboard", ":material/shield:"),
    ("panic_detector", "Panic Pattern Detector", ":material/psychology:"),
    ("digital_arrest", "Digital Arrest Escape", ":material/emergency:"),
    ("voice_verification", "Family Voice Verification", ":material/record_voice_over:"),
    ("conversation_decoder", "Conversation Decoder", ":material/manage_search:"),
    ("before_you_pay", "Before You Pay", ":material/payments:"),
    ("cybercrime_rescue", "Cybercrime Rescue", ":material/support_agent:"),
    ("safety_intervention", "60-Second Safety Intervention", ":material/timer:"),
    ("scam_simulator", "Scam Simulator", ":material/radar:"),
    ("evidence_locker", "Evidence Locker", ":material/folder_managed:"),
    ("analysis_history", "Analysis History", ":material/analytics:"),
    ("settings", "Settings", ":material/settings:"),
]


def ensure_directories() -> None:
    """Create local data and evidence directories if missing."""
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    EVIDENCE_DIR.mkdir(parents=True, exist_ok=True)


def get_gemini_api_key(session_override: str | None = None) -> str:
    """Resolve Gemini API key from session override or environment variables."""
    if session_override and session_override.strip():
        return session_override.strip()
    return (
        os.getenv("GEMINI_API_KEY", "").strip()
        or os.getenv("GOOGLE_API_KEY", "").strip()
    )
