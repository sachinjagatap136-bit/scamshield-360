# 🛡️ SCAMSHIELD 360 — From Scam Detection to Human Protection

**"Think Before You Trust. Verify Before You Pay."**

ScamShield 360 is an AI-powered fraud protection platform built to protect Indian citizens from digital arrest scams, fake police/CBI calls, deepfake voice impersonation, financial fraud, and psychological manipulation.

> **Central Innovation:** Traditional systems detect suspicious activity. ScamShield 360 detects psychological manipulation and guides people through real-time safety interventions before they become victims.

---

## Key Features

### Seven Core Human-Protection Modules
1. **Panic Pattern Detector (`src/views/panic_detector.py`)** — Analyzes suspicious messages and call transcripts for fear creation, artificial urgency, secrecy demands, emotional manipulation, and authority impersonation; highlights exact suspicious phrases inline and explains *why* scammers use them.
2. **Digital Arrest Escape Mode (`src/views/digital_arrest.py`)** — Emergency protection screen with a large **"I AM UNDER PRESSURE"** button, elderly-accessible instructions, clear legal truth (*Digital Arrest is NOT a legal process in India*), safe call-exit steps, trusted contact drafts, and official reporting info.
3. **Family Voice Verification (`src/views/voice_verification.py`)** — Upload suspicious audio recordings for Gemini speech transcription & urgency analysis, paired with transparent deepfake detection limitations and **Agreed Family Safety Questions**.
4. **Scam Conversation Decoder (`src/views/conversation_decoder.py`)** — Upload WhatsApp, SMS, or email screenshots for Gemini Vision text extraction + manipulation breakdown, or paste text directly. Includes a built-in hackathon demo screenshot generator.
5. **Before You Pay – Financial Safety Checkpoint (`src/views/before_you_pay.py`)** — 5-question checkpoint prior to transferring money with risk assessment, verification steps, and safe payment checklist (honestly discloses that it does not block or intercept UPI payments).
6. **Cybercrime Rescue Assistant (`src/views/cybercrime_rescue.py`)** — Compassionate, non-victim-blaming recovery support with India's National Cybercrime Helpline **1930**, **https://cybercrime.gov.in/**, official bank verification guidance, and quick UTR/screenshot logging.
7. **60-Second Safety Intervention (`src/views/safety_intervention.py`)** — Signature 5-stage guided intervention (**STOP → UNDERSTAND → VERIFY → CONTACT → PROTECT**) with live pause timer, progress indicator, and SQLite intervention tracking.

### Additional Features
- **Elderly Protection Mode** (enlarged typography, high-contrast cards, simplified buttons)
- **Multilingual Safety Guidance** (English, Hindi `हिन्दी`, Kannada `ಕನ್ನಡ`)
- **Scam Awareness Simulator** (realistic Indian scam scenarios with persistent scores)
- **Evidence Locker** (SHA-256 hashed files & UTR records with permanent deletion controls)
- **Scam Analysis History** (SQLite-backed records with Markdown & JSON report exports)
- **Trusted Family Contacts** (with agreed Family Safety Questions; never auto-sends messages without user approval)

---

## Tech Stack
- **Frontend:** Python + Streamlit
- **AI & Vision/Audio:** Google Gemini API (`google-genai`) + transparent local rule-based fallback when API is unavailable
- **Database:** SQLite (`data/scamshield.db`)
- **Charts & Imaging:** Plotly, Pillow

---

## Quick Start

1. **Create and activate virtual environment**
   ```bash
   python -m venv .venv
   # Windows PowerShell:
   .\.venv\Scripts\Activate.ps1
   ```

2. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

3. **Configure environment variables**
   Copy `.env.example` to `.env` and add your Gemini API key:
   ```env
   GEMINI_API_KEY=your_gemini_api_key_here
   GEMINI_MODEL=gemini-2.5-flash
   ```
   *(If no API key is configured, ScamShield 360 runs transparently in Local Heuristic Pattern Mode for text analysis and clearly notes when Vision OCR or Audio STT requires an API key.)*

4. **Run the application**
   ```bash
   streamlit run app.py
   ```

5. **Run automated tests**
   ```bash
   pytest -v
   ```

---

## Responsible AI & Security Commitments
- Never requests banking passwords, ATM PINs, CVVs, or live OTPs (and automatically redacts accidental secret digits before storage).
- Clearly separates **suspicious indicators** from **verified facts**; never accuses individuals definitively of fraud.
- Never guarantees 100% deepfake detection.
- Never auto-sends messages to contacts without explicit user approval.
- Never claims to block or intercept UPI/bank transactions.
- Dashboard statistics reflect strictly real SQLite application data.
