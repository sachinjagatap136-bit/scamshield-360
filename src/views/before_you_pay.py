"""Feature 5: Before You Pay – Financial Safety Checkpoint view."""

from __future__ import annotations

import streamlit as st

from src.config import OFFICIAL_RESOURCES
from src.db import save_analysis
from src.views.components import navigate_to, render_analysis_report_panel


def evaluate_payment_checkpoint(
    know_personally: str,
    under_pressure: str,
    threatening_arrest_or_block: str,
    asked_for_secrecy: str,
    independently_verified: str,
    amount_inr: float,
    reason: str,
) -> dict:
    """Compute transparent risk score and safe payment guidance from checkpoint answers."""
    score = 0
    tactics: list[str] = []
    suspicious_indicators: list[str] = []

    if know_personally == "No":
        score += 20
        suspicious_indicators.append("Receiver is not personally known to you.")
    elif know_personally == "Unsure / Claimed to be relative or official":
        score += 22
        tactics.append("Unverified Identity Claim")
        suspicious_indicators.append("Receiver's identity has not been confirmed directly.")

    if under_pressure == "Yes":
        score += 25
        tactics.append("Artificial Urgency & Time Pressure")
        suspicious_indicators.append("Someone is pressuring you to pay immediately.")

    if threatening_arrest_or_block == "Yes":
        score += 30
        tactics.append("Fear Creation / Arrest or Account-Block Threat")
        suspicious_indicators.append("Threats of arrest, legal action, or account freezing are being used.")

    if asked_for_secrecy == "Yes":
        score += 25
        tactics.append("Secrecy & Isolation Demand")
        suspicious_indicators.append("You were told to keep the payment secret from family or bank staff.")

    if independently_verified == "No":
        score += 15
        tactics.append("Unverified Payment Request")
        suspicious_indicators.append("Request has not been verified through an independent official number or direct callback.")

    score = min(100, score)
    if score >= 70:
        risk_level = "Critical"
        summary = (
            f"STOP — High-risk manipulation indicators detected for this ₹{amount_inr:,.0f} transfer request. "
            "Do NOT authorize this payment until you verify independently with family or official channels."
        )
    elif score >= 40:
        risk_level = "High"
        summary = (
            f"HOLD ON — Multiple warning signs present for this ₹{amount_inr:,.0f} payment. "
            "Pause and verify the receiver independently before sending any money."
        )
    elif score >= 20:
        risk_level = "Medium"
        summary = (
            f"CAUTION — Some verification gaps remain for this ₹{amount_inr:,.0f} request. "
            "Double-check the receiver name and purpose before proceeding."
        )
    else:
        risk_level = "Low"
        summary = (
            "No overt coercion or secrecy indicators reported, though you should still confirm the payee name "
            "on your UPI/bank screen before entering your PIN."
        )

    is_da = threatening_arrest_or_block == "Yes"
    why = (
        "Fraudsters rely on getting you to authorize a UPI/bank transfer while frightened or rushed, "
        "because bank transfers and UPI payments are difficult to reverse once completed."
    )

    verification_steps = [
        "Close the current call/chat and wait at least 5 minutes before opening any payment app.",
        "If the caller claims to be a relative, call their saved phone number directly and ask an agreed Family Safety Question.",
        "If the caller claims to be Police, CBI, Customs, or RBI: STOP — Indian authorities never ask for verification money.",
        "Check the verified banking name displayed before entering any PIN; never share an OTP or enter a UPI PIN to 'receive' money.",
    ]

    return {
        "risk_level": risk_level,
        "manipulation_score": score,
        "tactics": tactics,
        "highlighted_phrases": suspicious_indicators,
        "why_scammers_use_this": why,
        "summary": summary,
        "indicators_vs_facts": {
            "suspicious_indicators": suspicious_indicators or ["No high-pressure cues selected."],
            "verified_facts": [
                "You never need to enter your UPI PIN or share an OTP to RECEIVE money.",
                "Legitimate government or bank processes never require secret transfers to 'clear' your name.",
                "ScamShield 360 cannot block or intercept UPI payments — you remain in control of authorizing or cancelling any transfer.",
            ],
        },
        "safe_next_steps": verification_steps,
        "is_digital_arrest_signal": is_da,
        "analysis_mode": "checkpoint_rules",
        "reason": reason,
        "amount_inr": amount_inr,
    }


def render(lang: str = "en", elderly_mode: bool = False) -> None:
    st.header("Before You Pay – Financial Safety Checkpoint", icon=":material/payments:", anchor=False)
    st.info(
        "**Important Transparency Notice:** ScamShield 360 does **not** block, intercept, or access your UPI/bank apps. "
        "This module gives you an objective 30-second risk checkpoint before *you* decide whether to pay."
    )

    with st.form("before_you_pay_form"):
        col1, col2 = st.columns(2)
        with col1:
            amount_inr = st.number_input("Requested Amount (INR ₹)", min_value=0.0, value=10000.0, step=500.0)
        with col2:
            reason = st.text_input(
                "Stated Reason for Payment (optional)",
                placeholder="e.g., 'RBI verification', 'friend accident', 'KYC fee', 'courier customs'",
            )

        q1 = st.radio(
            "1. Do you personally know the receiver?",
            ["Yes", "No", "Unsure / Claimed to be relative or official"],
            horizontal=True,
        )
        q2 = st.radio("2. Is someone pressuring you to pay right now / urgently?", ["No", "Yes"], horizontal=True)
        q3 = st.radio("3. Are they threatening arrest, legal action, or account closure?", ["No", "Yes"], horizontal=True)
        q4 = st.radio("4. Are they asking you to keep the payment secret from family or bank staff?", ["No", "Yes"], horizontal=True)
        q5 = st.radio("5. Have you independently verified the request via an official number or known family contact?", ["Yes", "No"], horizontal=True)

        submitted = st.form_submit_button("Run Financial Safety Check", icon=":material/shield:", type="primary", width="stretch")

    if submitted:
        res = evaluate_payment_checkpoint(q1, q2, q3, q4, q5, amount_inr, reason)
        res["feature_type"] = "before_you_pay"
        aid = save_analysis(
            feature_type="before_you_pay",
            input_preview=f"₹{amount_inr:,.0f} | Reason: {reason or 'Not specified'} | Pressure:{q2} Threat:{q3} Secret:{q4}",
            risk_level=res["risk_level"],
            manipulation_score=res["manipulation_score"],
            tactics=res["tactics"],
            highlighted_phrases=res["highlighted_phrases"],
            summary=res["summary"],
            report=res,
            analysis_mode="checkpoint_rules",
            language=lang,
        )
        st.session_state["byp_result"] = res
        st.session_state["byp_result_id"] = aid

    if st.session_state.get("byp_result"):
        st.markdown("---")
        render_analysis_report_panel(
            st.session_state["byp_result"],
            analysis_id=st.session_state.get("byp_result_id"),
        )

        st.markdown("#### Safe Payment Pre-Flight Checklist")
        st.checkbox("I paused for at least 2 minutes and stepped away from any urgent call.")
        st.checkbox("I verified the recipient independently on a known official or family number.")
        st.checkbox("I am NOT sharing any OTP, PIN, or screen-sharing access.")
        st.checkbox("I understand ScamShield 360 cannot intercept UPI — I am choosing safely myself.")

        if st.session_state["byp_result"]["risk_level"] in ("High", "Critical"):
            st.error(
                f"If someone is coercing you to pay right now, hang up and report on Helpline **{OFFICIAL_RESOURCES['helpline']}**."
            )
            if st.button("Open Digital Arrest Escape Mode", icon=":material/emergency:", width="stretch"):
                navigate_to("digital_arrest")
