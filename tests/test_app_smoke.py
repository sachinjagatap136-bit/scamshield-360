"""End-to-end integration tests for ScamShield 360 modules & hackathon demo flow."""

from __future__ import annotations

from pathlib import Path
import pytest

from src import ai_engine, db, demo_assets, i18n, reports
from src.config import NAV_ITEMS


@pytest.fixture(autouse=True)
def _isolated_db(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    test_db = tmp_path / "e2e.db"
    test_ev = tmp_path / "evidence"
    monkeypatch.setattr(db, "DB_PATH", test_db)
    monkeypatch.setattr(db, "EVIDENCE_DIR", test_ev)
    db.init_db(test_db)


def test_all_12_views_and_i18n_complete() -> None:
    import app  # noqa: F401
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

    assert len(NAV_ITEMS) == 12
    for module in [
        home,
        panic_detector,
        digital_arrest,
        voice_verification,
        conversation_decoder,
        before_you_pay,
        cybercrime_rescue,
        safety_intervention,
        scam_simulator,
        evidence_locker,
        analysis_history,
        settings,
    ]:
        assert callable(module.render)

    for lang in ("en", "hi", "kn"):
        assert i18n.t("digital_arrest_banner", lang)
        assert i18n.t("step_1_title", lang)
        assert i18n.t("step_5_title", lang)


def test_hackathon_student_fake_police_demo_flow(monkeypatch: pytest.MonkeyPatch) -> None:
    """Simulate the full student fake-police Digital Arrest walkthrough end-to-end."""
    # Force deterministic offline fallback for test reproducibility without external network
    monkeypatch.delenv("GEMINI_API_KEY", raising=False)
    monkeypatch.delenv("GOOGLE_API_KEY", raising=False)

    # Step 1-2: Digital Arrest Escape activated
    db.add_trusted_contact(
        name="Raghav (Father)",
        relationship="Father",
        phone="+91-9800000001",
        verification_question="What was our family dog's name?",
        is_primary=True,
    )
    assert len(db.list_trusted_contacts()) == 1

    # Step 3: Demo screenshot created & preserved in Evidence Locker
    png_bytes = demo_assets.generate_demo_scam_screenshot()
    ev_id = db.save_evidence(
        title="Fake Police WhatsApp Threat",
        category="screenshot",
        platform="WhatsApp",
        file_bytes=png_bytes,
        original_filename="fake_police.png",
        mime_type="image/png",
    )
    assert ev_id > 0

    # Honest Vision unavailable fallback check when no API key
    vision_res = ai_engine.analyze_screenshot_with_ai(png_bytes, api_key_override="")
    assert vision_res["analysis_mode"] == "unavailable"
    assert "extracted_text" in vision_res

    # Step 4-5: Panic Pattern Detector analyzes the scam message
    sample_msg = demo_assets.SAMPLE_MESSAGES["Fake Police Digital Arrest (Hackathon Demo)"]
    res = ai_engine.analyze_text_with_ai(sample_msg, api_key_override="")
    assert res["is_digital_arrest_signal"] is True
    assert res["risk_level"] == "Critical"
    assert res["manipulation_score"] >= 70

    aid = db.save_analysis(
        feature_type="panic_detector",
        input_preview=sample_msg,
        risk_level=res["risk_level"],
        manipulation_score=res["manipulation_score"],
        tactics=res["tactics"],
        highlighted_phrases=res["highlighted_phrases"],
        summary=res["summary"],
        report=res,
        analysis_mode=res["analysis_mode"],
    )
    saved_list = db.list_analyses()
    assert len(saved_list) == 1
    md_report = reports.format_report_markdown(saved_list[0])
    assert "1930" in md_report
    assert "https://cybercrime.gov.in/" in md_report

    # Step 6-8: 60-Second Safety Intervention completed
    iid = db.save_intervention(
        scenario_title="Fake Police Digital Arrest",
        completed_steps=[1, 2, 3, 4, 5],
        status="completed",
        trusted_contact_name="Raghav (Father)",
    )
    assert iid > 0

    stats = db.get_dashboard_stats()
    assert stats["messages_analysed"] == 1
    assert stats["suspicious_patterns_detected"] == len(res["tactics"])
    assert stats["safety_interventions_completed"] == 1
    assert stats["reports_saved"] == 1
    assert stats["evidence_items"] == 1
    assert stats["trusted_contacts"] == 1
