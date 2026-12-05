"""Settings, Elderly Mode, Language, Trusted Family Contacts & Cyber Safety Education."""

from __future__ import annotations

import streamlit as st

from src.ai_engine import test_gemini_connection
from src.config import DEFAULT_GEMINI_MODEL, get_gemini_api_key
from src.db import (
    add_trusted_contact,
    clear_all_analyses,
    delete_trusted_contact,
    list_trusted_contacts,
    set_setting,
)
from src.i18n import LANGUAGES


def render(lang: str = "en", elderly_mode: bool = False) -> None:
    st.header("Settings, Family Contacts & Cyber Safety Education", icon=":material/settings:", anchor=False)

    tab_prefs, tab_contacts, tab_ai, tab_edu = st.tabs(
        [
            "Accessibility & Language",
            "Trusted Family Contacts",
            "AI Engine & Privacy",
            "Cyber Safety Education",
        ]
    )

    with tab_prefs:
        st.markdown("### 👵 Elderly Protection Mode & Language")
        new_elderly = st.toggle(
            "Enable Elderly Protection Mode (larger text, bigger buttons, simplified layout)",
            value=elderly_mode,
        )
        new_lang = st.selectbox(
            "Preferred Language (English / Hindi / Kannada)",
            options=list(LANGUAGES.keys()),
            format_func=lambda k: LANGUAGES[k],
            index=list(LANGUAGES.keys()).index(lang if lang in LANGUAGES else "en"),
        )
        if st.button("💾 Save Accessibility & Language Settings", type="primary"):
            set_setting("elderly_mode", "true" if new_elderly else "false")
            set_setting("language", new_lang)
            st.session_state["elderly_mode"] = new_elderly
            st.session_state["language"] = new_lang
            st.success("Preferences updated!")
            st.rerun()

    with tab_contacts:
        st.markdown("### 👨‍👩‍👧 Trusted Family Contacts & Agreed Safety Questions")
        st.caption(
            "Add trusted family members and a secret Family Safety Question only you and they know. "
            "ScamShield 360 never sends messages automatically without your approval."
        )
        with st.form("add_contact_form"):
            c1, c2 = st.columns(2)
            with c1:
                cname = st.text_input("Name*", placeholder="e.g., Ramesh Sharma")
                crel = st.text_input("Relationship*", placeholder="e.g., Father / Sister / Spouse")
            with c2:
                cphone = st.text_input("Phone Number*", placeholder="+91-98XXXXXXXX")
                is_prim = st.checkbox("Set as Primary Emergency Contact")
            cques = st.text_input(
                "Agreed Family Safety Question",
                placeholder="e.g., What was the name of our first dog in Mysuru?",
            )
            chint = st.text_input("Private Verification Hint (optional)", placeholder="e.g., Starts with B")
            if st.form_submit_button("Save Trusted Contact", icon=":material/person_add:", type="primary", width="stretch"):
                if not cname.strip() or not crel.strip() or not cphone.strip():
                    st.error("Name, relationship, and phone number are required.")
                else:
                    add_trusted_contact(cname, crel, cphone, cques, chint, is_primary=is_prim)
                    st.success(f"Added {cname} to Trusted Family Contacts.")
                    st.rerun()

        contacts = list_trusted_contacts()
        if contacts:
            st.markdown("#### Saved Contacts")
            for c in contacts:
                col_info, col_del = st.columns([4, 1])
                with col_info:
                    prim_tag = " ⭐ PRIMARY" if c["is_primary"] else ""
                    st.markdown(
                        f"""
                        <div class="ss-card">
                            <strong style="color:#67E8F9;">{c['name']} ({c['relationship']}){prim_tag}</strong> — <code>{c['phone']}</code><br>
                            <span style="color:#CBD5E1;font-size:0.9rem;">Safety Question: {c.get('verification_question') or 'Not set'}</span>
                        </div>
                        """,
                        unsafe_allow_html=True,
                    )
                with col_del:
                    if st.button("Remove", key=f"del_contact_{c['id']}", width="stretch"):
                        delete_trusted_contact(c["id"])
                        st.rerun()

    with tab_ai:
        st.markdown("### 🤖 Gemini API Configuration & Data Privacy")
        env_key = get_gemini_api_key(st.session_state.get("session_gemini_key"))
        if env_key:
            st.success("Gemini API key is configured (kept masked and never written to source code).")
        else:
            st.warning(
                "No `GEMINI_API_KEY` found in environment/`.env`. Text analysis runs in transparent "
                "Local Heuristic Pattern Mode; Vision OCR & Audio STT require a Gemini API key."
            )

        session_key = st.text_input(
            "Optional: Enter Gemini API Key for this session only (stored in memory, never saved to disk)",
            type="password",
            value=st.session_state.get("session_gemini_key", ""),
        )
        model_options = ["gemini-3.5-flash", "gemini-3.5-flash-lite", "gemini-3.7-flash", "gemini-3.8-flash"]
        cur_model = st.session_state.get("gemini_model", "gemini-3.5-flash")
        model_idx = model_options.index(cur_model) if cur_model in model_options else 0
        model_choice = st.selectbox(
            "Gemini Model",
            model_options,
            index=model_idx,
        )
        c_t1, c_t2 = st.columns(2)
        with c_t1:
            if st.button("Apply Session AI Settings", width="stretch"):
                st.session_state["session_gemini_key"] = session_key.strip()
                st.session_state["gemini_model"] = model_choice
                set_setting("gemini_model", model_choice)
                st.success("Session AI configuration updated.")
        with c_t2:
            if st.button("Test Gemini Connection", icon=":material/wifi:", width="stretch"):
                ok, msg = test_gemini_connection(
                    get_gemini_api_key(session_key.strip() or st.session_state.get("session_gemini_key")),
                    model=model_choice or DEFAULT_GEMINI_MODEL,
                )
                if ok:
                    st.success(msg)
                else:
                    st.error(msg)

        st.markdown("---")
        st.markdown("#### Data Deletion Controls")
        if st.button("🗑️ Clear All Saved Analysis History"):
            deleted = clear_all_analyses()
            st.success(f"Deleted {deleted} analysis record(s) from SQLite.")

    with tab_edu:
        st.markdown("### 📚 Cyber Safety Education for Indian Citizens")
        st.markdown(
            """
            <div class="ss-card">
                <strong style="color:#67E8F9;">1. Why 'Digital Arrest' Is Always Fake</strong>
                <p>Under Indian criminal law, no agency (Police, CBI, ED, NCB, Customs, or RBI) arrests people on WhatsApp/Skype video calls or asks for money to clear charges.</p>
            </div>
            <div class="ss-card">
                <strong style="color:#67E8F9;">2. The Golden Rule of UPI & OTP</strong>
                <p>Entering your UPI PIN is ONLY for <strong>sending</strong> money, never for receiving money or verifying an account. Never share OTPs or install AnyDesk/TeamViewer.</p>
            </div>
            <div class="ss-card">
                <strong style="color:#67E8F9;">3. Defeating AI Voice Cloning</strong>
                <p>Always verify urgent family requests by calling your relative's known number directly and asking a pre-agreed <strong>Family Safety Question</strong>.</p>
            </div>
            <div class="ss-card">
                <strong style="color:#67E8F9;">4. Official Helpline & Portals</strong>
                <p>Call <strong>1930</strong> immediately for financial cyber fraud and report at <strong>https://cybercrime.gov.in/</strong>.</p>
            </div>
            """,
            unsafe_allow_html=True,
        )
