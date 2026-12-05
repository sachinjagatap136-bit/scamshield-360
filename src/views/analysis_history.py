"""Additional Feature: Scam Analysis History view."""

from __future__ import annotations

import streamlit as st

from src.db import delete_analysis, list_analyses
from src.reports import format_report_json, format_report_markdown
from src.styles import render_risk_badge


def render(lang: str = "en", elderly_mode: bool = False) -> None:
    st.header("Scam Analysis History", icon=":material/analytics:", anchor=False)
    st.markdown("Inspect past manipulation scans, download formal reports, or delete saved entries.")

    c1, c2 = st.columns(2)
    with c1:
        f_filter = st.selectbox(
            "Filter by Module",
            ["All", "panic_detector", "conversation_decoder", "voice_verification", "before_you_pay"],
        )
    with c2:
        r_filter = st.selectbox("Filter by Risk Level", ["All", "Critical", "High", "Medium", "Low", "Unknown"])

    records = list_analyses(feature_type=f_filter, risk_level=r_filter, limit=100)
    if not records:
        st.info("No analysis records match the selected filters.")
        return

    st.caption(f"Showing {len(records)} recorded analysis report(s) from SQLite.")
    for rec in records:
        badge = render_risk_badge(rec["risk_level"])
        st.markdown(
            f"""
            <div class="ss-card">
                <div style="display:flex;justify-content:space-between;align-items:center;">
                    <strong style="color:#67E8F9;">Report #{rec['id']} · {rec['feature_type'].replace('_', ' ').title()}</strong>
                    {badge}
                </div>
                <div style="color:#CBD5E1;margin-top:0.35rem;">{rec['summary']}</div>
                <div style="color:#94A3B8;font-size:0.83rem;margin-top:0.35rem;">
                    {rec['created_at']} · Engine: {rec['analysis_mode']} · Score: {rec['manipulation_score']}/100
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )
        with st.expander(f"Inspect Details & Download Report #{rec['id']}"):
            st.markdown(f"**Input Preview:** `{rec['input_preview']}`")
            if rec["tactics"]:
                st.markdown("**Detected Tactics:** " + ", ".join(rec["tactics"]))
            if rec["highlighted_phrases"]:
                st.markdown("**Highlighted Phrases:** " + " | ".join(f"`{p}`" for p in rec["highlighted_phrases"]))

            b1, b2, b3 = st.columns(3)
            with b1:
                st.download_button(
                    "⬇️ Markdown Report",
                    data=format_report_markdown(rec),
                    file_name=f"scamshield_report_{rec['id']}.md",
                    mime="text/markdown",
                    key=f"hist_md_{rec['id']}",
                    width="stretch",
                )
            with b2:
                st.download_button(
                    "⬇️ JSON Report",
                    data=format_report_json(rec),
                    file_name=f"scamshield_report_{rec['id']}.json",
                    mime="application/json",
                    key=f"hist_json_{rec['id']}",
                    width="stretch",
                )
            with b3:
                if st.button("Delete Entry", icon=":material/delete:", key=f"hist_del_{rec['id']}", width="stretch"):
                    delete_analysis(rec["id"])
                    st.rerun()
