"""Feature 6: Cybercrime Rescue Assistant view."""

from __future__ import annotations

import streamlit as st

from src.ai_engine import generate_rescue_guidance
from src.config import DEFAULT_GEMINI_MODEL, OFFICIAL_RESOURCES
from src.db import save_evidence
from src.views.components import navigate_to


def render(lang: str = "en", elderly_mode: bool = False) -> None:
    st.header("Cybercrime Rescue Assistant", icon=":material/support_agent:", anchor=False)
    st.markdown(
        """
        <div class="ss-card-gold">
            <strong style="color:#67E8F9;font-size:1.1rem;">You Are Not Alone — And This Is Not Your Fault.</strong>
            <p style="margin:0.4rem 0 0 0;color:#E2E8F0;">
                Fraudsters use sophisticated psychological pressure that affects students, professionals, and elders alike.
                Stay calm and follow the steps below right away to protect your remaining funds and report the incident.
            </p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    c1, c2 = st.columns(2)
    with c1:
        st.markdown(
            f"""
            <div class="ss-emergency-box">
                <div class="ss-emergency-title">📞 CALL {OFFICIAL_RESOURCES['helpline']} IMMEDIATELY</div>
                <p style="margin:0;color:#FEE2E2;">
                    India's National Cybercrime Helpline (<strong>1930</strong>) operates 24/7.
                    Reporting within the golden window helps authorities request a freeze on disputed fund flows.
                </p>
            </div>
            """,
            unsafe_allow_html=True,
        )
    with c2:
        st.markdown(
            f"""
            <div class="ss-card">
                <strong style="color:#67E8F9;font-size:1.15rem;">🌐 Official Reporting Portal</strong>
                <p style="margin:0.4rem 0;">File your formal complaint with transaction details & screenshots at:</p>
                <p style="margin:0;"><strong>{OFFICIAL_RESOURCES['portal_url']}</strong></p>
                <p style="margin:0.4rem 0 0 0;color:#94A3B8;font-size:0.88rem;">
                    Also report suspicious fraud calls/SMS on Chakshu: {OFFICIAL_RESOURCES['chakshu_url']}
                </p>
            </div>
            """,
            unsafe_allow_html=True,
        )

    st.markdown("### Immediate Action Checklist")
    st.checkbox("1. Stop all further transfers and disconnect from the caller / chat immediately.", key="res_c1")
    st.checkbox("2. Call National Cybercrime Helpline 1930 with your UTR / Transaction ID ready.", key="res_c2")
    st.checkbox("3. Contact your bank using ONLY the official toll-free number on the back of your debit card or inside your official banking app to secure/freeze compromised channels.", key="res_c3")
    st.checkbox("4. Uninstall any remote-access apps (AnyDesk, TeamViewer, QuickSupport) if installed, and change banking passwords from a clean device.", key="res_c4")
    st.checkbox("5. Preserve unedited screenshots, call logs, UPI IDs, and SMS alerts — never delete chats before filing at cybercrime.gov.in.", key="res_c5")

    st.markdown("---")
    st.markdown("### Get Personalized, Supportive Rescue Guidance")
    with st.form("rescue_ai_form"):
        money_lost = st.radio("Did a financial transfer or unauthorized debit already happen?", ["Yes", "No, I escaped before paying"], horizontal=True)
        hours_since = st.selectbox("How long ago did this happen?", ["Within last 1 hour", "1–6 hours ago", "6–24 hours ago", "More than 24 hours ago"])
        incident_summary = st.text_area(
            "Briefly describe what happened (do NOT enter your OTPs, PINs, or passwords):",
            height=110,
            placeholder="e.g., I transferred Rs. 15,000 via UPI after a fake courier customs threat...",
        )
        ask_rescue = st.form_submit_button("Generate Tailored Rescue Plan", icon=":material/support_agent:", type="primary", width="stretch")

    if ask_rescue:
        with st.spinner("Preparing compassionate rescue plan..."):
            guidance = generate_rescue_guidance(
                incident_summary=incident_summary,
                money_lost=(money_lost == "Yes"),
                hours_since=hours_since,
                language=lang,
                api_key_override=st.session_state.get("session_gemini_key"),
                model=st.session_state.get("gemini_model", DEFAULT_GEMINI_MODEL),
            )
            st.session_state["rescue_guidance"] = guidance

    if st.session_state.get("rescue_guidance"):
        g = st.session_state["rescue_guidance"]
        st.success(g.get("message", ""))
        for idx, step in enumerate(g.get("tailored_steps", []), 1):
            st.markdown(f"**{idx}.** {step}")

    st.markdown("---")
    st.markdown("### 🗄️ Quick-Log Transaction ID & Screenshot to Evidence Locker")
    st.caption("Keep your UTR / Transaction ID, amount, and screenshots organized for 1930 and cybercrime.gov.in.")
    with st.form("rescue_evidence_form"):
        c_a, c_b = st.columns(2)
        with c_a:
            ev_title = st.text_input("Incident / Record Title", placeholder="e.g., Fake Police UPI Transfer")
            tx_id = st.text_input("Transaction ID / UTR Number", placeholder="e.g., 432198765432")
        with c_b:
            platform = st.text_input("Payment App / Bank / Platform", placeholder="e.g., PhonePe / SBI / WhatsApp")
            amount = st.text_input("Amount (INR)", placeholder="e.g., 45000")
        notes = st.text_area("Caller Number / Suspect UPI ID / Notes (no PINs/OTPs)", height=80)
        ev_file = st.file_uploader("Attach Payment Receipt or Chat Screenshot (optional)", type=["png", "jpg", "jpeg", "webp", "pdf"])
        save_ev = st.form_submit_button("Save to Evidence Locker", icon=":material/save:", width="stretch")

    if save_ev:
        if not ev_title.strip():
            st.error("Please provide an Incident / Record Title.")
        else:
            file_bytes = ev_file.read() if ev_file else None
            ev_id = save_evidence(
                title=ev_title,
                category="transaction_record" if tx_id.strip() else "screenshot",
                platform=platform,
                transaction_id=tx_id,
                amount_inr=amount,
                notes=notes,
                file_bytes=file_bytes,
                original_filename=ev_file.name if ev_file else "",
                mime_type=ev_file.type if ev_file else "",
            )
            st.success(f"Saved securely to Evidence Locker (Record #{ev_id}).")

    if st.button("Open Full Evidence Locker →"):
        navigate_to("evidence_locker")
