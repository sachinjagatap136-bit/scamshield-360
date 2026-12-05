"""Feature 7: 60-Second Safety Intervention (Signature Innovation)."""

from __future__ import annotations

import time
import streamlit as st

from src.config import OFFICIAL_RESOURCES
from src.db import list_trusted_contacts, save_intervention
from src.i18n import LANGUAGES, t
from src.views.components import navigate_to


def render(lang: str = "en", elderly_mode: bool = False) -> None:
    st.header("60-Second Safety Intervention", icon=":material/timer:", anchor=False)
    st.markdown(
        "**From Panic to Protection in Five Guided Stages.** "
        "When a scammer tries to rush you, this interactive 60-second guided intervention slows down the moment so you regain control."
    )
    st.caption(
        "Transparency Note: This is a 60-second guided pause and decision-support flow to break panic — "
        "not a guarantee that every fraud case can be resolved within 60 seconds."
    )

    sel_lang = st.radio(
        "Intervention Language",
        options=list(LANGUAGES.keys()),
        format_func=lambda k: LANGUAGES[k],
        index=list(LANGUAGES.keys()).index(lang if lang in LANGUAGES else "en"),
        horizontal=True,
    )

    if "intervention_step" not in st.session_state:
        st.session_state["intervention_step"] = 1
    if "intervention_completed_steps" not in st.session_state:
        st.session_state["intervention_completed_steps"] = []
    if "intervention_started_at" not in st.session_state:
        st.session_state["intervention_started_at"] = None

    ctx = st.session_state.get("intervention_context") or {}
    if ctx:
        st.info(
            f"**Active Context:** {ctx.get('scenario_title', 'Suspicious Call/Message')} | "
            f"Risk: **{ctx.get('risk_level', 'Elevated')}** | "
            f"Tactics: {', '.join(ctx.get('tactics', [])) or 'Urgency / Fear'}"
        )

    # 60-second guided pause clock
    col_timer1, col_timer2 = st.columns([1.25, 2])
    with col_timer1:
        if st.button("Start / Reset 60s Timer", icon=":material/play_arrow:", width="stretch"):
            st.session_state["intervention_started_at"] = time.time()
            st.session_state["intervention_step"] = 1
            st.session_state["intervention_completed_steps"] = []
    with col_timer2:
        started = st.session_state.get("intervention_started_at")
        if started:
            elapsed = int(time.time() - started)
            remaining = max(0, 60 - elapsed)
            st.progress(min(1.0, elapsed / 60.0), text=f"Guided Pause Timer: {elapsed}s elapsed · {remaining}s remaining (Step {st.session_state['intervention_step']} of 5)")
        else:
            st.progress((st.session_state["intervention_step"] - 1) / 5.0, text=f"Stage {st.session_state['intervention_step']} of 5")

    # 5-stage attractive progress pills
    step_labels = [
        ("1. STOP", 1),
        ("2. UNDERSTAND", 2),
        ("3. VERIFY", 3),
        ("4. CONTACT", 4),
        ("5. PROTECT", 5),
    ]
    pill_cols = st.columns(5)
    cur = st.session_state["intervention_step"]
    done_steps = set(st.session_state["intervention_completed_steps"])
    for col, (lbl, idx) in zip(pill_cols, step_labels):
        with col:
            if idx in done_steps:
                cls = "ss-step-pill ss-step-pill-done"
                icon = "✅"
            elif idx == cur:
                cls = "ss-step-pill ss-step-pill-active"
                icon = "🟡"
            else:
                cls = "ss-step-pill"
                icon = "⚪"
            st.markdown(f'<div class="{cls}">{icon} {lbl}</div>', unsafe_allow_html=True)

    st.markdown("")

    # Render active step card
    if cur == 1:
        st.markdown(
            f"""
            <div class="ss-card-gold">
                <h3 style="color:#67E8F9;margin-top:0;">{t('step_1_title', sel_lang)}</h3>
                <p style="font-size:1.1rem;line-height:1.7;">{t('step_1_body', sel_lang)}</p>
                <ul>
                    <li>Put your phone down or mute the call for 10 seconds.</li>
                    <li>Do NOT open any UPI, banking, or remote-access app right now.</li>
                    <li>Remember: <strong>Digital Arrest is NOT real in India.</strong></li>
                </ul>
            </div>
            """,
            unsafe_allow_html=True,
        )
        if st.button("I Have Paused — Continue to Step 2 (UNDERSTAND)", icon=":material/arrow_forward:", type="primary", width="stretch"):
            st.session_state["intervention_completed_steps"] = sorted(done_steps | {1})
            st.session_state["intervention_step"] = 2
            st.rerun()

    elif cur == 2:
        tactics_list = ctx.get("tactics") or [
            "Fear Creation (threats of arrest, frozen bank account, or legal trouble)",
            "Artificial Urgency ('pay in 10 minutes' / 'do not disconnect')",
            "Secrecy & Isolation ('do not tell family or friends')",
            "Authority Impersonation (fake Police, CBI, Customs, or RBI)",
        ]
        st.markdown(
            f"""
            <div class="ss-card-gold">
                <h3 style="color:#67E8F9;margin-top:0;">{t('step_2_title', sel_lang)}</h3>
                <p style="font-size:1.08rem;line-height:1.7;">{t('step_2_body', sel_lang)}</p>
            </div>
            """,
            unsafe_allow_html=True,
        )
        for tac in tactics_list:
            st.markdown(f"- ⚠️ **{tac}**")
        c_back, c_next = st.columns(2)
        with c_back:
            if st.button("Back to Step 1", icon=":material/arrow_back:", width="stretch"):
                st.session_state["intervention_step"] = 1
                st.rerun()
        with c_next:
            if st.button("I Understand the Manipulation — Step 3 (VERIFY)", icon=":material/arrow_forward:", type="primary", width="stretch"):
                st.session_state["intervention_completed_steps"] = sorted(done_steps | {1, 2})
                st.session_state["intervention_step"] = 3
                st.rerun()

    elif cur == 3:
        st.markdown(
            f"""
            <div class="ss-card-gold">
                <h3 style="color:#67E8F9;margin-top:0;">{t('step_3_title', sel_lang)}</h3>
                <p style="font-size:1.08rem;line-height:1.7;">{t('step_3_body', sel_lang)}</p>
            </div>
            """,
            unsafe_allow_html=True,
        )
        v1 = st.checkbox("I disconnected or stepped away from the suspicious caller's channel.")
        v2 = st.checkbox("I know how to verify independently (official bank card number / saved family number / local police station).")
        c_back, c_next = st.columns(2)
        with c_back:
            if st.button("Back to Step 2", icon=":material/arrow_back:", width="stretch"):
                st.session_state["intervention_step"] = 2
                st.rerun()
        with c_next:
            if st.button("Proceed to Step 4 (CONTACT)", icon=":material/arrow_forward:", type="primary", width="stretch"):
                st.session_state["intervention_completed_steps"] = sorted(done_steps | {1, 2, 3})
                st.session_state["intervention_step"] = 4
                st.rerun()

    elif cur == 4:
        st.markdown(
            f"""
            <div class="ss-card-gold">
                <h3 style="color:#67E8F9;margin-top:0;">{t('step_4_title', sel_lang)}</h3>
                <p style="font-size:1.08rem;line-height:1.7;">{t('step_4_body', sel_lang)}</p>
            </div>
            """,
            unsafe_allow_html=True,
        )
        contacts = list_trusted_contacts()
        selected_name = ""
        if contacts:
            options = [f"{c['name']} ({c['relationship']}) — {c['phone']}" for c in contacts]
            chosen = st.selectbox("Choose Trusted Contact to Alert", options)
            selected_name = chosen.split(" (")[0]
            st.info(
                "Call this person now or review this message before sending manually "
                "(ScamShield never contacts anyone without your approval):"
            )
            st.code(
                f"Hi {selected_name}, I received a high-pressure suspicious call/message and paused using ScamShield 360. Please call me back now.",
                language=None,
            )
        else:
            st.warning("No Trusted Contacts configured yet — call any close family member or friend right now, or add one in Settings.")

        c_back, c_next = st.columns(2)
        with c_back:
            if st.button("Back to Step 3", icon=":material/arrow_back:", width="stretch"):
                st.session_state["intervention_step"] = 3
                st.rerun()
        with c_next:
            if st.button("Proceed to Step 5 (PROTECT)", icon=":material/arrow_forward:", type="primary", width="stretch"):
                st.session_state["intervention_trusted_name"] = selected_name
                st.session_state["intervention_completed_steps"] = sorted(done_steps | {1, 2, 3, 4})
                st.session_state["intervention_step"] = 5
                st.rerun()

    elif cur == 5:
        st.markdown(
            f"""
            <div class="ss-card-gold">
                <h3 style="color:#67E8F9;margin-top:0;">{t('step_5_title', sel_lang)}</h3>
                <p style="font-size:1.08rem;line-height:1.7;">{t('step_5_body', sel_lang)}</p>
                <ul>
                    <li><strong>National Cybercrime Helpline:</strong> <code>{OFFICIAL_RESOURCES['helpline']}</code></li>
                    <li><strong>Official Portal:</strong> {OFFICIAL_RESOURCES['portal_url']}</li>
                    <li><strong>Fraud Call/SMS Reporting (Chakshu):</strong> {OFFICIAL_RESOURCES['chakshu_url']}</li>
                </ul>
            </div>
            """,
            unsafe_allow_html=True,
        )
        notes = st.text_input("Optional safety outcome note:", placeholder="e.g., Hung up on fake police caller and called father.")
        c_back, c_done = st.columns(2)
        with c_back:
            if st.button("Back to Step 4", icon=":material/arrow_back:", width="stretch"):
                st.session_state["intervention_step"] = 4
                st.rerun()
        with c_done:
            if st.button("Complete Safety Intervention", icon=":material/check_circle:", type="primary", width="stretch"):
                st.session_state["intervention_completed_steps"] = [1, 2, 3, 4, 5]
                iid = save_intervention(
                    scenario_title=ctx.get("scenario_title", "60-Second Safety Intervention"),
                    completed_steps=[1, 2, 3, 4, 5],
                    status="completed",
                    trusted_contact_name=st.session_state.get("intervention_trusted_name", ""),
                    notes=notes,
                )
                st.success(
                    f"Safety Intervention #{iid} completed and recorded! You stayed in control and protected yourself."
                )

    st.markdown("---")
    b1, b2 = st.columns(2)
    with b1:
        if st.button("Save Evidence in Evidence Locker", icon=":material/folder_managed:", width="stretch"):
            navigate_to("evidence_locker")
    with b2:
        if st.button("Need Post-Fraud Rescue Help?", icon=":material/support_agent:", width="stretch"):
            navigate_to("cybercrime_rescue")
