"""Feature 4: Scam Conversation Decoder view (Screenshots + WhatsApp/SMS/Email)."""

from __future__ import annotations

import streamlit as st

from src.ai_engine import analyze_screenshot_with_ai, analyze_text_with_ai
from src.config import DEFAULT_GEMINI_MODEL
from src.db import save_analysis, save_evidence
from src.demo_assets import generate_demo_scam_screenshot
from src.views.components import render_analysis_report_panel


def render(lang: str = "en", elderly_mode: bool = False) -> None:
    st.header("Scam Conversation Decoder", icon=":material/manage_search:", anchor=False)
    st.markdown(
        "Upload suspicious **WhatsApp, SMS, or email screenshots** for Gemini Vision text extraction, "
        "or paste messages directly to expose hidden manipulation strategies."
    )

    tab_img, tab_paste = st.tabs(["📸 Upload Screenshot / Image", "💬 Paste WhatsApp / SMS / Email"])

    with tab_img:
        uploaded_img = st.file_uploader(
            "Upload conversation screenshot (PNG, JPG, JPEG, WEBP)",
            type=["png", "jpg", "jpeg", "webp"],
        )

        if st.button("Load Fake Police Digital Arrest Demo Screenshot (Hackathon Demo)", icon=":material/science:", width="stretch"):
            st.session_state["demo_scam_png"] = generate_demo_scam_screenshot()

        img_bytes = None
        img_name = "demo_digital_arrest_chat.png"
        if uploaded_img is not None:
            img_bytes = uploaded_img.read()
            img_name = uploaded_img.name
        elif st.session_state.get("demo_scam_png"):
            img_bytes = st.session_state["demo_scam_png"]

        if img_bytes:
            col_prev, col_actions = st.columns([1, 1.2])
            with col_prev:
                st.image(
                    img_bytes,
                    caption=f"Screenshot Preview: {img_name}",
                    width="stretch",
                    alt=f"Uploaded conversation screenshot {img_name} prepared for scam analysis",
                )
            with col_actions:
                st.markdown("#### Screenshot Actions")
                if st.button("Extract Text & Decode Screenshot (Gemini Vision)", icon=":material/smart_toy:", type="primary", width="stretch"):
                    with st.spinner("Extracting conversation text and analyzing manipulation tactics..."):
                        res = analyze_screenshot_with_ai(
                            img_bytes,
                            language=lang,
                            api_key_override=st.session_state.get("session_gemini_key"),
                            model=st.session_state.get("gemini_model", DEFAULT_GEMINI_MODEL),
                        )
                        res["feature_type"] = "conversation_decoder"
                        extracted = res.get("extracted_text", "")
                        if res.get("analysis_mode") == "gemini_vision":
                            aid = save_analysis(
                                feature_type="conversation_decoder",
                                input_preview=extracted or f"[Screenshot: {img_name}]",
                                risk_level=res.get("risk_level", "Unknown"),
                                manipulation_score=res.get("manipulation_score", 0),
                                tactics=res.get("tactics", []),
                                highlighted_phrases=res.get("highlighted_phrases", []),
                                summary=res.get("summary", ""),
                                report=res,
                                analysis_mode="gemini_vision",
                                language=lang,
                            )
                            st.session_state["decoder_result_id"] = aid
                        else:
                            st.session_state["decoder_result_id"] = None
                        st.session_state["decoder_result"] = res
                        st.session_state["decoder_text"] = extracted

                if st.button("Preserve Screenshot in Evidence Locker", icon=":material/folder_managed:", width="stretch"):
                    ev_id = save_evidence(
                        title=f"Conversation Screenshot: {img_name}",
                        category="screenshot",
                        platform="WhatsApp / Chat Screenshot",
                        notes="Preserved via Scam Conversation Decoder",
                        file_bytes=img_bytes,
                        original_filename=img_name,
                        mime_type="image/png",
                    )
                    st.success(f"Screenshot preserved with SHA-256 hash in Evidence Locker (Record #{ev_id}).")

                st.caption(
                    "If Gemini Vision is offline/unconfigured, paste the visible chat text in the 'Paste WhatsApp / SMS / Email' tab for instant local pattern analysis."
                )

    with tab_paste:
        channel = st.selectbox("Message Channel", ["WhatsApp", "SMS", "Email", "Other Chat"])
        pasted = st.text_area(
            f"Paste the suspicious {channel} conversation here:",
            height=170,
            placeholder="Paste full message or conversation thread here...",
        )
        if st.button("Decode Conversation Strategy", icon=":material/search:", type="primary", width="stretch"):
            if len(pasted.strip()) < 5:
                st.error("Please paste at least a short message to decode.")
            else:
                with st.spinner("Decoding manipulation tactics and scammer strategy..."):
                    res = analyze_text_with_ai(
                        pasted.strip(),
                        context_label=f"{channel} conversation",
                        language=lang,
                        api_key_override=st.session_state.get("session_gemini_key"),
                        model=st.session_state.get("gemini_model", DEFAULT_GEMINI_MODEL),
                    )
                    res["feature_type"] = "conversation_decoder"
                    aid = save_analysis(
                        feature_type="conversation_decoder",
                        input_preview=res.get("sanitized_input", pasted.strip()),
                        risk_level=res.get("risk_level", "Unknown"),
                        manipulation_score=res.get("manipulation_score", 0),
                        tactics=res.get("tactics", []),
                        highlighted_phrases=res.get("highlighted_phrases", []),
                        summary=res.get("summary", ""),
                        report=res,
                        analysis_mode=res.get("analysis_mode", "gemini"),
                        language=lang,
                    )
                    st.session_state["decoder_result"] = res
                    st.session_state["decoder_result_id"] = aid
                    st.session_state["decoder_text"] = res.get("sanitized_input", pasted.strip())

    if st.session_state.get("decoder_result"):
        st.markdown("---")
        res = st.session_state["decoder_result"]
        if res.get("image_meta"):
            st.caption(f"Inspected Image: {res['image_meta']} | Detected Platform: {res.get('platform_guess', 'Unknown')}")
        if res.get("extracted_text"):
            with st.expander("📄 Extracted Text from Screenshot", expanded=True):
                st.text(res["extracted_text"])
        render_analysis_report_panel(
            res,
            original_text=st.session_state.get("decoder_text", ""),
            analysis_id=st.session_state.get("decoder_result_id"),
        )
