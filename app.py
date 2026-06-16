"""
RePLate — AI-Powered Food Waste Reduction Platform
=========================================================
"Don't trash it. Triage it."

Main Streamlit application entry point.
"""

import os
import base64
from pathlib import Path
import random
from datetime import datetime
from typing import Any, Dict, Optional

import streamlit as st
from dotenv import load_dotenv
from PIL import Image

from utils.ai import analyze_image, analyze_pantry
from utils.parser import (
    calculate_food_waste_score,
    create_default_result,
    create_recipe_markdown,
    get_score_message,
    parse_ai_response,
)

# ──────────────────────────────────────────────
# Environment & Configuration
# ──────────────────────────────────────────────

load_dotenv()


def get_api_key(key_name: str) -> str:
    """Get API key from environment variables or Streamlit secrets."""
    value = os.environ.get(key_name, "")
    if not value:
        try:
            value = st.secrets.get(key_name, "")
        except (FileNotFoundError, AttributeError):
            pass
    return value


# ──────────────────────────────────────────────
# Page Configuration
# ──────────────────────────────────────────────

st.set_page_config(
    page_title="RePLate — Don't Trash It, Triage It",
    page_icon="🍽️",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ──────────────────────────────────────────────
# Session State Initialization
# ──────────────────────────────────────────────

SESSION_DEFAULTS = {
    "analysis_history": [],
    "current_result": None,
    "dark_mode": True,
    "selected_model": "gemini",
}

for key, default in SESSION_DEFAULTS.items():
    if key not in st.session_state:
        st.session_state[key] = default

# ──────────────────────────────────────────────
# Custom CSS
# ──────────────────────────────────────────────

FOOD_WASTE_FACTS = [
    "1.3 billion tons of food are wasted globally each year.",
    "The average household wastes $1,500 worth of food annually.",
    "If food waste were a country, it would be the 3rd largest GHG emitter.",
    "A head of lettuce takes 25 years to decompose in a landfill.",
    "About 40% of food produced in the US is never eaten.",
    "50 million gallons of milk are dumped down the drain every year.",
    "Bread is the most wasted food item in the world.",
    "Reducing food waste is the #1 solution to fight climate change.",
]


def get_base64_logo(dark_mode: bool = False) -> str:
    filename = "logo.png" if dark_mode else "logo_light.png"
    logo_path = Path(f"assets/{filename}")
    if logo_path.exists():
        with open(logo_path, "rb") as f:
            return base64.b64encode(f.read()).decode()
    return ""


def get_css(dark_mode: bool = False) -> str:
    """
    Generate comprehensive custom CSS for the application (Luxury Dark Glassmorphism).
    """
    if dark_mode:
        bg = "radial-gradient(circle at 80% 20%, rgba(16, 185, 129, 0.15) 0%, transparent 50%), radial-gradient(circle at 20% 80%, rgba(245, 158, 11, 0.1) 0%, transparent 50%), #022C22"
        card_bg = "rgba(4, 47, 46, 0.55)"
        card_border = "rgba(255, 255, 255, 0.08)"
        border = card_border
        text_primary = "#FFFFFF"
        text_secondary = "#9CA3AF"
        text_muted = "#6B7280"
        hero_from = "rgba(20, 20, 20, 0.4)"
        hero_to = "rgba(10, 10, 10, 0.4)"
        score_inner_bg = "rgba(25, 25, 25, 0.6)"
        shadow = "rgba(0, 0, 0, 0.6)"
        accent = "linear-gradient(135deg, #f59e0b 0%, #ea580c 100%)"
        accent_hover = "linear-gradient(135deg, #fbbf24 0%, #f97316 100%)"
        btn_bg = "rgba(255, 255, 255, 0.1)"
        btn_text = "#FFFFFF"
        btn_border = "rgba(255, 255, 255, 0.2)"
        btn_hover_bg = "rgba(255, 255, 255, 0.2)"
        btn_hover_border = "rgba(255, 255, 255, 0.4)"
    else:
        bg = "radial-gradient(circle at 80% 20%, rgba(249, 115, 22, 0.15) 0%, transparent 50%), radial-gradient(circle at 20% 80%, rgba(14, 165, 233, 0.1) 0%, transparent 50%), #F9FAFB"
        card_bg = "rgba(255, 255, 255, 0.65)"
        card_border = "rgba(255, 255, 255, 0.8)"
        border = card_border
        text_primary = "#111827"
        text_secondary = "#4B5563"
        text_muted = "#9CA3AF"
        hero_from = "rgba(255, 255, 255, 0.7)"
        hero_to = "rgba(255, 255, 255, 0.4)"
        score_inner_bg = "rgba(255, 255, 255, 0.8)"
        shadow = "rgba(0, 0, 0, 0.1)"
        accent = "linear-gradient(135deg, #f59e0b 0%, #ea580c 100%)"
        accent_hover = "linear-gradient(135deg, #fbbf24 0%, #f97316 100%)"
        btn_bg = "rgba(0, 0, 0, 0.05)"
        btn_text = "#111827"
        btn_border = "rgba(0, 0, 0, 0.15)"
        btn_hover_bg = "rgba(0, 0, 0, 0.1)"
        btn_hover_border = "rgba(0, 0, 0, 0.25)"

    return f"""
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800;900&display=swap');

    div[data-testid="stAppViewContainer"] {{
        background: {bg} !important;
        background-attachment: fixed !important;
        font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif !important;
    }}
    div[data-testid="stHeader"] {{
        background: transparent !important;
    }}
    .stApp {{
        background: transparent !important;
    }}
    
    #MainMenu {{visibility: hidden;}}
    footer {{visibility: hidden;}}

    h1, h2, h3, h4, h5, h6, p, label {{
        font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif;
        color: {text_primary};
    }}

    section[data-testid="stSidebar"] {{
        background: transparent !important;
        border-right: none !important;
    }}
    section[data-testid="stSidebar"] > div {{
        background: {card_bg} !important;
        backdrop-filter: blur(32px) saturate(200%) !important;
        -webkit-backdrop-filter: blur(32px) saturate(200%) !important;
        border-right: 1px solid {card_border} !important;
        box-shadow: inset -1px 0 0 rgba(255, 255, 255, 0.05);
    }}

    .hero-section {{
        background: linear-gradient(135deg, {hero_from} 0%, {hero_to} 100%);
        border-radius: 24px;
        padding: 4rem 2rem;
        margin-bottom: 2.5rem;
        text-align: center;
        position: relative;
        overflow: hidden;
        box-shadow: 0 16px 40px 0 {shadow}, inset 0 1px 0 rgba(255, 255, 255, 0.1);
        backdrop-filter: blur(32px) saturate(200%);
        -webkit-backdrop-filter: blur(32px) saturate(200%);
        border: 1px solid {card_border};
    }}
    .hero-title {{
        font-size: 3.2rem;
        font-weight: 900;
        color: {text_primary};
        margin-bottom: 0.3rem;
        letter-spacing: -1px;
    }}
    .hero-icon {{
        font-size: 3rem;
        margin-bottom: 0.5rem;
    }}
    .hero-tagline {{
        font-size: 1.35rem;
        font-weight: 600;
        color: #f59e0b;
        margin-bottom: 1rem;
    }}
    .hero-desc {{
        font-size: 0.95rem;
        color: {text_secondary};
        max-width: 600px;
        margin: 0 auto;
        line-height: 1.6;
    }}

    .ft-card {{
        background: {card_bg};
        backdrop-filter: blur(32px) saturate(200%);
        -webkit-backdrop-filter: blur(32px) saturate(200%);
        border: 1px solid {card_border};
        border-radius: 24px;
        padding: 2rem;
        margin-bottom: 1rem;
        box-shadow: 0 16px 40px 0 {shadow}, inset 0 1px 0 rgba(255, 255, 255, 0.1);
        transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
    }}
    .ft-card:hover {{
        box-shadow: 0 20px 50px 0 rgba(0,0,0,0.8), inset 0 1px 0 rgba(255, 255, 255, 0.15);
        transform: translateY(-4px);
    }}

    .triage-section {{
        border-radius: 20px;
        padding: 1.5rem;
        min-height: 200px;
        box-shadow: inset 0 2px 10px rgba(0,0,0,0.5);
    }}
    .triage-rescue {{
        background: rgba(220, 38, 38, 0.15);
        backdrop-filter: blur(16px);
        border: 1px solid rgba(220, 38, 38, 0.3);
    }}
    .triage-stable {{
        background: rgba(217, 119, 6, 0.15);
        backdrop-filter: blur(16px);
        border: 1px solid rgba(217, 119, 6, 0.3);
    }}
    .triage-compost {{
        background: rgba(71, 85, 105, 0.15);
        backdrop-filter: blur(16px);
        border: 1px solid rgba(71, 85, 105, 0.3);
    }}

    .triage-header {{
        display: flex;
        align-items: center;
        gap: 0.5rem;
        margin-bottom: 1rem;
    }}
    .triage-title {{
        font-weight: 800;
        font-size: 1.15rem;
        color: {text_primary};
    }}
    .triage-count {{
        background: #111111;
        color: #FFFFFF;
        font-weight: 700;
        font-size: 0.8rem;
        padding: 2px 8px;
        border-radius: 12px;
        box-shadow: inset 0 1px 0 rgba(255,255,255,0.1);
        border: 1px solid {card_border};
    }}

    .triage-item {{
        background: rgba(40, 40, 40, 0.4);
        backdrop-filter: blur(8px);
        border: 1px solid {card_border};
        border-radius: 12px;
        padding: 1rem;
        margin-bottom: 0.75rem;
        transition: all 0.2s ease;
    }}
    .triage-item:hover {{
        transform: translateX(4px);
        box-shadow: 0 4px 12px {shadow};
        background: rgba(50, 50, 50, 0.5);
    }}
    .triage-item-name {{
        font-weight: 700;
        color: {text_primary};
        font-size: 1.05rem;
        margin-bottom: 0.25rem;
    }}
    .triage-item-freshness {{
        font-size: 0.85rem;
        color: {text_secondary};
        margin-bottom: 0.5rem;
    }}
    .triage-item-tip {{
        font-size: 0.85rem;
        color: {text_muted};
        background: rgba(0,0,0,0.3);
        padding: 0.5rem;
        border-radius: 6px;
        margin-top: 0.5rem;
        line-height: 1.4;
    }}

    .badge {{
        display: inline-block;
        padding: 0.25rem 0.75rem;
        border-radius: 999px;
        font-size: 0.75rem;
        font-weight: 700;
        text-transform: uppercase;
        letter-spacing: 0.5px;
    }}
    .badge-danger {{
        background: rgba(153, 27, 27, 0.3);
        color: #FCA5A5;
        border: 1px solid rgba(248, 113, 113, 0.3);
    }}
    .badge-warning {{
        background: rgba(146, 64, 14, 0.3);
        color: #FCD34D;
        border: 1px solid rgba(251, 191, 36, 0.3);
    }}
    .badge-neutral {{
        background: rgba(51, 65, 85, 0.3);
        color: #CBD5E1;
        border: 1px solid rgba(148, 163, 184, 0.3);
    }}
    .badge-success {{
        background: rgba(22, 101, 52, 0.3);
        color: #86EFAC;
        border: 1px solid rgba(74, 222, 128, 0.3);
    }}
    .badge-info {{
        background: rgba(7, 89, 133, 0.3);
        color: #7DD3FC;
        border: 1px solid rgba(56, 189, 248, 0.3);
    }}

    .score-container {{
        display: flex;
        flex-direction: column;
        align-items: center;
        justify-content: center;
        padding: 1rem;
    }}
    .score-circle {{
        position: relative;
        width: 140px;
        height: 140px;
        border-radius: 50%;
        display: flex;
        align-items: center;
        justify-content: center;
        background: conic-gradient(var(--score-color) var(--score-pct), #333 0deg);
        box-shadow: 0 4px 12px rgba(0,0,0,0.5), inset 0 2px 4px rgba(0,0,0,0.5);
        margin-bottom: 1rem;
    }}
    .score-inner {{
        position: absolute;
        width: 116px;
        height: 116px;
        border-radius: 50%;
        background: {score_inner_bg};
        display: flex;
        flex-direction: column;
        align-items: center;
        justify-content: center;
        box-shadow: inset 0 4px 8px rgba(0,0,0,0.5), 0 2px 4px rgba(255,255,255,0.05);
    }}
    .score-value {{
        font-size: 2.2rem;
        font-weight: 900;
        color: {text_primary};
        line-height: 1;
        text-shadow: 0 2px 4px rgba(0,0,0,0.5);
    }}
    .score-label {{
        font-size: 0.75rem;
        font-weight: 600;
        color: {text_muted};
        text-transform: uppercase;
        margin-top: 4px;
    }}

    .recipe-card {{
        background: {card_bg};
        backdrop-filter: blur(32px) saturate(200%);
        -webkit-backdrop-filter: blur(32px) saturate(200%);
        border: 1px solid {card_border};
        border-radius: 24px;
        padding: 2.5rem;
        box-shadow: 0 16px 40px 0 {shadow}, inset 0 1px 0 rgba(255, 255, 255, 0.1);
    }}
    .recipe-name {{
        font-size: 1.8rem;
        font-weight: 800;
        color: {text_primary};
        margin-bottom: 0.5rem;
        line-height: 1.2;
    }}
    .recipe-desc {{
        font-size: 1.05rem;
        color: {text_secondary};
        margin-bottom: 1.5rem;
        line-height: 1.5;
    }}
    .recipe-meta {{
        display: flex;
        gap: 1rem;
        flex-wrap: wrap;
        padding-bottom: 1.5rem;
        border-bottom: 1px solid {border};
    }}
    .recipe-meta-item {{
        display: flex;
        align-items: center;
        font-size: 0.9rem;
        font-weight: 600;
        color: {text_secondary};
        background: rgba(0,0,0,0.2);
        padding: 0.5rem 1rem;
        border-radius: 12px;
        border: 1px solid rgba(255,255,255,0.05);
    }}

    .recipe-step {{
        display: flex;
        gap: 1rem;
        margin-bottom: 1.25rem;
    }}
    .step-number {{
        flex-shrink: 0;
        width: 32px;
        height: 32px;
        border-radius: 50%;
        background: {accent};
        color: white;
        display: flex;
        align-items: center;
        justify-content: center;
        font-weight: 700;
        font-size: 0.85rem;
        box-shadow: 0 4px 10px rgba(245, 158, 11, 0.4);
    }}
    .step-text {{
        font-size: 0.95rem;
        color: {text_primary};
        line-height: 1.6;
        padding-top: 4px;
    }}

    .ingredient-chip {{
        display: inline-block;
        background: rgba(245, 158, 11, 0.1);
        border: 1px solid rgba(245, 158, 11, 0.3);
        border-radius: 999px;
        padding: 4px 14px;
        font-size: 0.85rem;
        color: #fcd34d;
        margin: 3px 4px;
        font-weight: 500;
    }}

    .safety-banner {{
        background: rgba(153, 27, 27, 0.2);
        border: 1px solid rgba(248, 113, 113, 0.3);
        border-radius: 14px;
        padding: 1.25rem 1.5rem;
        display: flex;
        gap: 1rem;
        align-items: flex-start;
    }}
    .safety-banner-icon {{
        font-size: 1.5rem;
        flex-shrink: 0;
    }}
    .safety-banner-text {{
        font-size: 0.88rem;
        color: #fca5a5;
        line-height: 1.5;
    }}
    .safety-banner-text strong {{
        color: #fef2f2;
    }}

    .tip-box {{
        background: rgba(22, 101, 52, 0.2);
        border: 1px solid rgba(74, 222, 128, 0.3);
        border-radius: 14px;
        padding: 1.25rem 1.5rem;
    }}
    .tip-box-title {{
        font-weight: 700;
        color: #86efac;
        margin-bottom: 0.5rem;
        font-size: 0.9rem;
    }}
    .tip-box-text {{
        font-size: 0.88rem;
        color: #bbf7d0;
        line-height: 1.5;
    }}

    .ft-footer {{
        text-align: center;
        padding: 2rem 1rem;
        margin-top: 3rem;
        border-top: 1px solid {border};
        color: {text_muted};
        font-size: 0.82rem;
    }}
    .ft-footer a {{
        color: #f59e0b;
        text-decoration: none;
    }}

    .carbon-box {{
        text-align: center;
        padding: 1rem;
    }}
    .carbon-value {{
        font-size: 2rem;
        font-weight: 900;
        color: #f59e0b;
        line-height: 1;
        text-shadow: 0 0 20px rgba(245, 158, 11, 0.5);
    }}
    .carbon-unit {{
        font-size: 0.8rem;
        color: {text_muted};
        margin-top: 4px;
    }}
    .carbon-label {{
        font-size: 0.82rem;
        color: {text_secondary};
        margin-top: 0.5rem;
        font-weight: 600;
    }}

    .upload-zone {{
        border: 2px dashed rgba(245, 158, 11, 0.4);
        border-radius: 16px;
        padding: 2rem;
        text-align: center;
        background: rgba(245, 158, 11, 0.05);
        transition: all 0.2s ease;
    }}
    .upload-zone:hover {{
        background: rgba(245, 158, 11, 0.1);
        border-color: rgba(245, 158, 11, 0.8);
    }}

    .ft-divider {{
        border: none;
        height: 1px;
        background: {border};
        margin: 2rem 0;
    }}

    .section-header {{
        font-size: 1.3rem;
        font-weight: 800;
        color: {text_primary};
        margin-bottom: 1rem;
    }}

    .stButton > button {{
        background: {btn_bg} !important;
        backdrop-filter: blur(16px) saturate(200%) !important;
        -webkit-backdrop-filter: blur(16px) saturate(200%) !important;
        color: {btn_text} !important;
        border: 1px solid {btn_border} !important;
        border-radius: 16px !important;
        padding: 0.75rem 2rem !important;
        font-weight: 700 !important;
        font-size: 1rem !important;
        transition: all 0.2s ease !important;
        box-shadow: 0 8px 32px rgba(0, 0, 0, 0.1) !important;
    }}
    .stButton > button:hover {{
        background: {btn_hover_bg} !important;
        border-color: {btn_hover_border} !important;
        transform: translateY(-2px) !important;
        box-shadow: 0 12px 40px rgba(0, 0, 0, 0.2) !important;
    }}
    .stButton > button:active {{
        transform: translateY(0) !important;
    }}

    .stDownloadButton > button {{
        background: rgba(40, 40, 40, 0.6) !important;
        backdrop-filter: blur(24px) saturate(200%) !important;
        -webkit-backdrop-filter: blur(24px) saturate(200%) !important;
        color: {text_primary} !important;
        border: 1px solid rgba(255,255,255,0.15) !important;
        border-radius: 16px !important;
        font-weight: 600 !important;
        box-shadow: 0 8px 24px {shadow}, inset 0 1px 0 rgba(255,255,255,0.1) !important;
    }}
    .stDownloadButton > button:hover {{
        background: rgba(60, 60, 60, 0.8) !important;
        transform: translateY(-2px) !important;
        border-color: rgba(255,255,255,0.3) !important;
    }}

    .sidebar-header {{
        font-size: 1.2rem;
        font-weight: 800;
        color: {text_primary};
        padding-bottom: 0.5rem;
        border-bottom: 2px solid #f59e0b;
        margin-bottom: 1rem;
    }}
    .sidebar-label {{
        font-size: 0.8rem;
        font-weight: 600;
        color: {text_muted};
        text-transform: uppercase;
        letter-spacing: 0.5px;
        margin-bottom: 0.4rem;
    }}

    .metric-card {{
        background: {card_bg};
        backdrop-filter: blur(12px);
        border: 1px solid {card_border};
        border-radius: 12px;
        padding: 1rem;
        text-align: center;
        box-shadow: inset 0 1px 0 rgba(255,255,255,0.05);
    }}

    /* Selectbox Overrides */
    div[data-baseweb="select"] > div {{
        background: rgba(40, 40, 40, 0.4) !important;
        border: 1px solid rgba(255, 255, 255, 0.1) !important;
        border-radius: 12px !important;
        color: #FFFFFF !important;
    }}
    div[data-baseweb="popover"] > div {{
        background: rgba(30, 30, 30, 0.95) !important;
        border: 1px solid rgba(255, 255, 255, 0.1) !important;
        border-radius: 12px !important;
    }}
    </style>
    """


def render_hero():
    """Render the hero section with branding."""
    logo_b64 = get_base64_logo(st.session_state.dark_mode)
    logo_html = f'<img src="data:image/png;base64,{logo_b64}" width="120" height="120" alt="RePLate Logo" style="margin-bottom: 10px; border-radius: 10px;">'
    
    st.markdown(
        f"""
        <div class="hero-section">
            <div class="hero-icon">{logo_html}</div>
            <div class="hero-title">RePLate</div>
            <div class="hero-tagline">Don't trash it. Triage it.</div>
            <div class="hero-desc">
                Your AI-powered food waste reduction platform. Upload a photo of your fridge,
                leftovers, or pantry — and get an instant triage assessment with a rescue recipe
                to save food before it spoils.
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_input_section():
    """
    Render the input section with mode selector, upload area, and dietary options.

    Returns:
        Tuple of (mode, uploaded_file, ingredients_text, dietary_restrictions)
    """
    st.markdown('<div class="section-header"><svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" style="vertical-align: middle; margin-right: 8px;"><circle cx="12" cy="12" r="10"></circle><path d="M9.09 9a3 3 0 0 1 5.83 1c0 2-3 3-3 3"></path><line x1="12" y1="17" x2="12.01" y2="17"></line></svg> What do you want to triage?</div>', unsafe_allow_html=True)

    # Mode selector
    col1, col2 = st.columns(2)
    with col1:
        camera_selected = st.button(
            "Camera Mode — Upload a photo",
            key="mode_camera",
            use_container_width=True,
        )
    with col2:
        pantry_selected = st.button(
            "Pantry Mode — Type your ingredients",
            key="mode_pantry",
            use_container_width=True,
        )

    # Determine current mode from session or button clicks
    if camera_selected:
        st.session_state.input_mode = "camera"
    elif pantry_selected:
        st.session_state.input_mode = "pantry"

    if "input_mode" not in st.session_state:
        st.session_state.input_mode = "camera"

    mode = st.session_state.input_mode

    # Mode indicator
    if mode == "camera":
        st.markdown(
            '<div style="text-align:center; margin: 0.5rem 0;"><span class="badge badge-success"><svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" style="vertical-align: text-bottom; margin-right: 4px;"><path d="M23 19a2 2 0 0 1-2 2H3a2 2 0 0 1-2-2V8a2 2 0 0 1 2-2h4l2-3h6l2 3h4a2 2 0 0 1 2 2z"></path><circle cx="12" cy="13" r="4"></circle></svg> CAMERA MODE</span></div>',
            unsafe_allow_html=True,
        )
    else:
        st.markdown(
            '<div style="text-align:center; margin: 0.5rem 0;"><span class="badge badge-info"><svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" style="vertical-align: text-bottom; margin-right: 4px;"><path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z"></path><polyline points="14 2 14 8 20 8"></polyline><line x1="16" y1="13" x2="8" y2="13"></line><line x1="16" y1="17" x2="8" y2="17"></line><polyline points="10 9 9 9 8 9"></polyline></svg> PANTRY MODE</span></div>',
            unsafe_allow_html=True,
        )

    st.markdown("<br>", unsafe_allow_html=True)

    uploaded_file = None
    ingredients_text = ""

    if mode == "camera":
        uploaded_file = st.file_uploader(
            "Upload a photo of your fridge, fruit bowl, or pantry",
            type=["jpg", "jpeg", "png"],
            key="fridge_image",
            help="Supported formats: JPG, JPEG, PNG. For best results, use a well-lit, clear photo.",
        )

        if uploaded_file:
            # Show image preview
            st.markdown(
                '<div class="section-header" style="font-size:1rem; margin-top:1rem;">Image Preview</div>',
                unsafe_allow_html=True,
            )
            img = Image.open(uploaded_file)
            # Calculate display width
            max_width = 500
            aspect = img.height / img.width
            display_width = min(img.width, max_width)
            st.image(
                uploaded_file,
                use_container_width=True,
            )
            st.caption(
                f"{img.width}x{img.height}px - "
                f"Ready for analysis"
            )
    else:
        ingredients_text = st.text_area(
            "List your ingredients",
            placeholder="e.g., spinach, onion, eggs, cheese, chicken breast, rice, tomatoes...",
            height=120,
            key="pantry_input",
            help="Separate ingredients with commas or new lines. Include as much detail as you'd like.",
        )

        if ingredients_text.strip():
            item_count = len(
                [i.strip() for i in ingredients_text.replace("\n", ",").split(",") if i.strip()]
            )
            st.caption(f"{item_count} ingredient{'s' if item_count != 1 else ''} detected")

    st.markdown("<br>", unsafe_allow_html=True)

    # Dietary restrictions
    st.markdown(
        '<div class="section-header" style="font-size:1rem;">Dietary Restrictions</div>',
        unsafe_allow_html=True,
    )
    dietary_options = [
        "None",
        "Vegan",
        "Vegetarian",
        "Gluten Free",
        "Dairy Free",
        "Nut Free",
    ]
    dietary = st.selectbox(
        "Select your dietary preference",
        dietary_options,
        key="dietary_select",
        label_visibility="collapsed",
    )

    return mode, uploaded_file, ingredients_text, dietary


def render_triage_dashboard(result: Dict[str, Any]):
    """
    Render the triage dashboard with three colored sections.

    Args:
        result: Validated analysis result dictionary.
    """
    st.markdown('<div class="section-header">Triage Dashboard</div>', unsafe_allow_html=True)

    triage = result.get("triage", {})
    rescue_items = triage.get("rescue_tonight", [])
    stable_items = triage.get("stable", [])
    compost_items = triage.get("compost", [])

    col1, col2, col3 = st.columns(3)

    with col1:
        st.markdown(
            f"""
            <div class="triage-section triage-rescue">
                <div class="triage-header">
                    <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="#EF4444" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" style="vertical-align: middle; margin-right: 6px;"><circle cx="12" cy="12" r="10"></circle><line x1="12" y1="8" x2="12" y2="12"></line><line x1="12" y1="16" x2="12.01" y2="16"></line></svg> Rescue Tonight
                    <span class="triage-count" style="background:#EF4444;">{len(rescue_items)}</span>
                </div>
            """,
            unsafe_allow_html=True,
        )
        if rescue_items:
            for item in rescue_items:
                name = item.get("item", "Unknown")
                freshness = item.get("freshness", "")
                days = item.get("estimated_days_left", "?")
                tip = item.get("rescue_tip", "")
                st.markdown(
                    f"""
                    <div class="triage-item triage-item-rescue">
                        <div class="triage-item-name">{name}</div>
                        <div class="triage-item-freshness">{freshness}</div>
                        <span class="badge badge-danger">{days} day{'s' if days != 1 else ''} left</span>
                        <div class="triage-item-tip">{tip}</div>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )
        else:
            st.markdown(
                '<div style="text-align:center; padding:1rem; color:#991B1B; font-size:0.85rem;">No items need immediate rescue!</div>',
                unsafe_allow_html=True,
            )
        st.markdown("</div>", unsafe_allow_html=True)

    with col2:
        st.markdown(
            f"""
            <div class="triage-section triage-stable">
                <div class="triage-header">
                    <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="#FACC15" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" style="vertical-align: middle; margin-right: 6px;"><circle cx="12" cy="12" r="10"></circle><line x1="12" y1="16" x2="12" y2="12"></line><line x1="12" y1="8" x2="12.01" y2="8"></line></svg> Stable
                    <span class="triage-count" style="background:#EAB308;">{len(stable_items)}</span>
                </div>
            """,
            unsafe_allow_html=True,
        )
        if stable_items:
            for item in stable_items:
                name = item.get("item", "Unknown")
                freshness = item.get("freshness", "")
                days = item.get("estimated_days_left", "?")
                tip = item.get("storage_tip", "")
                st.markdown(
                    f"""
                    <div class="triage-item triage-item-stable">
                        <div class="triage-item-name">{name}</div>
                        <div class="triage-item-freshness">{freshness}</div>
                        <span class="badge badge-warning">{days} day{'s' if days != 1 else ''} left</span>
                        <div class="triage-item-tip">{tip}</div>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )
        else:
            st.markdown(
                '<div style="text-align:center; padding:1rem; color:#854D0E; font-size:0.85rem;">No stable items detected</div>',
                unsafe_allow_html=True,
            )
        st.markdown("</div>", unsafe_allow_html=True)

    with col3:
        st.markdown(
            f"""
            <div class="triage-section triage-compost">
                <div class="triage-header">
                    <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="#64748B" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" style="vertical-align: middle; margin-right: 6px;"><path d="M3 6h18"></path><path d="M19 6v14a2 2 0 0 1-2 2H7a2 2 0 0 1-2-2V6m3 0V4a2 2 0 0 1 2-2h4a2 2 0 0 1 2 2v2"></path></svg> Compost
                    <span class="triage-count" style="background:#64748B;">{len(compost_items)}</span>
                </div>
            """,
            unsafe_allow_html=True,
        )
        if compost_items:
            for item in compost_items:
                name = item.get("item", "Unknown")
                freshness = item.get("freshness", "")
                reason = item.get("reason", "")
                st.markdown(
                    f"""
                    <div class="triage-item triage-item-compost">
                        <div class="triage-item-name">{name}</div>
                        <div class="triage-item-freshness">{freshness}</div>
                        <span class="badge badge-neutral">Compost</span>
                        <div class="triage-item-tip">{reason}</div>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )
        else:
            st.markdown(
                '<div style="text-align:center; padding:1rem; color:#475569; font-size:0.85rem;">No items need composting!</div>',
                unsafe_allow_html=True,
            )
        st.markdown("</div>", unsafe_allow_html=True)


def render_food_waste_score(result: Dict[str, Any]):
    """
    Render the Food Waste Score with circular gauge, carbon savings, and metrics.

    Args:
        result: Validated analysis result dictionary.
    """
    st.markdown('<div class="section-header"><svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" style="vertical-align: middle; margin-right: 8px;"><circle cx="11" cy="11" r="8"></circle><line x1="21" y1="21" x2="16.65" y2="16.65"></line></svg> Food Waste Score</div>', unsafe_allow_html=True)

    score = result.get("food_waste_score", 50)
    carbon_savings = result.get("carbon_footprint_savings_kg", 0.0)
    message = get_score_message(score)

    # Determine score color
    if score >= 90:
        score_color = "#22C55E"
        ring_bg = "rgba(34, 197, 94, 0.15)"
    elif score >= 70:
        score_color = "#84CC16"
        ring_bg = "rgba(132, 204, 22, 0.15)"
    elif score >= 50:
        score_color = "#FACC15"
        ring_bg = "rgba(250, 204, 21, 0.15)"
    elif score >= 30:
        score_color = "#F97316"
        ring_bg = "rgba(249, 115, 22, 0.15)"
    else:
        score_color = "#EF4444"
        ring_bg = "rgba(239, 68, 68, 0.15)"

    # Calculate triage counts for summary metrics
    triage = result.get("triage", {})
    rescue_count = len(triage.get("rescue_tonight", []))
    stable_count = len(triage.get("stable", []))
    compost_count = len(triage.get("compost", []))
    total_count = rescue_count + stable_count + compost_count

    col_score, col_carbon, col_metrics = st.columns([2, 1.5, 2])

    with col_score:
        st.markdown(
            f"""
            <div class="score-container">
                <div class="score-circle" style="background: {ring_bg}; border: 6px solid {score_color};">
                    <div class="score-circle-inner">
                        <div class="score-value" style="color: {score_color};">{score}</div>
                        <div class="score-label">out of 100</div>
                    </div>
                </div>
                <div class="score-message">{message}</div>
            </div>
            """,
            unsafe_allow_html=True,
        )

    with col_carbon:
        st.markdown(
            f"""
            <div class="carbon-box">
                <div class="carbon-value">~{carbon_savings}</div>
                <div class="carbon-unit">kg CO₂</div>
                <div class="carbon-label">Estimated Carbon Savings</div>
            </div>
            """,
            unsafe_allow_html=True,
        )

    with col_metrics:
        st.markdown(
            f"""
            <div class="metric-card" style="margin-bottom:0.5rem;">
                <div class="metric-value" style="color:#EF4444;">{rescue_count}</div>
                <div class="metric-label"><svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="#EF4444" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" style="vertical-align: middle; margin-right: 6px;"><circle cx="12" cy="12" r="10"></circle><line x1="12" y1="8" x2="12" y2="12"></line><line x1="12" y1="16" x2="12.01" y2="16"></line></svg> Need Rescue</div>
            </div>
            <div class="metric-card" style="margin-bottom:0.5rem;">
                <div class="metric-value" style="color:#EAB308;">{stable_count}</div>
                <div class="metric-label"><svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="#FACC15" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" style="vertical-align: middle; margin-right: 6px;"><circle cx="12" cy="12" r="10"></circle><line x1="12" y1="16" x2="12" y2="12"></line><line x1="12" y1="8" x2="12.01" y2="8"></line></svg> Stable</div>
            </div>
            <div class="metric-card">
                <div class="metric-value" style="color:#64748B;">{compost_count}</div>
                <div class="metric-label"><svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="#64748B" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" style="vertical-align: middle; margin-right: 6px;"><path d="M3 6h18"></path><path d="M19 6v14a2 2 0 0 1-2 2H7a2 2 0 0 1-2-2V6m3 0V4a2 2 0 0 1 2-2h4a2 2 0 0 1 2 2v2"></path></svg> Compost</div>
            </div>
            """,
            unsafe_allow_html=True,
        )

    # Progress bar
    st.progress(score / 100.0)

    # Expiry summary if available
    expiry_summary = result.get("expiry_summary", "")
    if expiry_summary:
        st.info(f"Urgency Summary: {expiry_summary}")


def render_rescue_recipe(result: Dict[str, Any]):
    """
    Render the rescue recipe panel with full details.

    Args:
        result: Validated analysis result dictionary.
    """
    st.markdown('<div class="section-header">Rescue Recipe</div>', unsafe_allow_html=True)

    recipe_name = result.get("recipe_name", "No Recipe Generated")
    recipe_desc = result.get("recipe_description", "")
    estimated_time = result.get("estimated_time", "N/A")
    difficulty = result.get("difficulty", "N/A")
    ingredients = result.get("ingredients_used", [])
    steps = result.get("recipe_steps", [])
    sustainability_tip = result.get("sustainability_tip", "")

    # Difficulty badge color
    diff_colors = {
        "Easy": "badge-success",
        "Medium": "badge-warning",
        "Hard": "badge-danger",
    }
    diff_badge = diff_colors.get(difficulty, "badge-neutral")

    st.markdown(
        f"""
        <div class="recipe-card">
            <div class="recipe-name">{recipe_name}</div>
            <div class="recipe-desc">{recipe_desc}</div>
            <div class="recipe-meta">
                <div class="recipe-meta-item">{estimated_time}</div>
                <div class="recipe-meta-item"><span class="badge {diff_badge}">{difficulty}</span></div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    # Ingredients
    if ingredients:
        st.markdown(
            '<div class="section-header" style="font-size:1rem; margin-top:1.5rem;">Ingredients Used</div>',
            unsafe_allow_html=True,
        )
        chips_html = '<div style="margin-top:0.5rem;">'
        for ing in ingredients:
            chips_html += f'<span class="ingredient-chip">{ing}</span>'
        chips_html += "</div>"
        st.markdown(chips_html, unsafe_allow_html=True)

    # Steps
    if steps:
        st.markdown(
            '<div class="section-header" style="font-size:1rem; margin-top:1.5rem;">Instructions</div>',
            unsafe_allow_html=True,
        )
        steps_html = ""
        for i, step in enumerate(steps, 1):
            steps_html += f"""
            <div class="step-container">
                <div class="step-number">{i}</div>
                <div class="step-text">{step}</div>
            </div>
            """
        st.markdown(steps_html, unsafe_allow_html=True)

    # Sustainability tip
    if sustainability_tip:
        st.markdown(
            f"""
            <div class="tip-box" style="margin-top:1.5rem;">
                <div class="tip-box-title">Sustainability Tip</div>
                <div class="tip-box-text">{sustainability_tip}</div>
            </div>
            """,
            unsafe_allow_html=True,
        )


def render_safety_banner(result: Dict[str, Any]):
    """
    Render safety disclaimer and compost warning if needed.

    Args:
        result: Validated analysis result dictionary.
    """
    compost_items = result.get("triage", {}).get("compost", [])

    # Compost warning
    if compost_items:
        compost_names = ", ".join([item.get("item", "Unknown") for item in compost_items])
        st.markdown(
            f"""
            <div class="safety-banner" style="margin-bottom:1rem;">
                <div class="safety-banner-icon"><svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" class="safety-banner-icon"><path d="M10.29 3.86L1.82 18a2 2 0 0 0 1.71 3h16.94a2 2 0 0 0 1.71-3L13.71 3.86a2 2 0 0 0-3.42 0z"></path><line x1="12" y1="9" x2="12" y2="13"></line><line x1="12" y1="17" x2="12.01" y2="17"></line></svg></div>
                <div class="safety-banner-text">
                    <strong>Compost Alert!</strong> The following items have been flagged as potentially unsafe: 
                    <strong>{compost_names}</strong>. Do NOT consume these items. When in doubt, throw it out.
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

    # General disclaimer
    st.markdown(
        """
        <div class="safety-banner">
            <div class="safety-banner-icon"><svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" class="safety-banner-icon"><path d="M10.29 3.86L1.82 18a2 2 0 0 0 1.71 3h16.94a2 2 0 0 0 1.71-3L13.71 3.86a2 2 0 0 0-3.42 0z"></path><line x1="12" y1="9" x2="12" y2="13"></line><line x1="12" y1="17" x2="12.01" y2="17"></line></svg></div>
            <div class="safety-banner-text">
                <strong>Safety Disclaimer:</strong> AI cannot reliably determine food safety. 
                Visual assessments are estimates only and cannot detect bacteria, toxins, or 
                contamination. When in doubt, throw it out. This tool is for informational 
                purposes only and does not replace proper food safety practices.
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_recipe_download(result: Dict[str, Any]):
    """
    Render the recipe download button.

    Args:
        result: Validated analysis result dictionary.
    """
    recipe_md = create_recipe_markdown(result)
    recipe_name = result.get("recipe_name", "recipe").replace(" ", "_").lower()
    st.download_button(
        label="Download Recipe as Markdown",
        data=recipe_md,
        file_name=f"replate_{recipe_name}.md",
        mime="text/markdown",
        use_container_width=True,
    )


def render_analysis_history():
    """Render the analysis history section from session state."""
    history = st.session_state.get("analysis_history", [])

    if not history:
        st.info("No analysis history yet. Upload an image or enter ingredients to get started!")
        return

    st.markdown(
        f'<div style="color:#94A3B8; font-size:0.85rem; margin-bottom:0.5rem;">'
        f'{len(history)} analysis{"es" if len(history) != 1 else ""} this session</div>',
        unsafe_allow_html=True,
    )

    for i, entry in enumerate(reversed(history)):
        timestamp = entry.get("timestamp", "Unknown")
        mode = entry.get("mode", "Unknown")
        score = entry.get("score", 0)
        recipe = entry.get("recipe_name", "N/A")
        rescue_count = entry.get("rescue_count", 0)
        compost_count = entry.get("compost_count", 0)

        score_color = "#22C55E" if score >= 70 else "#FACC15" if score >= 50 else "#EF4444"

        st.markdown(
            f"""
            <div class="ft-card" style="padding:0.75rem 1rem; margin-bottom:0.5rem;">
                <div style="display:flex; justify-content:space-between; align-items:center;">
                    <div>
                        <span style="font-weight:700; font-size:0.85rem;">{recipe}</span>
                        <span style="font-size:0.75rem; color:#94A3B8; margin-left:0.5rem;">
                            {mode} • {timestamp}
                        </span>
                    </div>
                    <div style="display:flex; gap:0.5rem; align-items:center;">
                        <span class="badge badge-danger" style="font-size:0.65rem;">
                            {rescue_count}
                        </span>
                        <span class="badge badge-neutral" style="font-size:0.65rem;">
                            {compost_count}
                        </span>
                        <span style="font-weight:800; font-size:0.9rem; color:{score_color};">
                            {score}
                        </span>
                    </div>
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )


def render_footer():
    """Render the application footer."""
    st.markdown(
        """
        <div class="ft-footer">
            <div style="margin-bottom:0.5rem;">
                <strong>RePLate</strong> — Don't trash it. Triage it.
            </div>
            <div>
                Built with a more sustainable future • 
                Powered by Groq and Llama 3 • 
                Made with Streamlit
            </div>
            <div style="margin-top:0.5rem;">
                AI cannot reliably determine food safety. This tool is for informational purposes only.
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


# ──────────────────────────────────────────────
# Main Application
# ──────────────────────────────────────────────

def main():
    """Main application entry point."""

    # ── Inject CSS ──
    st.markdown(get_css(st.session_state.dark_mode), unsafe_allow_html=True)

    # ── Sidebar ──
    with st.sidebar:
        logo_b64 = get_base64_logo(st.session_state.dark_mode)
        if logo_b64:
            logo_html = f'<img src="data:image/png;base64,{logo_b64}" width="80" height="80" style="vertical-align: middle; margin-right: 8px; filter: drop-shadow(0 2px 4px rgba(0,0,0,0.5));">'
        else:
            logo_html = '<svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" style="vertical-align: middle; margin-right: 8px; color: #38bdf8;"><rect x="5" y="2" width="14" height="20" rx="2" ry="2"></rect><line x1="5" y1="10" x2="19" y2="10"></line></svg>'

        st.markdown(
            f'<div class="sidebar-header">{logo_html} RePLate</div>',
            unsafe_allow_html=True,
        )

        # Model selection
        st.markdown(
            '<div class="sidebar-label">AI Model</div>',
            unsafe_allow_html=True,
        )
        model_choice = st.selectbox(
            "Select AI Model",
            ["Llama 3.2 90B Vision", "Llama 3.2 11B Vision"],
            key="model_select",
            label_visibility="collapsed",
        )
        st.session_state.selected_model = model_choice

        # Dark mode toggle
        st.markdown(
            '<div class="sidebar-label" style="margin-top:1rem;">Appearance</div>',
            unsafe_allow_html=True,
        )
        dark_mode = st.toggle("Dark Mode", value=st.session_state.dark_mode, key="dark_toggle")
        if dark_mode != st.session_state.dark_mode:
            st.session_state.dark_mode = dark_mode
            st.rerun()

        # Random food waste fact
        st.markdown('<hr style="border-color:#E2E8F0;">', unsafe_allow_html=True)
        fact = random.choice(FOOD_WASTE_FACTS)
        st.markdown(
            f'<div style="font-size:0.8rem; color:#94A3B8; line-height:1.5;">{fact}</div>',
            unsafe_allow_html=True,
        )

        # Analysis history
        st.markdown('<hr style="border-color:#E2E8F0;">', unsafe_allow_html=True)
        st.markdown(
            '<div class="sidebar-label">Analysis History</div>',
            unsafe_allow_html=True,
        )
        render_analysis_history()

    # ── Main Content Area ──

    # Hero section
    render_hero()

    # Input section
    mode, uploaded_file, ingredients_text, dietary = render_input_section()

    # Analyze button
    st.markdown("<br>", unsafe_allow_html=True)
    analyze_clicked = st.button(
        "Analyze Now",
        key="analyze_button",
        use_container_width=True,
    )

    # ── Determine if we can analyze ──
    can_analyze = False
    if mode == "camera" and uploaded_file is not None:
        can_analyze = True
    elif mode == "pantry" and ingredients_text.strip():
        can_analyze = True

    # ── Perform Analysis ──
    if analyze_clicked and can_analyze:
        # Get API key
        api_key = get_api_key("GROQ_API_KEY")

        if not api_key:
            st.error(
                "Key not found!\n\n"
                "Please set the GROQ_API_KEY environment variable or add it to your .env file.\n\n"
                "Get your key at: https://console.groq.com/keys"
            )
            st.stop()

        # Show analysis progress
        with st.status("Analyzing your food items...", expanded=True) as status:
            st.write("Processing image..." if mode == "camera" else "Processing ingredients...")
            status.update(label="AI is examining your food...", state="running")

            try:
                if mode == "camera":
                    # Read and analyze image
                    image_bytes = uploaded_file.read()
                    raw_response = analyze_image(
                        image_bytes=image_bytes,
                        dietary_restrictions=dietary,
                        model=st.session_state.selected_model,
                        api_key=api_key,
                    )
                else:
                    # Analyze pantry text
                    raw_response = analyze_pantry(
                        ingredients=ingredients_text,
                        dietary_restrictions=dietary,
                        model=st.session_state.selected_model,
                        api_key=api_key,
                    )

                st.write("Parsing AI response...")
                status.update(label="Parsing results...", state="running")

                # Parse response
                result = parse_ai_response(raw_response)

                # Recalculate score with our formula
                result["food_waste_score"] = calculate_food_waste_score(result)

                # Store result in session state
                st.session_state.current_result = result

                # Add to history
                history_entry = {
                    "timestamp": datetime.now().strftime("%H:%M:%S"),
                    "mode": "📸 Camera" if mode == "camera" else "📝 Pantry",
                    "score": result["food_waste_score"],
                    "recipe_name": result["recipe_name"],
                    "rescue_count": len(result.get("triage", {}).get("rescue_tonight", [])),
                    "compost_count": len(result.get("triage", {}).get("compost", [])),
                    "result": result,
                }
                st.session_state.analysis_history.append(history_entry)
                # Keep only last 10 analyses
                st.session_state.analysis_history = st.session_state.analysis_history[-10:]

                status.update(label="Analysis complete!", state="complete")

            except Exception as e:
                status.update(label="Analysis failed", state="error")
                st.error(
                    f"**Analysis Error:** {str(e)}\n\n"
                    "Please try again with a different image or check your API key."
                )
                st.session_state.current_result = create_default_result()
                st.stop()

    elif analyze_clicked and not can_analyze:
        if mode == "camera":
            st.warning("Please upload an image before analyzing!")
        else:
            st.warning("Please enter at least one ingredient before analyzing!")

    # ── Display Results ──
    result = st.session_state.current_result

    if result is not None:
        st.markdown("<br>", unsafe_allow_html=True)
        st.markdown('<hr class="ft-divider">', unsafe_allow_html=True)

        # Triage Dashboard
        render_triage_dashboard(result)

        st.markdown("<br>", unsafe_allow_html=True)

        # Food Waste Score
        render_food_waste_score(result)

        st.markdown("<br>", unsafe_allow_html=True)

        # Rescue Recipe
        render_rescue_recipe(result)

        st.markdown("<br>", unsafe_allow_html=True)

        # Download recipe
        render_recipe_download(result)

        st.markdown("<br>", unsafe_allow_html=True)

        # Safety banner
        render_safety_banner(result)

    else:
        # Show getting started tips when no analysis has been done yet
        st.markdown("<br>", unsafe_allow_html=True)

        tip1, tip2, tip3 = st.columns(3)
        with tip1:
            st.markdown(
                """
                <div class="ft-card" style="text-align:center;">
                    <div style="margin-bottom:0.5rem;"><svg xmlns="http://www.w3.org/2000/svg" width="40" height="40" viewBox="0 0 24 24" fill="none" stroke="#f59e0b" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"><path d="M14.5 4h-5L7 7H4a2 2 0 0 0-2 2v9a2 2 0 0 0 2 2h16a2 2 0 0 0 2-2V9a2 2 0 0 0-2-2h-3l-2.5-3z"/><circle cx="12" cy="13" r="3"/></svg></div>
                    <div style="font-weight:700; margin-bottom:0.3rem;">Snap Your Fridge</div>
                    <div style="font-size:0.85rem; color:#94A3B8;">Take a photo of your fridge, pantry, or fruit bowl for instant analysis.</div>
                </div>
                """,
                unsafe_allow_html=True,
            )
        with tip2:
            st.markdown(
                """
                <div class="ft-card" style="text-align:center;">
                    <div style="margin-bottom:0.5rem;"><svg xmlns="http://www.w3.org/2000/svg" width="40" height="40" viewBox="0 0 24 24" fill="none" stroke="#f59e0b" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"><path d="M16 4h2a2 2 0 0 1 2 2v14a2 2 0 0 1-2 2H6a2 2 0 0 1-2-2V6a2 2 0 0 1 2-2h2"/><path d="M15 2H9a1 1 0 0 0-1 1v2a1 1 0 0 0 1 1h6a1 1 0 0 0 1-1V3a1 1 0 0 0-1-1z"/><path d="M12 11v6"/><path d="M9 14h6"/></svg></div>
                    <div style="font-weight:700; margin-bottom:0.3rem;">Get Your Triage</div>
                    <div style="font-size:0.85rem; color:#94A3B8;">AI categorizes items by urgency — rescue tonight, stable, or compost.</div>
                </div>
                """,
                unsafe_allow_html=True,
            )
        with tip3:
            st.markdown(
                """
                <div class="ft-card" style="text-align:center;">
                    <div style="margin-bottom:0.5rem;"><svg xmlns="http://www.w3.org/2000/svg" width="40" height="40" viewBox="0 0 24 24" fill="none" stroke="#f59e0b" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"><path d="M3 2v7c0 1.1.9 2 2 2h4a2 2 0 0 0 2-2V2"/><path d="M7 2v20"/><path d="M21 15V2v0a5 5 0 0 0-5 5v6c0 1.1.9 2 2 2h3Zm0 0v7"/></svg></div>
                    <div style="font-weight:700; margin-bottom:0.3rem;">Cook to Rescue</div>
                    <div style="font-size:0.85rem; color:#94A3B8;">Get a personalized rescue recipe that prioritizes at-risk ingredients.</div>
                </div>
                """,
                unsafe_allow_html=True,
            )

        # Food waste facts
        st.markdown("<br>", unsafe_allow_html=True)
        st.markdown(
            f"""
            <div class="ft-card" style="text-align:center; padding:1.5rem;">
                <div style="font-size:0.85rem; color:#94A3B8; line-height:1.6; display: flex; align-items: center; justify-content: center; gap: 8px;">
                    <svg xmlns="http://www.w3.org/2000/svg" width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="#f59e0b" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M15 14c.2-1 .7-1.7 1.5-2.5 1-.9 1.5-2.2 1.5-3.5A6 6 0 0 0 6 8c0 1 .2 2.2 1.5 3.5.7.9 1.3 1.5 1.5 2.5"/><path d="M9 18h6"/><path d="M10 22h4"/></svg>
                    <strong>Did you know?</strong> {random.choice(FOOD_WASTE_FACTS)}
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

    # Footer
    render_footer()


if __name__ == "__main__":
    main()