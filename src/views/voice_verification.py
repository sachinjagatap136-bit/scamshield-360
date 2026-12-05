"""Feature 3: Family Voice Verification view."""

from __future__ import annotations

import streamlit as st

from src.ai_engine import analyze_audio_with_ai, analyze_text_with_ai
from src.config import DEFAULT_GEMINI_MODEL
from src.db import list_trusted_contacts, save_analysis, save_evidence
from src.demo_assets import SAMPLE_MESSAGES, generate_demo_wav_alert
from src.views.components import navigate_to, render_analysis_report_panel


def render(lang: str = "en", elderly_mode: bool = False) -> None:
    st.header("Family Voice Verification", icon=":material/record_voice_over:", anchor=False)
    st.markdown(
        "Protect against AI voice-cloning and fake family emergency money requests. "
        "Upload a suspicious voice message or analyze what the caller said, then verify via an agreed **Family Safety Question**."
    )

    st.warning(
        "**Honest Audio & Deepfake Limitation:** ScamShield 360 does **not** claim 100% deepfake detection. "
        "Modern AI voices and noisy calls cannot be verified purely by audio software. Always combine this check "
        "with a direct callback on your relative's known number and your agreed Family Safety Question."
    )

    tab_audio, tab_manual = st.tabs(["Upload Voice Message / Audio", "Analyze Spoken Words / Transcript"])

    with tab_audio:
        uploaded_audio = st.file_uploader(
            "Upload suspicious voice message (WAV, MP3, M4A, OGG)",
            type=["wav", "mp3", "m4a", "ogg"],
        )

        col_demo1, col_demo2 = st.columns([1, 2])
        with col_demo1:
            if st.button("Load Sample Test Audio (.wav)", icon=":material/volume_up:", width="stretch"):
                st.session_state["demo_wav_bytes"] = generate_demo_wav_alert()
        with col_demo2:
            if st.button("Load 'Fake Son Accident' Scenario Transcript", icon=":material/description:", width="stretch"):
                st.session_state["voice_manual_text"] = SAMPLE_MESSAGES["Family Emergency Voice Transcript"]
                st.info("Scenario loaded in the 'Analyze Spoken Words / Transcript' tab!")

        audio_bytes = None
        audio_mime = "audio/wav"
        audio_name = "sample_alert.wav"
        if uploaded_audio is not None:
            audio_bytes = uploaded_audio.read()
            audio_mime = uploaded_audio.type or "audio/wav"
            audio_name = uploaded_audio.name
        elif st.session_state.get("demo_wav_bytes"):
            audio_bytes = st.session_state["demo_wav_bytes"]

        if audio_bytes:
            st.audio(audio_bytes, format=audio_mime)
            c_analyze, c_save = st.columns(2)
            with c_analyze:
                if st.button("Transcribe & Analyze Audio", icon=":material/psychology:", type="primary", width="stretch"):
                    with st.spinner("Transcribing recording and analyzing urgency/manipulation..."):
                        res = analyze_audio_with_ai(
                            audio_bytes,
                            mime_type=audio_mime,
                            language=lang,
                            api_key_override=st.session_state.get("session_gemini_key"),
                            model=st.session_state.get("gemini_model", DEFAULT_GEMINI_MODEL),
                        )
                        res["feature_type"] = "voice_verification"
                        transcript = res.get("transcript", "")
                        aid = save_analysis(
                            feature_type="voice_verification",
                            input_preview=transcript or f"[Audio file: {audio_name}]",
                            risk_level=res.get("risk_level", "Unknown"),
                            manipulation_score=res.get("manipulation_score", 0),
                            tactics=res.get("tactics", []),
                            highlighted_phrases=res.get("highlighted_phrases", []),
                            summary=res.get("summary", ""),
                            report=res,
                            analysis_mode=res.get("analysis_mode", "gemini_audio"),
                            language=lang,
                        )
                        st.session_state["voice_result"] = res
                        st.session_state["voice_result_id"] = aid
                        st.session_state["voice_transcript"] = transcript
            with c_save:
                if st.button("Save Audio to Evidence Locker", icon=":material/folder_managed:", width="stretch"):
                    ev_id = save_evidence(
                        title=f"Voice Recording: {audio_name}",
                        category="audio",
                        platform="Voice Call / WhatsApp Voice Note",
                        notes="Uploaded via Family Voice Verification",
                        file_bytes=audio_bytes,
                        original_filename=audio_name,
                        mime_type=audio_mime,
                    )
                    st.success(f"Audio securely stored in Evidence Locker (Record #{ev_id}).")

    with tab_manual:
        spoken_text = st.text_area(
            "Type or paste what the caller/voice note said:",
            value=st.session_state.get("voice_manual_text", ""),
            height=135,
            placeholder="e.g., 'Dad I met with an accident, don't tell Mom, send Rs 25,000 to this new UPI right now!'",
        )
        if st.button("Analyze Voice Transcript for Manipulation", icon=":material/search:", type="primary", width="stretch"):
            if len(spoken_text.strip()) < 5:
                st.error("Please enter what the caller said before analyzing.")
            else:
                st.session_state["voice_manual_text"] = spoken_text.strip()
                with st.spinner("Analyzing urgency and emotional manipulation..."):
                    res = analyze_text_with_ai(
                        spoken_text.strip(),
                        context_label="family emergency voice message transcript",
                        language=lang,
                        api_key_override=st.session_state.get("session_gemini_key"),
                        model=st.session_state.get("gemini_model", DEFAULT_GEMINI_MODEL),
                    )
                    res["feature_type"] = "voice_verification"
                    res["limitations_note"] = (
                        "Text analysis checks manipulation patterns in the spoken request. "
                        "Always verify the caller's identity via a known number and Family Safety Question."
                    )
                    aid = save_analysis(
                        feature_type="voice_verification",
                        input_preview=res.get("sanitized_input", spoken_text.strip()),
                        risk_level=res.get("risk_level", "Unknown"),
                        manipulation_score=res.get("manipulation_score", 0),
                        tactics=res.get("tactics", []),
                        highlighted_phrases=res.get("highlighted_phrases", []),
                        summary=res.get("summary", ""),
                        report=res,
                        analysis_mode=res.get("analysis_mode", "gemini"),
                        language=lang,
                    )
                    st.session_state["voice_result"] = res
                    st.session_state["voice_result_id"] = aid
                    st.session_state["voice_transcript"] = res.get("sanitized_input", spoken_text.strip())

    if st.session_state.get("voice_result"):
        st.markdown("---")
        res = st.session_state["voice_result"]
        if res.get("transcript"):
            st.markdown("#### Extracted Audio Transcript")
            st.markdown(f"> {res['transcript']}")
        render_analysis_report_panel(
            res,
            original_text=st.session_state.get("voice_transcript", ""),
            analysis_id=st.session_state.get("voice_result_id"),
        )
        if res.get("limitations_note"):
            st.caption(res["limitations_note"])

    st.markdown("---")
    st.markdown("### 👨‍👩‍👧 Family Safety Verification Protocol")
    contacts = list_trusted_contacts()
    if not contacts:
        st.info(
            "You haven't configured an Agreed Family Safety Question yet. "
            "Add your family member & secret safety question in Settings."
        )
        if st.button("⚙️ Set Up Family Safety Question in Settings"):
            navigate_to("settings")
    else:
        names = [f"{c['name']} ({c['relationship']})" for c in contacts]
        selected_idx = st.selectbox("Select Trusted Family Member to Verify", range(len(contacts)), format_func=lambda i: names[i])
        contact = contacts[selected_idx]
        st.markdown(
            f"""
            <div class="ss-card-gold">
                <div><strong>Contact:</strong> {contact['name']} ({contact['relationship']}) · <code>{contact['phone']}</code></div>
                <div style="margin-top:0.4rem;"><strong>Agreed Family Safety Question:</strong> {contact.get('verification_question') or 'Not set — ask a personal family memory only they know.'}</div>
                <div style="margin-top:0.25rem;color:#CBD5E1;"><strong>Expected Hint (Private):</strong> {contact.get('verification_hint') or '—'}</div>
            </div>
            """,
            unsafe_allow_html=True,
        )
        msg_preview = st.text_area(
            "Draft Verification Request (requires your explicit confirmation before copying/sending):",
            value=(
                f"Hi {contact['name']}, I just received an urgent voice/call request asking for money. "
                f"Before doing anything, please call me on your regular number and answer our safety question: "
                f"'{contact.get('verification_question') or 'What was our first pet or childhood nickname?'}'"
            ),
            height=90,
        )
        if st.checkbox("I approve preparing this verification message to send manually", key="voice_approve_send"):
            st.code(msg_preview, language=None)
            st.success("Verification draft ready. Call them directly on their saved number above.")
