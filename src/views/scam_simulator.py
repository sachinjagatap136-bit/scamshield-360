"""Additional Feature: Scam Awareness Simulator view."""

from __future__ import annotations

import streamlit as st

from src.db import get_simulator_stats, save_simulator_attempt
from src.demo_assets import SIMULATOR_SCENARIOS


def render(lang: str = "en", elderly_mode: bool = False) -> None:
    st.header("Scam Awareness Simulator", icon=":material/radar:", anchor=False)
    st.markdown(
        "Practice responding safely to **realistic fictional Indian scam scenarios** before facing pressure in real life."
    )

    sim_stats = get_simulator_stats()
    m1, m2, m3 = st.columns(3)
    m1.metric("Scenarios Attempted", sim_stats["attempts"])
    m2.metric("Safe Decisions Made", sim_stats["safe_choices"])
    m3.metric("Safety Readiness Score", f"{sim_stats['total_points']} pts")

    st.markdown("---")
    for scenario in SIMULATOR_SCENARIOS:
        with st.expander(f"🎭 {scenario['title']} — ({scenario['category']})", expanded=True):
            st.markdown(
                f"""
                <div class="ss-card">
                    <p style="margin:0;line-height:1.65;color:#F8FAFC;">{scenario['story']}</p>
                </div>
                """,
                unsafe_allow_html=True,
            )
            labels = [opt["label"] for opt in scenario["options"]]
            choice = st.radio(
                "How would you respond?",
                options=labels,
                key=f"sim_radio_{scenario['id']}",
            )
            if st.button("Check My Decision", key=f"sim_btn_{scenario['id']}", type="primary"):
                selected_opt = next(o for o in scenario["options"] if o["label"] == choice)
                is_safe = bool(selected_opt["is_safe"])
                pts = 25 if is_safe else 0
                save_simulator_attempt(
                    scenario_id=scenario["id"],
                    scenario_title=scenario["title"],
                    user_choice=choice,
                    was_safe=is_safe,
                    points=pts,
                )
                if is_safe:
                    st.success(f"✅ {selected_opt['feedback']} (+25 pts)")
                else:
                    st.error(f"⚠️ {selected_opt['feedback']} (0 pts — Review and try the safer response!)")
