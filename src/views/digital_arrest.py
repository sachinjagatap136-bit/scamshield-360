"""Feature 2: Digital Arrest Escape Mode view."""

from __future__ import annotations

import streamlit as st

from src.config import OFFICIAL_RESOURCES
from src.db import list_trusted_contacts, save_intervention
from src.i18n import LANGUAGES, t
from src.views.components import navigate_to


def render(lang: str = "en", elderly_mode: bool = False) -> None:
    st.header("Digital Arrest Escape Mode", icon=":material/emergency:", anchor=False)

    # Quick language switcher right inside Emergency Mode for elderly/regional accessibility
    sel_lang = st.radio(
        "Emergency Instruction Language",
        options=list(LANGUAGES.keys()),
        format_func=lambda k: LANGUAGES[k],
        index=list(LANGUAGES.keys()).index(lang if lang in LANGUAGES else "en"),
        horizontal=True,
    )

    st.markdown(
        f"""
        <div class="ss-emergency-box">
            <div class="ss-emergency-title">⚖️ {t('digital_arrest_banner', sel_lang)}</div>
            <p style="font-size:1.05rem;line-height:1.65;color:#FEE2E2;margin-bottom:0.5rem;">
                {t('digital_arrest_truth', sel_lang)}
            </p>
            <p style="font-weight:800;font-size:1.08rem;color:#FDE047;margin:0;">
                🛑 {t('do_not_pay', sel_lang)}
            </p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    # Large primary Emergency Activation Button
    if st.button(
        t("under_pressure_btn", sel_lang),
        icon=":material/emergency:",
        type="primary",
        width="stretch",
    ):
        st.session_state["pressure_mode_active"] = True
        save_intervention(
            scenario_title="Digital Arrest Escape Activated ('I AM UNDER PRESSURE')",
            completed_steps=[1],
            status="in_progress",
            notes="User activated Digital Arrest Escape Mode.",
        )

    if st.session_state.get("pressure_mode_active"):
        st.success(
            "You are safe. Stay calm — you do NOT have to stay on that call or pay anything. Follow these 5 steps slowly:"
        )

    # Elderly-friendly big step cards
    st.markdown(f"### {t('escape_steps_title', sel_lang)}")
    steps = [
        t("escape_step_1", sel_lang),
        t("escape_step_2", sel_lang),
        t("escape_step_3", sel_lang),
        t("escape_step_4", sel_lang),
        t("escape_step_5", sel_lang),
    ]
    for s in steps:
        st.markdown(
            f"""
            <div class="ss-card-gold" style="font-size:{'1.2rem' if elderly_mode else '1.05rem'};font-weight:600;">
                {s}
            </div>
            """,
            unsafe_allow_html=True,
        )

    st.markdown("### How to Safely End a Suspicious Call / Video Call")
    col1, col2 = st.columns(2)
    with col1:
        st.markdown(
            """
            <div class="ss-card">
                <strong style="color:#67E8F9;">📵 Step-by-Step Safe Exit</strong>
                <ul style="margin-top:0.5rem;line-height:1.7;">
                    <li>Do not argue or try to convince the caller.</li>
                    <li>Simply press the red <strong>End Call</strong> button or close WhatsApp/Skype/Zoom.</li>
                    <li>Turn on <strong>Airplane Mode</strong> for 2 minutes if they keep redialing relentlessly.</li>
                    <li>Never install AnyDesk, TeamViewer, or QuickSupport.</li>
                </ul>
            </div>
            """,
            unsafe_allow_html=True,
        )
    with col2:
        st.markdown(
            f"""
            <div class="ss-card">
                <strong style="color:#67E8F9;">🇮🇳 Official Cybercrime Reporting</strong>
                <ul style="margin-top:0.5rem;line-height:1.7;">
                    <li><strong>National Cybercrime Helpline:</strong> <code>{OFFICIAL_RESOURCES['helpline']}</code></li>
                    <li><strong>Online Portal:</strong> {OFFICIAL_RESOURCES['portal_url']}</li>
                    <li><strong>Suspected Fraud Call/SMS (Chakshu):</strong> {OFFICIAL_RESOURCES['chakshu_url']}</li>
                    <li>Keep screenshots and caller numbers in the Evidence Locker.</li>
                </ul>
            </div>
            """,
            unsafe_allow_html=True,
        )

    # Trusted Family Contact Assistance (Never auto-sends without explicit user approval)
    st.markdown("### 👨‍👩‍👧 Trusted Family Contact Assistance")
    contacts = list_trusted_contacts()
    if not contacts:
        st.info("No Trusted Family Contacts saved yet. Add a family member in **Settings** for instant verification support.")
        if st.button("➕ Add Trusted Family Contact Now"):
            navigate_to("settings")
    else:
        primary = contacts[0]
        st.markdown(
            f"""
            <div class="ss-card">
                <strong>Primary Trusted Contact:</strong> {primary['name']} ({primary['relationship']}) — <code>{primary['phone']}</code>
            </div>
            """,
            unsafe_allow_html=True,
        )
        draft_msg = st.text_area(
            "Review message before copying/sending manually to your trusted contact (ScamShield never sends messages automatically):",
            value=(
                f"Hi {primary['name']}, someone on a call/video call is pressuring me with threats "
                "and asking for secrecy/money. I disconnected as a safety step. Please call me right now."
            ),
            height=90,
        )
        if st.checkbox("I confirm I want to prepare this alert for my family member", key="da_confirm_msg"):
            st.code(draft_msg, language=None)
            st.caption("Copy and send this via your phone/SMS/WhatsApp, or call them directly now.")

    st.markdown("---")
    c_a, c_b = st.columns(2)
    with c_a:
        if st.button("Launch Guided 60-Second Safety Intervention", icon=":material/timer:", type="primary", width="stretch"):
            st.session_state["intervention_context"] = {
                "scenario_title": "Digital Arrest Escape Follow-Up",
                "tactics": ["Fear Creation", "Authority Impersonation", "Secrecy Demand"],
                "risk_level": "Critical",
            }
            navigate_to("safety_intervention")
    with c_b:
        if st.button("Decode Screenshot from This Call", icon=":material/manage_search:", width="stretch"):
            navigate_to("conversation_decoder")
