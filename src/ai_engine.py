"""Gemini AI & honest heuristic fallback engine for ScamShield 360."""

from __future__ import annotations

import io
import json
import re
from typing import Any

from PIL import Image

from src.config import DEFAULT_GEMINI_MODEL, get_gemini_api_key

LANGUAGE_NAMES = {
    "en": "English",
    "hi": "Hindi (written clearly in Devanagari script)",
    "kn": "Kannada (written clearly in Kannada script)",
}

# Patterns that detect accidental OTP / PIN / Card sharing so we warn & redact
_SENSITIVE_PATTERNS = [
    (re.compile(r"(?i)\b(otp|pin|cvv|mpin|upi\s*pin)\s*(?:is|code|:|=|\-)?\s*\d{4,8}\b"), "[REDACTED_SECRET_CODE]"),
    (re.compile(r"\b(?:\d[ -]*?){13,16}\b"), "[REDACTED_CARD_NUMBER]"),
]


def sanitize_sensitive_inputs(text: str) -> tuple[str, bool]:
    """Redact potential OTPs, PINs, CVVs, or card numbers before storage/API calls."""
    if not text:
        return "", False
    redacted = text
    found = False
    for pattern, replacement in _SENSITIVE_PATTERNS:
        if pattern.search(redacted):
            found = True
            redacted = pattern.sub(replacement, redacted)
    return redacted, found


def _parse_json_response(raw_text: str) -> dict[str, Any]:
    """Extract JSON object from Gemini response text safely."""
    cleaned = raw_text.strip()
    if cleaned.startswith("```"):
        cleaned = re.sub(r"^```(?:json)?\s*", "", cleaned)
        cleaned = re.sub(r"\s*```$", "", cleaned)
    start = cleaned.find("{")
    end = cleaned.rfind("}")
    if start != -1 and end != -1 and end > start:
        cleaned = cleaned[start : end + 1]
    return json.loads(cleaned)


def _get_gemini_client(api_key: str):
    from google import genai  # lazy import so tests/app load fast

    return genai.Client(api_key=api_key)


def test_gemini_connection(api_key: str, model: str = DEFAULT_GEMINI_MODEL) -> tuple[bool, str]:
    """Verify whether the configured Gemini API key works."""
    if not api_key:
        return False, "No Gemini API key configured."
    try:
        client = _get_gemini_client(api_key)
        resp = client.models.generate_content(
            model=model,
            contents="Reply with the single word: READY",
        )
        text = (resp.text or "").strip()
        if text:
            return True, f"Connected successfully to {model}."
        return False, "Gemini returned an empty response."
    except Exception as exc:
        return False, f"Gemini connection error: {type(exc).__name__}: {exc}"


# --- Rule-Based Heuristic Fallback (Transparent, Zero Fake Claims) ---

_TACTIC_RULES: list[tuple[str, list[str], int]] = [
    (
        "Fear Creation & Legal Threat",
        [
            "digital arrest",
            "arrest warrant",
            "warrant",
            "narcotics",
            "drugs",
            "money laundering",
            "illegal parcel",
            "case filed",
            "fir",
            "jail",
            "frozen",
            "account will be blocked",
            "blocked",
            "suspended",
            "disconnected",
            "police to your",
        ],
        25,
    ),
    (
        "Artificial Urgency & Time Pressure",
        [
            "10 minutes",
            "15 minutes",
            "5 minutes",
            "immediately",
            "right now",
            "urgent",
            "tonight",
            "last warning",
            "within",
            "do not disconnect",
            "stay on",
        ],
        20,
    ),
    (
        "Secrecy & Isolation Demand",
        [
            "do not tell anyone",
            "don't tell anyone",
            "don't tell",
            "do not tell",
            "keep secret",
            "confidential",
            "don't call",
            "do not call",
            "national security",
            "without informing",
        ],
        25,
    ),
    (
        "Authority Impersonation Signals",
        [
            "cyber crime",
            "crime branch",
            "cbi",
            "rbi",
            "enforcement directorate",
            "customs",
            "trai",
            "supreme court",
            "dcp",
            "inspector",
            "mumbai police",
            "fedex",
        ],
        20,
    ),
    (
        "Financial / Credential Pressure",
        [
            "transfer",
            "verification account",
            "security deposit",
            "safe account",
            "upi",
            "pay now",
            "otp",
            "anydesk",
            "teamviewer",
            "quicksupport",
            "kyc",
            "click",
            "rs.",
            "₹",
        ],
        20,
    ),
    (
        "Emotional Manipulation",
        [
            "accident",
            "hospital",
            "injured",
            "emergency",
            "please help",
            "in trouble",
            "don't tell mom",
        ],
        15,
    ),
]


def analyze_text_heuristic(
    text: str,
    language: str = "en",
    fallback_reason: str = "",
) -> dict[str, Any]:
    """Transparent local rule-based manipulation indicator analyzer."""
    lowered = text.lower()
    detected_tactics: list[str] = []
    matched_phrases: list[str] = []
    score = 0

    for tactic_name, keywords, weight in _TACTIC_RULES:
        tactic_hit = False
        for kw in keywords:
            if kw in lowered:
                tactic_hit = True
                # Find actual case-preserved slice from input
                m = re.search(re.escape(kw), text, re.IGNORECASE)
                if m:
                    matched_phrases.append(m.group(0))
        if tactic_hit:
            detected_tactics.append(tactic_name)
            score += weight

    # Also grab suspicious sentences containing matched keywords
    sentences = [s.strip() for s in re.split(r"(?<=[.!?])\s+|\n+", text) if s.strip()]
    suspicious_sentences = []
    for sent in sentences:
        s_low = sent.lower()
        if any(p.lower() in s_low for p in matched_phrases):
            suspicious_sentences.append(sent)

    score = min(98, score)
    if score >= 70:
        risk_level = "Critical"
    elif score >= 45:
        risk_level = "High"
    elif score >= 20:
        risk_level = "Medium"
    else:
        risk_level = "Low"

    is_digital_arrest = any(
        k in lowered
        for k in ["digital arrest", "stay on video", "stay on this skype", "fedex", "narcotics", "rbi verification"]
    )

    # Deduplicate keeping order
    highlighted = list(dict.fromkeys(suspicious_sentences + matched_phrases))[:12]

    if not detected_tactics:
        summary = (
            "No common high-pressure scam manipulation keywords were detected in this local check. "
            "Still, always verify unexpected money or credential requests independently."
        )
        why = (
            "Local pattern matching checks for urgency, secrecy, threats, and impersonation cues. "
            "Low keyword count does not guarantee safety if context is missing."
        )
    else:
        summary = (
            f"Local pattern analysis flagged {len(detected_tactics)} manipulation indicator(s): "
            f"{', '.join(detected_tactics)}. Treat any demand for secrecy, urgency, or money as a major warning sign."
        )
        why = (
            "Scammers combine fear, artificial deadlines, and secrecy to trigger a panic response, "
            "blocking logical thinking and preventing you from checking with family or official channels."
        )

    indicators = (
        [f"Detected indicator: {t}" for t in detected_tactics]
        if detected_tactics
        else ["No overt urgency/threat keywords matched locally."]
    )
    facts = [
        "Indian Police, CBI, ED, RBI, and Courts NEVER conduct 'Digital Arrest' or collect verification money over phone/video calls.",
        "Genuine banks never ask for OTPs, PINs, or remote screen-sharing apps.",
        "Independent verification via official numbers or family breaks manipulation immediately.",
    ]

    next_steps = [
        "Pause immediately — do not transfer money, share OTPs, or install remote-access apps.",
        "Break isolation: call a trusted family member or friend on a separate call.",
        "Verify independently using the official customer care number on your bank card or nearest police station.",
        "If threatened or targeted, report at National Cybercrime Helpline 1930 or https://cybercrime.gov.in/.",
    ]

    return {
        "risk_level": risk_level,
        "manipulation_score": score,
        "tactics": detected_tactics,
        "highlighted_phrases": highlighted,
        "suspicious_sentences": suspicious_sentences,
        "why_scammers_use_this": why,
        "summary": summary,
        "indicators_vs_facts": {
            "suspicious_indicators": indicators,
            "verified_facts": facts,
        },
        "safe_next_steps": next_steps,
        "is_digital_arrest_signal": is_digital_arrest,
        "analysis_mode": "fallback_heuristic",
        "fallback_reason": fallback_reason or "Gemini API key not configured.",
        "language": language,
    }


def analyze_text_with_ai(
    text: str,
    context_label: str = "suspicious message or transcript",
    language: str = "en",
    api_key_override: str | None = None,
    model: str = DEFAULT_GEMINI_MODEL,
) -> dict[str, Any]:
    """Analyze text for psychological manipulation using Gemini, with honest fallback."""
    sanitized, had_secrets = sanitize_sensitive_inputs(text)
    api_key = get_gemini_api_key(api_key_override)

    if not api_key:
        res = analyze_text_heuristic(
            sanitized,
            language=language,
            fallback_reason="GEMINI_API_KEY is not set. Running transparent local pattern analyzer.",
        )
        res["had_sensitive_redaction"] = had_secrets
        res["sanitized_input"] = sanitized
        return res

    lang_desc = LANGUAGE_NAMES.get(language, "English")
    prompt = f"""You are ScamShield 360, an expert Indian cybersecurity and human-protection analyst.
Analyze the following {context_label} for psychological manipulation and scam indicators.

CRITICAL RESPONSIBLE AI RULES:
- Never accuse a real individual of crime definitively; distinguish "suspicious indicators" from "verified facts".
- Explain in {lang_desc}.
- Every string in "highlighted_phrases" MUST be an exact verbatim substring copied from the input text.
- Note that in India, "Digital Arrest" is NOT a legal process.

Return ONLY valid JSON matching this exact schema:
{{
  "risk_level": "Low" | "Medium" | "High" | "Critical",
  "manipulation_score": <integer 0-100>,
  "tactics": ["<tactic name>", ...],
  "highlighted_phrases": ["<exact substring from input>", ...],
  "suspicious_sentences": ["<exact sentence from input>", ...],
  "why_scammers_use_this": "<clear explanation of why scammers use these psychological tactics>",
  "summary": "<calm, supportive, non-alarmist summary>",
  "indicators_vs_facts": {{
    "suspicious_indicators": ["<indicator 1>", ...],
    "verified_facts": ["<verified ground-truth fact 1>", ...]
  }},
  "safe_next_steps": ["<action 1>", ...],
  "is_digital_arrest_signal": <true|false>
}}

INPUT TEXT:
\"\"\"
{sanitized}
\"\"\"
"""
    try:
        client = _get_gemini_client(api_key)
        response = client.models.generate_content(
            model=model,
            contents=prompt,
        )
        parsed = _parse_json_response(response.text or "")
        parsed["analysis_mode"] = "gemini"
        parsed["fallback_reason"] = ""
        parsed["had_sensitive_redaction"] = had_secrets
        parsed["sanitized_input"] = sanitized
        parsed["language"] = language
        parsed.setdefault("tactics", [])
        parsed.setdefault("highlighted_phrases", [])
        parsed.setdefault("suspicious_sentences", [])
        parsed.setdefault("safe_next_steps", [])
        parsed.setdefault("indicators_vs_facts", {})
        parsed["manipulation_score"] = int(
            max(0, min(100, int(parsed.get("manipulation_score", 0))))
        )
        return parsed
    except Exception as exc:
        res = analyze_text_heuristic(
            sanitized,
            language=language,
            fallback_reason=f"Gemini API unavailable ({type(exc).__name__}: {exc}). Used local pattern analyzer instead.",
        )
        res["had_sensitive_redaction"] = had_secrets
        res["sanitized_input"] = sanitized
        return res


def analyze_screenshot_with_ai(
    image_bytes: bytes,
    language: str = "en",
    api_key_override: str | None = None,
    model: str = DEFAULT_GEMINI_MODEL,
) -> dict[str, Any]:
    """Use Gemini Vision to extract text from a screenshot and analyze scam tactics."""
    try:
        img = Image.open(io.BytesIO(image_bytes))
        width, height = img.size
        img_format = img.format or "IMAGE"
    except Exception as exc:
        return {
            "analysis_mode": "error",
            "error": f"Invalid image file: {exc}",
            "extracted_text": "",
            "risk_level": "Unknown",
            "manipulation_score": 0,
            "tactics": [],
            "highlighted_phrases": [],
            "summary": "Could not read the uploaded image.",
            "safe_next_steps": [],
        }

    api_key = get_gemini_api_key(api_key_override)
    if not api_key:
        return {
            "analysis_mode": "unavailable",
            "fallback_reason": (
                "Gemini API key is required for Vision OCR text extraction from screenshots. "
                "Paste the conversation text manually below to run local pattern analysis."
            ),
            "image_meta": f"{img_format} ({width}x{height} px)",
            "extracted_text": "",
            "risk_level": "Unknown",
            "manipulation_score": 0,
            "tactics": [],
            "highlighted_phrases": [],
            "summary": "Image uploaded and inspected locally, but automated OCR requires a Gemini API key.",
            "safe_next_steps": [
                "Paste the message text from your screenshot into the text box below to run local pattern detection.",
                "Or add your GEMINI_API_KEY in Settings / .env to enable Gemini Vision OCR.",
            ],
        }

    from google.genai import types

    lang_desc = LANGUAGE_NAMES.get(language, "English")
    mime_map = {"PNG": "image/png", "JPEG": "image/jpeg", "WEBP": "image/webp"}
    mime_type = mime_map.get(img_format.upper(), "image/png")

    prompt = f"""You are ScamShield 360 analyzing a suspicious chat/SMS/email screenshot.
1. Extract ALL readable conversation text verbatim from the image into "extracted_text".
2. Identify manipulation tactics, suspicious statements, and the scammer's possible strategy.
3. Respond in {lang_desc}.
4. Distinguish suspicious indicators from verified facts; do not accuse real individuals definitively.

Return ONLY valid JSON:
{{
  "extracted_text": "<verbatim text seen in screenshot>",
  "platform_guess": "<WhatsApp | SMS | Email | Video Call | Unknown>",
  "risk_level": "Low" | "Medium" | "High" | "Critical",
  "manipulation_score": <integer 0-100>,
  "tactics": ["<tactic>", ...],
  "highlighted_phrases": ["<exact suspicious phrase from extracted_text>", ...],
  "why_scammers_use_this": "<scammer strategy explanation>",
  "summary": "<simple, clear summary>",
  "indicators_vs_facts": {{
    "suspicious_indicators": ["..."],
    "verified_facts": ["..."]
  }},
  "safe_next_steps": ["<action 1>", ...],
  "is_digital_arrest_signal": <true|false>
}}"""

    try:
        client = _get_gemini_client(api_key)
        response = client.models.generate_content(
            model=model,
            contents=[
                types.Part.from_bytes(data=image_bytes, mime_type=mime_type),
                prompt,
            ],
        )
        parsed = _parse_json_response(response.text or "")
        parsed["analysis_mode"] = "gemini_vision"
        parsed["fallback_reason"] = ""
        parsed["image_meta"] = f"{img_format} ({width}x{height} px)"
        parsed["manipulation_score"] = int(
            max(0, min(100, int(parsed.get("manipulation_score", 0))))
        )
        return parsed
    except Exception as exc:
        return {
            "analysis_mode": "unavailable",
            "fallback_reason": f"Gemini Vision call failed ({type(exc).__name__}: {exc}). Paste the text manually below for local heuristic analysis.",
            "image_meta": f"{img_format} ({width}x{height} px)",
            "extracted_text": "",
            "risk_level": "Unknown",
            "manipulation_score": 0,
            "tactics": [],
            "highlighted_phrases": [],
            "summary": "Automated screenshot OCR failed due to API unavailability.",
            "safe_next_steps": [
                "Paste the text from the screenshot manually in the text area below to run local manipulation detection.",
            ],
        }


def analyze_audio_with_ai(
    audio_bytes: bytes,
    mime_type: str = "audio/wav",
    language: str = "en",
    api_key_override: str | None = None,
    model: str = DEFAULT_GEMINI_MODEL,
) -> dict[str, Any]:
    """Transcribe audio and analyze emotional/urgency manipulation via Gemini.

    Never claims perfect deepfake detection; clearly communicates limitations.
    """
    limitations_note = (
        "Important Limitation: Automated audio & AI-voice analysis cannot guarantee 100% deepfake detection. "
        "Background noise, compression, and modern voice cloning can fool automated checks. "
        "Always confirm urgent money requests by calling your family member on their known number and asking an agreed Family Safety Question."
    )

    api_key = get_gemini_api_key(api_key_override)
    if not api_key:
        return {
            "analysis_mode": "unavailable",
            "fallback_reason": (
                "Speech transcription requires a configured Gemini API key. "
                "You can type or paste what the caller said in the manual transcript box below to analyze manipulation patterns."
            ),
            "transcript": "",
            "risk_level": "Unknown",
            "manipulation_score": 0,
            "tactics": [],
            "highlighted_phrases": [],
            "summary": "Audio file received, but speech-to-text requires an active Gemini API key.",
            "limitations_note": limitations_note,
            "safe_next_steps": [
                "Do not send money based on voice recognition alone.",
                "Call your family member on their saved, regular phone number.",
                "Ask your agreed Family Safety Question before taking any action.",
            ],
        }

    from google.genai import types

    lang_desc = LANGUAGE_NAMES.get(language, "English")
    prompt = f"""You are ScamShield 360 analyzing a suspicious voice recording (such as a family emergency money request or fake authority call).
1. Transcribe the spoken words accurately into "transcript". If the audio has no speech (e.g. tone/silence), state "[No clear speech detected in audio]".
2. Analyze the speech for urgency, secrecy, emotional manipulation, and financial pressure.
3. Explain in {lang_desc}.
4. Do NOT claim 100% deepfake certainty — describe observable language/audio indicators honestly.

Return ONLY valid JSON:
{{
  "transcript": "<exact transcript or note if no speech>",
  "risk_level": "Low" | "Medium" | "High" | "Critical",
  "manipulation_score": <integer 0-100>,
  "tactics": ["<tactic>", ...],
  "highlighted_phrases": ["<suspicious phrase from transcript>", ...],
  "why_scammers_use_this": "<explanation of emotional/urgency manipulation>",
  "summary": "<calm summary>",
  "safe_next_steps": ["<step 1>", ...]
}}"""

    try:
        client = _get_gemini_client(api_key)
        response = client.models.generate_content(
            model=model,
            contents=[
                types.Part.from_bytes(data=audio_bytes, mime_type=mime_type),
                prompt,
            ],
        )
        parsed = _parse_json_response(response.text or "")
        parsed["analysis_mode"] = "gemini_audio"
        parsed["fallback_reason"] = ""
        parsed["limitations_note"] = limitations_note
        parsed["manipulation_score"] = int(
            max(0, min(100, int(parsed.get("manipulation_score", 0))))
        )
        return parsed
    except Exception as exc:
        return {
            "analysis_mode": "unavailable",
            "fallback_reason": f"Audio transcription failed ({type(exc).__name__}: {exc}). Enter what you heard below for local text analysis.",
            "transcript": "",
            "risk_level": "Unknown",
            "manipulation_score": 0,
            "tactics": [],
            "highlighted_phrases": [],
            "summary": "Could not transcribe audio via Gemini API.",
            "limitations_note": limitations_note,
            "safe_next_steps": [
                "Call your family member on their known number directly.",
                "Use your agreed Family Safety Question.",
            ],
        }


def generate_rescue_guidance(
    incident_summary: str,
    money_lost: bool,
    hours_since: str,
    language: str = "en",
    api_key_override: str | None = None,
    model: str = DEFAULT_GEMINI_MODEL,
) -> dict[str, Any]:
    """Provide compassionate, non-blaming cybercrime rescue guidance."""
    sanitized, _ = sanitize_sensitive_inputs(incident_summary)
    api_key = get_gemini_api_key(api_key_override)

    default_steps = [
        "First, take a breath — this is NOT your fault. Sophisticated scammers use psychological pressure against anyone.",
        "Stop all further payments immediately and disconnect from the caller/chat.",
        "Call India's National Cybercrime Helpline 1930 right away (especially critical within the first few hours for fund freeze requests).",
        "File a formal complaint at https://cybercrime.gov.in/ with transaction IDs (UTR), bank details, and screenshots.",
        "Contact your bank using the official customer care number printed on the back of your card or inside your official banking app to secure your account.",
        "Save screenshots, phone numbers, UPI IDs, and transaction receipts in the Evidence Locker without editing them.",
    ]

    if not api_key or not sanitized.strip():
        return {
            "mode": "structured_support",
            "message": (
                "You are safe here, and what happened is not your fault. Scammers engineer panic and urgency "
                "specifically to bypass careful judgment. Taking action right now is the best step forward."
            ),
            "tailored_steps": default_steps,
        }

    lang_desc = LANGUAGE_NAMES.get(language, "English")
    prompt = f"""You are a compassionate Cybercrime Rescue Assistant for Indian citizens.
A user may have experienced fraud (money_lost={money_lost}, time_elapsed={hours_since}).
Be deeply supportive, calm, and NEVER blame the victim. Never ask for OTPs, PINs, or passwords.
Always include helpline 1930, https://cybercrime.gov.in/, contacting their bank via official channels, and preserving evidence.
Respond in {lang_desc}.

Return ONLY valid JSON:
{{
  "message": "<warm, non-blaming supportive opening paragraph>",
  "tailored_steps": ["<step 1>", "<step 2>", ...]
}}

USER SITUATION:
\"\"\"{sanitized}\"\"\"
"""
    try:
        client = _get_gemini_client(api_key)
        resp = client.models.generate_content(model=model, contents=prompt)
        parsed = _parse_json_response(resp.text or "")
        parsed["mode"] = "gemini"
        return parsed
    except Exception:
        return {
            "mode": "structured_support",
            "message": (
                "You are not to blame — scammers use calculated fear and urgency to manipulate people. "
                "Here are the exact protective steps you can take right now."
            ),
            "tailored_steps": default_steps,
        }
