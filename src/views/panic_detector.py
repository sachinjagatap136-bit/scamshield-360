"""Feature 1: Panic Pattern Detector view."""

from __future__ import annotations

import streamlit as st

from src.ai_engine import analyze_text_with_ai
from src.config import DEFAULT_GEMINI_MODEL
from src.db import save_analysis
from src.demo_assets import SAMPLE_MESSAGES
from src.views.components import render_analysis_report_panel


def render(lang: str = "en", elderly_mode: bool = False) -> None:
    st.header("Panic Pattern Detector", icon=":material/psychology:", anchor=False)
    st.markdown(
        "Detect **fear creation, artificial urgency, secrecy demands, emotional pressure, "
        "and fake authority impersonation** in suspicious messages or call transcripts."
    )

    sample_choice = st.selectbox(
        "Optional: Load a realistic sample scenario to test immediately",
        options=["-- Write or paste my own text --"] + list(SAMPLE_MESSAGES.keys()),
    )

    if sample_choice != "-- Write or paste my own text --":
        default_text = SAMPLE_MESSAGES[sample_choice]
    else:
        default_text = st.session_state.get("panic_input_text", "")

    user_text = st.text_area(
        "Paste suspicious SMS, WhatsApp message, email, or call transcript here:",
        value=default_text,
        height=170 if elderly_mode else 145,
        placeholder='Example: "Your account will be blocked in 10 minutes. Do not tell anyone."',
    )

    st.caption("Privacy Notice: Never enter your banking passwords, ATM PIN, or live OTPs.")

    if st.button("Analyze Manipulation Patterns", icon=":material/search:", type="primary", width="stretch"):
        cleaned = user_text.strip()
        if len(cleaned) < 5:
            st.error("Please enter at least a short sentence or message to analyze.")
        else:
            st.session_state["panic_input_text"] = cleaned
            with st.spinner("Analyzing psychological manipulation cues..."):
                res = analyze_text_with_ai(
                    cleaned,
                    context_label="suspicious message or phone call transcript",
                    language=lang,
                    api_key_override=st.session_state.get("session_gemini_key"),
                    model=st.session_state.get("gemini_model", DEFAULT_GEMINI_MODEL),
                )
                res["feature_type"] = "panic_detector"
                analysis_id = save_analysis(
                    feature_type="panic_detector",
                    input_preview=res.get("sanitized_input", cleaned),
                    risk_level=res.get("risk_level", "Unknown"),
                    manipulation_score=res.get("manipulation_score", 0),
                    tactics=res.get("tactics", []),
                    highlighted_phrases=res.get("highlighted_phrases", []),
                    summary=res.get("summary", ""),
                    report=res,
                    analysis_mode=res.get("analysis_mode", "gemini"),
                    language=lang,
                )
                st.session_state["panic_last_result"] = res
                st.session_state["panic_last_id"] = analysis_id
                st.session_state["panic_last_text"] = res.get("sanitized_input", cleaned)

    if st.session_state.get("panic_last_result"):
        st.markdown("---")
        render_analysis_report_panel(
            st.session_state["panic_last_result"],
            original_text=st.session_state.get("panic_last_text", ""),
            analysis_id=st.session_state.get("panic_last_id"),
        )
