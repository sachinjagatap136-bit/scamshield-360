"""Home Dashboard view for ScamShield 360."""

from __future__ import annotations

import plotly.graph_objects as go
import streamlit as st

from src.config import OFFICIAL_RESOURCES
from src.db import get_dashboard_stats, list_analyses
from src.i18n import t
from src.styles import render_risk_badge
from src.views.components import navigate_to


SEVEN_FEATURES = [
    (
        "panic_detector",
        "1. Panic Pattern Detector",
        ":material/psychology:",
        "Detect fear creation, urgency, secrecy, and authority impersonation in messages or call transcripts.",
    ),
    (
        "digital_arrest",
        "2. Digital Arrest Escape Mode",
        ":material/emergency:",
        "Emergency protection with 'I AM UNDER PRESSURE' mode, legal truth, and elderly-friendly escape steps.",
    ),
    (
        "voice_verification",
        "3. Family Voice Verification",
        ":material/record_voice_over:",
        "Analyze suspicious voice notes for emotional urgency and verify with agreed Family Safety Questions.",
    ),
    (
        "conversation_decoder",
        "4. Scam Conversation Decoder",
        ":material/manage_search:",
        "Upload WhatsApp, SMS, or email screenshots for Gemini Vision text extraction and strategy breakdown.",
    ),
    (
        "before_you_pay",
        "5. Before You Pay Checkpoint",
        ":material/payments:",
        "5-question financial safety checkpoint before transferring money — risk score and verification checklist.",
    ),
    (
        "cybercrime_rescue",
        "6. Cybercrime Rescue Assistant",
        ":material/support_agent:",
        "Zero-blame emergency support, India Helpline 1930, cybercrime.gov.in steps, and UTR evidence logging.",
    ),
    (
        "safety_intervention",
        "7. 60-Second Safety Intervention",
        ":material/timer:",
        "Interactive 5-stage guided pause (STOP -> UNDERSTAND -> VERIFY -> CONTACT -> PROTECT) to break panic.",
    ),
]


def render(lang: str = "en", elderly_mode: bool = False) -> None:
    """Render the ScamShield 360 Home Dashboard."""
    st.markdown(
        f"""
        <div class="ss-hero">
            <div class="ss-hero-pill">
                <span class="ss-pulse-dot" aria-hidden="true"></span>
                <span>AI Human-Protection Command Center</span>
            </div>
            <h1 class="ss-hero-title">{t('app_title', lang)}</h1>
            <div class="ss-hero-rotator-row" aria-label="Built to Detect, Prevent, Protect, and Secure against AI scams">
                <span>AI-Powered Defense to</span>
                <span class="ss-rotator-window" aria-hidden="true">
                    <span class="ss-rotator-word">DETECT</span>
                    <span class="ss-rotator-word">PREVENT</span>
                    <span class="ss-rotator-word">PROTECT</span>
                    <span class="ss-rotator-word">SECURE</span>
                </span>
                <span>Every Citizen</span>
            </div>
            <div class="ss-hero-tagline">"{t('tagline', lang)}"</div>
            <p class="ss-hero-sub">{t('sub_tagline', lang)}</p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    # Primary CTA Row: Start Protection + Emergency SOS + 60s Safety Intervention
    c1, c2, c3 = st.columns([0.95, 1.6, 1.05])
    with c1:
        if st.button(
            t("start_protection", lang),
            key="home_cta_start",
            icon=":material/shield:",
            type="primary",
            width="stretch",
        ):
            navigate_to("panic_detector")
    with c2:
        if st.button(
            t("emergency_sos", lang),
            key="home_cta_sos",
            icon=":material/emergency:",
            width="stretch",
        ):
            navigate_to("digital_arrest")
    with c3:
        if st.button(
            "60s Safety Intervention",
            key="home_cta_60s",
            icon=":material/timer:",
            width="stretch",
        ):
            navigate_to("safety_intervention")

    st.space("small")

    # Real Statistics from SQLite (zero fabricated numbers)
    stats = get_dashboard_stats()
    st.subheader("Live Protection Telemetry", anchor=False)
    st.caption("Real-time counts computed directly from your local SQLite database.")
    m1, m2, m3, m4 = st.columns(4)
    metrics = [
        (m1, stats["messages_analysed"], "Messages & Cases Analysed", "ss-delay-1"),
        (m2, stats["suspicious_patterns_detected"], "Suspicious Patterns Detected", "ss-delay-2"),
        (m3, stats["safety_interventions_completed"], "Safety Interventions Completed", "ss-delay-3"),
        (m4, stats["reports_saved"], "Analysis Reports Saved", "ss-delay-4"),
    ]
    for col, val, label, delay_cls in metrics:
        with col:
            st.markdown(
                f"""
                <div class="ss-metric {delay_cls}">
                    <div class="ss-metric-val">{val}</div>
                    <div class="ss-metric-lbl">{label}</div>
                </div>
                """,
                unsafe_allow_html=True,
            )

    st.space("small")

    # Seven Main Feature Cards
    st.subheader("Seven Core Human-Protection Modules", anchor=False)
    if elderly_mode:
        st.info("Elderly Protection Mode is ON — large typography and simplified emergency actions are enabled.")

    for i in range(0, len(SEVEN_FEATURES), 2):
        cols = st.columns(2)
        for j in range(2):
            if i + j < len(SEVEN_FEATURES):
                key, title, icon, desc = SEVEN_FEATURES[i + j]
                delay_cls = f"ss-delay-{((i + j) % 4) + 1}"
                with cols[j]:
                    st.markdown(
                        f"""
                        <div class="ss-card {delay_cls}">
                            <div class="ss-card-title">{title}</div>
                            <div class="ss-card-desc">{desc}</div>
                        </div>
                        """,
                        unsafe_allow_html=True,
                    )
                    if st.button(
                        f"Open {title.split('. ', 1)[1]}",
                        key=f"home_nav_{key}",
                        icon=icon,
                        width="stretch",
                    ):
                        navigate_to(key)

    st.space("small")

    # Charts + Recent Analyses (Strict real data)
    left, right = st.columns([1, 1.2])
    with left:
        st.subheader("Risk Distribution (Recorded Analyses)", anchor=False)
        rb = stats.get("risk_breakdown") or {}
        if rb:
            labels = list(rb.keys())
            values = list(rb.values())
            color_map = {
                "Critical": "#EF4444",
                "High": "#F97316",
                "Medium": "#06B6D4",
                "Low": "#22C55E",
                "Unknown": "#64748B",
            }
            fig = go.Figure(
                data=[
                    go.Pie(
                        labels=labels,
                        values=values,
                        hole=0.56,
                        marker=dict(
                            colors=[color_map.get(l, "#38BDF8") for l in labels],
                            line=dict(color="#030816", width=2),
                        ),
                    )
                ]
            )
            fig.update_layout(
                paper_bgcolor="rgba(0,0,0,0)",
                plot_bgcolor="rgba(0,0,0,0)",
                font=dict(color="#F8FAFC"),
                margin=dict(t=15, b=15, l=15, r=15),
                height=290,
            )
            st.plotly_chart(
                fig,
                width="stretch",
                alt="Breakdown of recorded scam analyses by risk severity level.",
            )
        else:
            st.info(
                "No analyses recorded yet. Run the Panic Pattern Detector, Conversation Decoder, "
                "or Before You Pay checkpoint to populate live risk telemetry."
            )

    with right:
        st.subheader("Recent Analyses", anchor=False)
        recent = list_analyses(limit=4)
        if not recent:
            st.info("Your recent scam analyses will appear here once you scan a message, screenshot, or audio file.")
        else:
            for item in recent:
                badge = render_risk_badge(item["risk_level"])
                st.markdown(
                    f"""
                    <div class="ss-card">
                        <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:0.35rem;">
                            <strong style="color:#67E8F9;">#{item['id']} · {item['feature_type'].replace('_', ' ').title()}</strong>
                            {badge}
                        </div>
                        <div style="color:#E2E8F0;font-size:0.9rem;">{item['summary'][:160]}</div>
                        <div style="color:#94A3B8;font-size:0.8rem;margin-top:0.35rem;">{item['created_at']} · Score: {item['manipulation_score']}/100</div>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )

    st.space("small")
    with st.expander("Live Hackathon Demo Guide (Student Fake Police Call Scenario)", icon=":material/school:"):
        st.markdown(
            """
            1. Click **Emergency SOS** to enter **Digital Arrest Escape Mode** and press **I AM UNDER PRESSURE**.
            2. Open **Conversation Decoder** and click **Load Fake Police Digital Arrest Demo Screenshot** (or upload your own).
            3. Inspect how AI extracts the WhatsApp threat, highlights fear/urgency/secrecy, and explains the manipulation.
            4. Click **Start 60s Safety Intervention** to walk through **STOP → UNDERSTAND → VERIFY → CONTACT → PROTECT**.
            5. Check **Home Dashboard** or **Analysis History** to verify real telemetry updated from SQLite!
            """
        )
        st.caption(
            f"Official India Cybercrime Helpline: **{OFFICIAL_RESOURCES['helpline']}** | Portal: {OFFICIAL_RESOURCES['portal_url']}"
        )
