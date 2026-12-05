"""Comprehensive unit & integration tests for ScamShield 360."""

from __future__ import annotations

from pathlib import Path
import pytest

from src import ai_engine, db, demo_assets, reports
from src.views.before_you_pay import evaluate_payment_checkpoint


def test_db_init_and_real_stats(tmp_path: Path) -> None:
    db_file = tmp_path / "test_scamshield.db"
    db.init_db(db_file)

    stats0 = db.get_dashboard_stats(db_file)
    assert stats0["messages_analysed"] == 0
    assert stats0["suspicious_patterns_detected"] == 0
    assert stats0["safety_interventions_completed"] == 0
    assert stats0["reports_saved"] == 0

    aid = db.save_analysis(
        feature_type="panic_detector",
        input_preview="Your account will be blocked in 10 minutes. Do not tell anyone.",
        risk_level="Critical",
        manipulation_score=85,
        tactics=["Fear Creation", "Artificial Urgency", "Secrecy Demand"],
        highlighted_phrases=["blocked in 10 minutes", "Do not tell anyone"],
        summary="High-pressure indicators detected.",
        report={"summary": "High-pressure indicators detected."},
        analysis_mode="fallback_heuristic",
        db_path=db_file,
    )
    assert aid > 0

    db.save_intervention(
        scenario_title="Fake Police Call",
        completed_steps=[1, 2, 3, 4, 5],
        status="completed",
        db_path=db_file,
    )

    stats1 = db.get_dashboard_stats(db_file)
    assert stats1["messages_analysed"] == 1
    assert stats1["suspicious_patterns_detected"] == 3
    assert stats1["safety_interventions_completed"] == 1
    assert stats1["reports_saved"] == 1


def test_evidence_locker_save_and_permanent_delete(tmp_path: Path) -> None:
    db_file = tmp_path / "test_ev.db"
    ev_dir = tmp_path / "evidence"
    db.init_db(db_file)

    png_bytes = demo_assets.generate_demo_scam_screenshot()
    ev_id = db.save_evidence(
        title="Fake Police Screenshot",
        category="screenshot",
        platform="WhatsApp",
        transaction_id="UTR123456",
        amount_inr="45000",
        notes="Test record",
        file_bytes=png_bytes,
        original_filename="chat.png",
        mime_type="image/png",
        evidence_dir=ev_dir,
        db_path=db_file,
    )
    items = db.list_evidence(db_file)
    assert len(items) == 1
    saved_path = Path(items[0]["file_path"])
    assert saved_path.exists()
    assert len(items[0]["sha256_hash"]) == 64

    deleted = db.delete_evidence(ev_id, db_path=db_file)
    assert deleted is True
    assert not saved_path.exists()
    assert db.list_evidence(db_file) == []


def test_heuristic_detector_and_sensitive_redaction() -> None:
    sample = (
        "Your account will be blocked in 10 minutes. Do not tell anyone. "
        "My OTP is 482910 and Digital Arrest warrant is active."
    )
    sanitized, redacted = ai_engine.sanitize_sensitive_inputs(sample)
    assert redacted is True
    assert "482910" not in sanitized
    assert "[REDACTED_SECRET_CODE]" in sanitized

    res = ai_engine.analyze_text_heuristic(sanitized)
    assert res["analysis_mode"] == "fallback_heuristic"
    assert res["risk_level"] in ("High", "Critical")
    assert res["manipulation_score"] >= 45
    assert res["is_digital_arrest_signal"] is True
    assert any("Secrecy" in t for t in res["tactics"])
    assert any("Urgency" in t for t in res["tactics"])


def test_before_you_pay_checkpoint() -> None:
    high_risk = evaluate_payment_checkpoint(
        know_personally="No",
        under_pressure="Yes",
        threatening_arrest_or_block="Yes",
        asked_for_secrecy="Yes",
        independently_verified="No",
        amount_inr=45000,
        reason="RBI verification",
    )
    assert high_risk["risk_level"] == "Critical"
    assert high_risk["manipulation_score"] >= 70
    assert high_risk["is_digital_arrest_signal"] is True

    low_risk = evaluate_payment_checkpoint(
        know_personally="Yes",
        under_pressure="No",
        threatening_arrest_or_block="No",
        asked_for_secrecy="No",
        independently_verified="Yes",
        amount_inr=500,
        reason="Dinner split",
    )
    assert low_risk["risk_level"] == "Low"
    assert low_risk["manipulation_score"] == 0


def test_report_highlighting_and_demo_assets() -> None:
    html_out = reports.highlight_phrases_html(
        "Alert <script>alert(1)</script>: blocked in 10 minutes",
        ["blocked in 10 minutes"],
    )
    assert "<script>" not in html_out
    assert "&lt;script&gt;" in html_out
    assert "<mark" in html_out

    wav = demo_assets.generate_demo_wav_alert()
    assert wav[:4] == b"RIFF"
    png = demo_assets.generate_demo_scam_screenshot()
    assert png[:4] == b"\x89PNG"
