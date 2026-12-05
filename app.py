"""SCAMSHIELD 360 — Main Streamlit Application Entrypoint."""

from __future__ import annotations

import sys
from pathlib import Path

_ROOT_DIR = str(Path(__file__).resolve().parent)
if _ROOT_DIR not in sys.path:
    sys.path.insert(0, _ROOT_DIR)

import streamlit as st

from src.config import DEFAULT_GEMINI_MODEL, NAV_ITEMS, get_gemini_api_key
from src.db import get_setting, init_db, set_setting
from src.i18n import LANGUAGES, t
from src.styles import inject_theme_css
from src.views import (
    analysis_history,
    before_you_pay,
    conversation_decoder,
    cybercrime_rescue,
    digital_arrest,
    evidence_locker,
    home,
    panic_detector,
    safety_intervention,
    scam_simulator,
    settings,
    voice_verification,
)

st.set_page_config(
    page_title="SCAMSHIELD 360 — AI Fraud Protection Platform",
    page_icon=":material/shield:",
    layout="wide",
    initial_sidebar_state="expanded",
)


def _init_app_state() -> None:
    init_db()
    if "current_page" not in st.session_state:
        st.session_state["current_page"] = "home"
    if "elderly_mode" not in st.session_state:
        st.session_state["elderly_mode"] = get_setting("elderly_mode", "false") == "true"
    if "language" not in st.session_state:
        st.session_state["language"] = get_setting("language", "en")
    if "gemini_model" not in st.session_state:
        st.session_state["gemini_model"] = get_setting("gemini_model", DEFAULT_GEMINI_MODEL)


def main() -> None:
    _init_app_state()

    lang = st.session_state["language"]
    elderly_mode = st.session_state["elderly_mode"]
    inject_theme_css(elderly_mode=elderly_mode)

    with st.sidebar:
        st.markdown(
            """
            <div class="ss-sidebar-brand">
                <div class="ss-sidebar-title">SCAMSHIELD 360</div>
                <div class="ss-sidebar-sub">AI Human-Protection Command</div>
            </div>
            """,
            unsafe_allow_html=True,
        )

        if st.button(
            "EMERGENCY SOS",
            key="sidebar_sos_btn",
            icon=":material/emergency:",
            type="primary",
            width="stretch",
        ):
            st.session_state["current_page"] = "digital_arrest"
            st.rerun()

        st.space("small")
        for key, label, icon in NAV_ITEMS:
            is_active = st.session_state["current_page"] == key
            if st.button(
                label,
                key=f"nav_{key}",
                icon=icon,
                width="stretch",
                type="primary" if is_active else "secondary",
            ):
                st.session_state["current_page"] = key
                st.rerun()

        st.space("small")
        new_elderly = st.toggle(
            "Elderly Protection Mode",
            value=elderly_mode,
            key="sidebar_elderly_toggle",
        )
        if new_elderly != elderly_mode:
            st.session_state["elderly_mode"] = new_elderly
            set_setting("elderly_mode", "true" if new_elderly else "false")
            st.rerun()

        new_lang = st.selectbox(
            "Language",
            options=list(LANGUAGES.keys()),
            format_func=lambda k: LANGUAGES[k],
            index=list(LANGUAGES.keys()).index(lang if lang in LANGUAGES else "en"),
            key="sidebar_lang_select",
        )
        if new_lang != lang:
            st.session_state["language"] = new_lang
            set_setting("language", new_lang)
            st.rerun()

        has_key = bool(get_gemini_api_key(st.session_state.get("session_gemini_key")))
        if has_key:
            st.success("AI Engine: Gemini API Active", icon=":material/check_circle:")
        else:
            st.warning("AI Engine: Local Fallback Mode", icon=":material/warning:")

        st.caption(t("helpline_label", st.session_state["language"]))

    if st.session_state["elderly_mode"]:
        st.info(
            f"**{t('elderly_badge', st.session_state['language'])}** — Simplified large-text safety view active.",
            icon=":material/accessibility_new:",
        )

    page_map = {
        "home": home.render,
        "panic_detector": panic_detector.render,
        "digital_arrest": digital_arrest.render,
        "voice_verification": voice_verification.render,
        "conversation_decoder": conversation_decoder.render,
        "before_you_pay": before_you_pay.render,
        "cybercrime_rescue": cybercrime_rescue.render,
        "safety_intervention": safety_intervention.render,
        "scam_simulator": scam_simulator.render,
        "evidence_locker": evidence_locker.render,
        "analysis_history": analysis_history.render,
        "settings": settings.render,
    }

    active_renderer = page_map.get(st.session_state["current_page"], home.render)
    active_renderer(lang=st.session_state["language"], elderly_mode=st.session_state["elderly_mode"])


if __name__ == "__main__":
    main()
