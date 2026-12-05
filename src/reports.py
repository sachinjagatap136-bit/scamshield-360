"""Report generation and safe HTML highlighting helpers."""

from __future__ import annotations

import html
import json
import re
from typing import Any


def highlight_phrases_html(text: str, phrases: list[str]) -> str:
    """Escape text safely and highlight suspicious phrases in gold/red pills."""
    if not text:
        return ""
    escaped = html.escape(text)
    cleaned_phrases = sorted(
        {p.strip() for p in phrases if p and len(p.strip()) >= 3},
        key=len,
        reverse=True,
    )
    for phrase in cleaned_phrases:
        esc_phrase = html.escape(phrase)
        pattern = re.compile(re.escape(esc_phrase), re.IGNORECASE)
        escaped = pattern.sub(
            lambda m: (
                '<mark style="background: rgba(6, 182, 212, 0.22); '
                'color: #67E8F9; border: 1px solid #22D3EE; '
                'padding: 1px 6px; border-radius: 5px; font-weight: 600;">'
                f"{m.group(0)}</mark>"
            ),
            escaped,
        )
    return escaped.replace("\n", "<br>")


def format_report_markdown(analysis: dict[str, Any]) -> str:
    """Create a structured Markdown report suitable for download or sharing."""
    report = analysis.get("report") or {}
    tactics = analysis.get("tactics") or []
    phrases = analysis.get("highlighted_phrases") or []
    next_steps = report.get("safe_next_steps") or []
    indicators = report.get("indicators_vs_facts") or {}

    lines = [
        "# SCAMSHIELD 360 — Manipulation & Safety Analysis Report",
        "",
        f"- **Report ID:** #{analysis.get('id', 'N/A')}",
        f"- **Timestamp:** {analysis.get('created_at', 'N/A')}",
        f"- **Module:** {analysis.get('feature_type', 'N/A')}",
        f"- **Analysis Engine:** {analysis.get('analysis_mode', 'N/A')}",
        f"- **Assessed Risk Level:** {analysis.get('risk_level', 'Unknown')}",
        f"- **Manipulation Pressure Score:** {analysis.get('manipulation_score', 0)} / 100",
        "",
        "## Summary",
        analysis.get("summary", "No summary recorded."),
        "",
    ]

    if tactics:
        lines.append("## Psychological Manipulation Indicators Detected")
        for item in tactics:
            lines.append(f"- {item}")
        lines.append("")

    if phrases:
        lines.append("## Highlighted Suspicious Phrases")
        for p in phrases:
            lines.append(f'- `"{p}"`')
        lines.append("")

    if report.get("why_scammers_use_this"):
        lines.append("## Why Scammers Use These Tactics")
        lines.append(str(report["why_scammers_use_this"]))
        lines.append("")

    if indicators:
        lines.append("## Suspicious Indicators vs Verified Facts")
        if indicators.get("suspicious_indicators"):
            lines.append("**Suspicious Indicators (Unverified Claims / Red Flags):**")
            for s in indicators["suspicious_indicators"]:
                lines.append(f"- {s}")
        if indicators.get("verified_facts"):
            lines.append("**Verified Facts & Ground Reality:**")
            for f in indicators["verified_facts"]:
                lines.append(f"- {f}")
        lines.append("")

    if next_steps:
        lines.append("## Recommended Safe Next Actions")
        for idx, step in enumerate(next_steps, 1):
            lines.append(f"{idx}. {step}")
        lines.append("")

    lines.extend(
        [
            "## Official India Cybercrime Resources",
            "- **National Cybercrime Helpline:** `1930`",
            "- **Official Reporting Portal:** https://cybercrime.gov.in/",
            "",
            "> **Responsible AI Notice:** ScamShield 360 highlights manipulation indicators and risk signals to help you pause and verify independently. It does not make legal determinations or accuse individuals of crimes.",
        ]
    )
    return "\n".join(lines)


def format_report_json(analysis: dict[str, Any]) -> str:
    return json.dumps(analysis, indent=2, ensure_ascii=False)
