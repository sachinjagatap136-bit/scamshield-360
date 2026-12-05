"""Premium Dark Navy + Blue & Cyan Glassmorphism Theme & Animations for ScamShield 360."""

from __future__ import annotations

import streamlit as st


def inject_theme_css(elderly_mode: bool = False) -> None:
    """Inject modern cybersecurity glassmorphism styling, animations, and Elderly Mode scaling."""
    base_font = "18px" if elderly_mode else "15px"
    heading_scale = "1.18" if elderly_mode else "1.0"
    btn_padding = "0.9rem 1.3rem" if elderly_mode else "0.6rem 1.05rem"
    btn_font = "1.08rem" if elderly_mode else "0.94rem"

    st.html(
        f"""
        <style>
        @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&family=Space+Grotesk:wght@600;700&display=swap');

        :root {{
            --ss-bg-deep: #030816;
            --ss-glass-bg: rgba(10, 22, 48, 0.66);
            --ss-glass-bg-strong: rgba(13, 30, 64, 0.84);
            --ss-cyan: #22D3EE;
            --ss-cyan-soft: #67E8F9;
            --ss-blue: #3B82F6;
            --ss-border: rgba(56, 189, 248, 0.24);
            --ss-border-glow: rgba(34, 211, 238, 0.65);
            --ss-text: #F8FAFC;
        }}

        /* Animated Cybersecurity Background without altering .stApp positioning/layout */
        .stApp {{
            font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif;
            font-size: {base_font};
            color: var(--ss-text);
            background-color: #030816;
            background-image:
                radial-gradient(ellipse 70% 45% at 88% 8%, rgba(6, 182, 212, 0.18), transparent 60%),
                radial-gradient(ellipse 60% 45% at 12% 18%, rgba(37, 99, 235, 0.20), transparent 62%),
                radial-gradient(ellipse 65% 50% at 50% 95%, rgba(14, 165, 233, 0.13), transparent 65%),
                linear-gradient(rgba(56, 189, 248, 0.03) 1px, transparent 1px),
                linear-gradient(90deg, rgba(56, 189, 248, 0.03) 1px, transparent 1px),
                linear-gradient(180deg, #030816 0%, #061026 52%, #030712 100%);
            background-size: 140% 140%, 140% 140%, 120% 120%, 48px 48px, 48px 48px, 100% 100%;
            animation: ssAuroraBg 18s ease-in-out infinite alternate;
        }}

        @keyframes ssAuroraBg {{
            0% {{ background-position: 0% 0%, 100% 0%, 50% 100%, 0 0, 0 0, 0 0; }}
            100% {{ background-position: 100% 25%, 0% 35%, 50% 80%, 0 0, 0 0, 0 0; }}
        }}

        h1, h2, h3, .ss-hero-title, .ss-metric-val {{
            font-family: 'Space Grotesk', 'Inter', sans-serif;
        }}

        /* Smooth Blur-In + Fade-In Section Animations */
        @keyframes ssBlurFadeIn {{
            0% {{
                opacity: 0;
                filter: blur(8px);
                transform: translate3d(0, 12px, 0);
            }}
            100% {{
                opacity: 1;
                filter: blur(0);
                transform: translate3d(0, 0, 0);
            }}
        }}

        @keyframes ssSectionSlide {{
            0% {{ opacity: 0; transform: translate3d(0, 8px, 0); }}
            100% {{ opacity: 1; transform: translate3d(0, 0, 0); }}
        }}

        [data-testid="stMainBlockContainer"] {{
            animation: ssBlurFadeIn 0.45s cubic-bezier(0.22, 1, 0.36, 1) backwards;
        }}

        .ss-delay-1 {{ animation-delay: 0.06s; }}
        .ss-delay-2 {{ animation-delay: 0.12s; }}
        .ss-delay-3 {{ animation-delay: 0.18s; }}
        .ss-delay-4 {{ animation-delay: 0.24s; }}

        /* Modern Glass Sidebar */
        section[data-testid="stSidebar"] {{
            background: linear-gradient(180deg, rgba(4, 10, 28, 0.94) 0%, rgba(3, 8, 22, 0.98) 100%);
            backdrop-filter: blur(18px);
            -webkit-backdrop-filter: blur(18px);
            border-right: 1px solid rgba(56, 189, 248, 0.24);
            box-shadow: 6px 0 30px rgba(0, 0, 0, 0.42);
        }}

        .ss-sidebar-brand {{
            background: linear-gradient(145deg, rgba(14, 165, 233, 0.16), rgba(15, 23, 42, 0.78));
            border: 1px solid rgba(56, 189, 248, 0.36);
            border-radius: 14px;
            padding: 0.9rem 0.75rem;
            text-align: center;
            margin-bottom: 0.75rem;
            box-shadow: 0 8px 24px rgba(2, 132, 199, 0.18), inset 0 1px 0 rgba(255, 255, 255, 0.08);
        }}

        .ss-sidebar-title {{
            font-family: 'Space Grotesk', sans-serif;
            font-size: 1.28rem;
            font-weight: 700;
            letter-spacing: 0.06em;
            color: #67E8F9;
        }}

        .ss-sidebar-sub {{
            font-size: 0.75rem;
            color: #94A3B8;
            margin-top: 0.2rem;
        }}

        /* Hero Glass Panel */
        .ss-hero {{
            position: relative;
            overflow: hidden;
            background: linear-gradient(135deg, rgba(10, 24, 54, 0.82) 0%, rgba(12, 34, 74, 0.70) 55%, rgba(8, 47, 73, 0.62) 100%);
            backdrop-filter: blur(18px);
            -webkit-backdrop-filter: blur(18px);
            border: 1px solid rgba(56, 189, 248, 0.38);
            border-radius: 20px;
            padding: 2rem 2.2rem;
            box-shadow:
                0 22px 50px rgba(0, 0, 0, 0.50),
                0 0 40px rgba(6, 182, 212, 0.14),
                inset 0 1px 0 rgba(255, 255, 255, 0.10);
            margin-bottom: 1.35rem;
            animation: ssBlurFadeIn 0.55s cubic-bezier(0.22, 1, 0.36, 1) backwards;
        }}

        .ss-hero-pill {{
            display: inline-flex;
            align-items: center;
            gap: 0.45rem;
            padding: 0.28rem 0.85rem;
            border-radius: 999px;
            background: rgba(6, 182, 212, 0.16);
            border: 1px solid rgba(34, 211, 238, 0.45);
            color: #67E8F9;
            font-size: 0.76rem;
            font-weight: 700;
            letter-spacing: 0.08em;
            text-transform: uppercase;
            margin-bottom: 0.8rem;
        }}

        .ss-pulse-dot {{
            display: inline-block;
            width: 8px;
            height: 8px;
            border-radius: 50%;
            background: #22D3EE;
            box-shadow: 0 0 10px #22D3EE;
            animation: ssPulseGlow 2s ease-in-out infinite;
        }}

        @keyframes ssPulseGlow {{
            0%, 100% {{ transform: scale(1); opacity: 1; }}
            50% {{ transform: scale(1.35); opacity: 0.6; }}
        }}

        .ss-hero-title {{
            font-size: calc(clamp(1.85rem, 3.2vw, 2.7rem) * {heading_scale});
            font-weight: 700;
            letter-spacing: 0.03em;
            line-height: 1.15;
            color: #F8FAFC;
            text-shadow: 0 0 28px rgba(56, 189, 248, 0.28);
            margin: 0;
        }}

        /* Rotating Cyber Headline: DETECT · PREVENT · PROTECT · SECURE */
        .ss-hero-rotator-row {{
            display: flex;
            flex-wrap: wrap;
            align-items: center;
            gap: 0.55rem;
            margin-top: 0.65rem;
            font-family: 'Space Grotesk', sans-serif;
            font-size: calc(clamp(1.08rem, 1.9vw, 1.45rem) * {heading_scale});
            font-weight: 700;
            color: #E2E8F0;
        }}

        .ss-rotator-window {{
            display: inline-grid;
            place-items: center;
            min-width: 8ch;
            padding: 0.1rem 0.65rem;
            border-radius: 8px;
            overflow: hidden;
            background: rgba(6, 182, 212, 0.16);
            border: 1px solid rgba(34, 211, 238, 0.48);
            box-shadow: 0 0 18px rgba(6, 182, 212, 0.22);
        }}

        .ss-rotator-word {{
            grid-area: 1 / 1;
            text-align: center;
            line-height: 1.4em;
            color: #67E8F9;
            opacity: 0;
            animation: ssWordRotate 8s cubic-bezier(0.22, 1, 0.36, 1) infinite;
        }}

        .ss-rotator-word:nth-child(1) {{ animation-delay: 0s; }}
        .ss-rotator-word:nth-child(2) {{ animation-delay: 2s; }}
        .ss-rotator-word:nth-child(3) {{ animation-delay: 4s; }}
        .ss-rotator-word:nth-child(4) {{ animation-delay: 6s; }}

        @keyframes ssWordRotate {{
            0%   {{ opacity: 0; transform: translate3d(0, 60%, 0); filter: blur(4px); }}
            5%   {{ opacity: 1; transform: translate3d(0, 0, 0); filter: blur(0); }}
            22%  {{ opacity: 1; transform: translate3d(0, 0, 0); filter: blur(0); }}
            28%  {{ opacity: 0; transform: translate3d(0, -60%, 0); filter: blur(4px); }}
            100% {{ opacity: 0; transform: translate3d(0, -60%, 0); filter: blur(4px); }}
        }}

        .ss-hero-tagline {{
            font-size: calc(1.06rem * {heading_scale});
            font-weight: 600;
            color: #67E8F9;
            margin-top: 0.7rem;
            margin-bottom: 0.35rem;
        }}

        .ss-hero-sub {{
            color: #CBD5E1;
            font-size: 0.96rem;
            line-height: 1.55;
            margin: 0;
            max-width: 68ch;
        }}

        /* Glassmorphism Cards */
        .ss-card {{
            background: var(--ss-glass-bg);
            backdrop-filter: blur(16px);
            -webkit-backdrop-filter: blur(16px);
            border: 1px solid var(--ss-border);
            border-radius: 16px;
            padding: 1.15rem 1.25rem;
            margin-bottom: 0.8rem;
            box-shadow: 0 10px 28px rgba(2, 6, 23, 0.45), inset 0 1px 0 rgba(255, 255, 255, 0.06);
            transition: transform 0.24s cubic-bezier(0.22, 1, 0.36, 1), border-color 0.24s ease, box-shadow 0.24s ease, background 0.24s ease;
            animation: ssBlurFadeIn 0.55s cubic-bezier(0.22, 1, 0.36, 1) backwards;
        }}

        .ss-card:hover {{
            transform: translateY(-4px);
            background: var(--ss-glass-bg-strong);
            border-color: var(--ss-border-glow);
            box-shadow: 0 16px 38px rgba(6, 182, 212, 0.20), 0 0 22px rgba(59, 130, 246, 0.14);
        }}

        .ss-card-gold, .ss-card-accent {{
            background: linear-gradient(145deg, rgba(6, 182, 212, 0.14), rgba(10, 22, 48, 0.80));
            backdrop-filter: blur(16px);
            -webkit-backdrop-filter: blur(16px);
            border: 1px solid rgba(56, 189, 248, 0.40);
            border-radius: 16px;
            padding: 1.15rem 1.3rem;
            margin-bottom: 0.9rem;
            box-shadow: 0 10px 28px rgba(2, 6, 23, 0.45), inset 0 1px 0 rgba(103, 232, 249, 0.12);
            transition: transform 0.24s cubic-bezier(0.22, 1, 0.36, 1), border-color 0.24s ease, box-shadow 0.24s ease;
            animation: ssBlurFadeIn 0.55s cubic-bezier(0.22, 1, 0.36, 1) backwards;
        }}

        .ss-card-gold:hover, .ss-card-accent:hover {{
            transform: translateY(-3px);
            border-color: rgba(34, 211, 238, 0.72);
            box-shadow: 0 14px 34px rgba(6, 182, 212, 0.20);
        }}

        .ss-card-title {{
            font-family: 'Space Grotesk', sans-serif;
            font-weight: 700;
            font-size: 1.06rem;
            color: #67E8F9;
            margin-bottom: 0.35rem;
        }}

        .ss-card-desc {{
            color: #CBD5E1;
            font-size: 0.92rem;
            line-height: 1.5;
        }}

        /* Emergency Red Glass Box */
        .ss-emergency-box {{
            background: linear-gradient(135deg, rgba(127, 29, 29, 0.88), rgba(69, 10, 10, 0.94));
            backdrop-filter: blur(16px);
            -webkit-backdrop-filter: blur(16px);
            border: 2px solid rgba(248, 113, 113, 0.88);
            border-radius: 16px;
            padding: 1.35rem 1.55rem;
            margin: 0.8rem 0 1.2rem 0;
            box-shadow: 0 14px 36px rgba(239, 68, 68, 0.24), inset 0 1px 0 rgba(255, 255, 255, 0.10);
            animation: ssBlurFadeIn 0.5s cubic-bezier(0.22, 1, 0.36, 1) backwards;
        }}

        .ss-emergency-title {{
            color: #FEE2E2;
            font-size: calc(1.4rem * {heading_scale});
            font-weight: 800;
            margin: 0 0 0.5rem 0;
        }}

        /* Glass KPI Metric Tiles */
        .ss-metric {{
            background: linear-gradient(160deg, rgba(12, 27, 58, 0.78) 0%, rgba(7, 17, 40, 0.84) 100%);
            backdrop-filter: blur(16px);
            -webkit-backdrop-filter: blur(16px);
            border: 1px solid rgba(56, 189, 248, 0.30);
            border-radius: 16px;
            padding: 1rem 1.15rem;
            min-height: 138px;
            display: flex;
            flex-direction: column;
            justify-content: space-between;
            text-align: left;
            box-shadow: 0 10px 28px rgba(2, 6, 23, 0.45), inset 0 1px 0 rgba(255, 255, 255, 0.08);
            transition: transform 0.22s ease, border-color 0.22s ease, box-shadow 0.22s ease;
            animation: ssBlurFadeIn 0.55s cubic-bezier(0.22, 1, 0.36, 1) backwards;
        }}

        .ss-metric:hover {{
            transform: translateY(-3px);
            border-color: rgba(34, 211, 238, 0.70);
            box-shadow: 0 14px 34px rgba(6, 182, 212, 0.20);
        }}

        .ss-metric-val {{
            font-size: calc(2.05rem * {heading_scale});
            font-weight: 700;
            color: #67E8F9;
            line-height: 1.15;
        }}

        .ss-metric-lbl {{
            font-size: 0.78rem;
            color: #94A3B8;
            margin-top: 0.3rem;
            text-transform: uppercase;
            letter-spacing: 0.07em;
            font-weight: 600;
        }}

        /* Risk Badges */
        .ss-badge {{
            display: inline-block;
            padding: 0.26rem 0.8rem;
            border-radius: 999px;
            font-weight: 700;
            font-size: 0.82rem;
            letter-spacing: 0.05em;
        }}
        .ss-badge-critical {{ background: rgba(239, 68, 68, 0.22); color: #FCA5A5; border: 1px solid #EF4444; }}
        .ss-badge-high {{ background: rgba(249, 115, 22, 0.22); color: #FDBA74; border: 1px solid #F97316; }}
        .ss-badge-medium {{ background: rgba(245, 158, 11, 0.22); color: #FDE047; border: 1px solid #F59E0B; }}
        .ss-badge-low {{ background: rgba(34, 197, 94, 0.22); color: #86EFAC; border: 1px solid #22C55E; }}

        /* Buttons & Hover Glow */
        .stButton > button,
        .stDownloadButton > button,
        .stFormSubmitButton > button {{
            border-radius: 10px;
            font-weight: 600;
            padding: {btn_padding};
            font-size: {btn_font};
            border: 1px solid rgba(56, 189, 248, 0.32);
            background: rgba(12, 26, 56, 0.76);
            color: #F8FAFC;
            transition: transform 0.2s cubic-bezier(0.22, 1, 0.36, 1), box-shadow 0.2s ease, border-color 0.2s ease, background 0.2s ease;
        }}

        .stButton > button:hover,
        .stDownloadButton > button:hover,
        .stFormSubmitButton > button:hover {{
            transform: translateY(-2px);
            border-color: rgba(34, 211, 238, 0.78);
            box-shadow: 0 8px 24px rgba(6, 182, 212, 0.24);
            color: #FFFFFF;
        }}

        .stButton > button[kind="primary"],
        .stFormSubmitButton > button[kind="primary"] {{
            background: linear-gradient(135deg, #0284C7 0%, #0EA5E9 55%, #06B6D4 100%);
            color: #FFFFFF;
            border: 1px solid rgba(103, 232, 249, 0.45);
            box-shadow: 0 6px 20px rgba(2, 132, 199, 0.36);
        }}

        .stButton > button[kind="primary"]:hover,
        .stFormSubmitButton > button[kind="primary"]:hover {{
            background: linear-gradient(135deg, #0369A1 0%, #0284C7 50%, #0891B2 100%);
            box-shadow: 0 10px 28px rgba(6, 182, 212, 0.45);
            transform: translateY(-2px);
        }}

        /* Tabs & Expanders */
        div[data-baseweb="tab-panel"] {{
            animation: ssSectionSlide 0.32s cubic-bezier(0.22, 1, 0.36, 1) backwards;
        }}

        div[data-testid="stExpander"] {{
            background: rgba(10, 22, 48, 0.58);
            backdrop-filter: blur(12px);
            border: 1px solid rgba(56, 189, 248, 0.24);
            border-radius: 14px;
            transition: border-color 0.2s ease;
        }}
        div[data-testid="stExpander"]:hover {{
            border-color: rgba(34, 211, 238, 0.50);
        }}

        /* Highlight transcript box */
        .ss-transcript-box {{
            background: rgba(6, 15, 36, 0.90);
            backdrop-filter: blur(12px);
            border: 1px solid rgba(56, 189, 248, 0.36);
            border-radius: 14px;
            padding: 1.15rem 1.3rem;
            line-height: 1.8;
            color: #F8FAFC;
        }}

        /* Step indicator pills for 60-sec intervention */
        .ss-step-pill {{
            border-radius: 12px;
            padding: 0.65rem 0.5rem;
            text-align: center;
            font-weight: 700;
            font-size: 0.84rem;
            border: 1px solid rgba(148, 163, 184, 0.25);
            background: rgba(10, 22, 48, 0.72);
            color: #94A3B8;
            transition: all 0.22s ease;
        }}
        .ss-step-pill-active {{
            border: 2px solid #22D3EE;
            background: rgba(6, 182, 212, 0.20);
            color: #67E8F9;
            box-shadow: 0 0 18px rgba(34, 211, 238, 0.25);
        }}
        .ss-step-pill-done {{
            border: 1px solid #22C55E;
            background: rgba(34, 197, 94, 0.18);
            color: #86EFAC;
        }}

        @media (prefers-reduced-motion: reduce) {{
            *, *::before, *::after {{
                animation-duration: 0.01ms !important;
                animation-iteration-count: 1 !important;
                transition-duration: 0.01ms !important;
                scroll-behavior: auto !important;
            }}
            .ss-rotator-word {{
                opacity: 0 !important;
                filter: none !important;
                transform: none !important;
            }}
            .ss-rotator-word:first-child {{
                opacity: 1 !important;
            }}
        }}
        </style>
        """
    )


def render_risk_badge(risk_level: str) -> str:
    lvl = (risk_level or "Unknown").strip().lower()
    cls = "ss-badge-medium"
    if lvl == "critical":
        cls = "ss-badge-critical"
    elif lvl == "high":
        cls = "ss-badge-high"
    elif lvl == "low":
        cls = "ss-badge-low"
    return f'<span class="ss-badge {cls}">RISK: {risk_level.upper()}</span>'
