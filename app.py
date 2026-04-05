import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import joblib
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from database import init_db, save_prediction, get_all_predictions, get_last_5, get_stats, delete_prediction, update_threat_label
from gemini_agent import get_ai_explanation

import re

st.set_page_config(
    page_title="BorderScan — Threat Intelligence System",
    page_icon="🛡️",
    layout="wide",
    initial_sidebar_state="expanded"
)

def _md_to_html(text):
    text = re.sub(r'\*\*(.+?)\*\*', r'<strong>\1</strong>', text)
    text = re.sub(r'\*(.+?)\*',     r'<em>\1</em>',         text)
    text = text.replace('\n', '<br>')
    return text
    

init_db()

@st.cache_resource
def load_models():
    m = joblib.load('model.pkl')
    lew = joblib.load('le_weather.pkl')
    lez = joblib.load('le_zone.pkl')
    f   = joblib.load('features.pkl')
    exp = joblib.load('explainer.pkl')
    return m, lew, lez, f, exp

model, le_weather, le_zone, features, explainer = load_models()

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap');

html, body, [class*="css"] {
    font-family: 'Inter', sans-serif;
}

.stApp {
    background-color: #F0F4F8;
}

/* ── Header ── */
.main-header {
    background: linear-gradient(135deg, #1B4F8A 0%, #0D3060 100%);
    padding: 18px 32px;
    border-radius: 12px;
    margin-bottom: 24px;
    display: flex;
    align-items: center;
    justify-content: space-between;
    box-shadow: 0 4px 16px rgba(27,79,138,0.18);
}
.header-left { display: flex; align-items: center; gap: 16px; }
.header-title {
    color: white;
    font-size: 24px;
    font-weight: 700;
    margin: 0;
    letter-spacing: 0.5px;
}
.header-sub {
    color: #A8C4E0;
    font-size: 12px;
    margin-top: 2px;
    letter-spacing: 1.5px;
    text-transform: uppercase;
}
.status-dot {
    display: flex;
    align-items: center;
    gap: 8px;
    background: rgba(255,255,255,0.1);
    padding: 6px 14px;
    border-radius: 20px;
    color: #6EE7B7;
    font-size: 13px;
    font-weight: 500;
}
.status-indicator {
    width: 8px; height: 8px;
    background: #6EE7B7;
    border-radius: 50%;
    animation: pulse 2s infinite;
}
@keyframes pulse {
    0%   { box-shadow: 0 0 0 0 rgba(110,231,183,0.6); }
    70%  { box-shadow: 0 0 0 6px rgba(110,231,183,0); }
    100% { box-shadow: 0 0 0 0 rgba(110,231,183,0); }
}

/* ── Metric Cards ── */
.metric-row { display: flex; gap: 16px; margin-bottom: 24px; }
.metric-card {
    flex: 1;
    background: white;
    border-radius: 10px;
    padding: 16px 20px;
    border-left: 4px solid #1B4F8A;
    box-shadow: 0 2px 8px rgba(0,0,0,0.06);
}
.metric-card.high  { border-left-color: #DC2626; }
.metric-card.med   { border-left-color: #D97706; }
.metric-card.low   { border-left-color: #4A5E3A; }
.metric-card.total { border-left-color: #1B4F8A; }
.metric-label {
    font-size: 11px;
    font-weight: 600;
    color: #6B7280;
    text-transform: uppercase;
    letter-spacing: 1px;
    margin-bottom: 6px;
}
.metric-value {
    font-size: 28px;
    font-weight: 700;
    color: #111827;
    line-height: 1;
}
.metric-sub { font-size: 12px; color: #9CA3AF; margin-top: 4px; }

/* ── Section Headers ── */
.section-header {
    display: flex;
    align-items: center;
    gap: 10px;
    background: #1B4F8A;
    color: white;
    padding: 8px 16px;
    border-radius: 6px;
    font-size: 12px;
    font-weight: 600;
    letter-spacing: 1.5px;
    text-transform: uppercase;
    margin-bottom: 16px;
    margin-top: 8px;
}

/* ── Input Panel ── */
.input-panel {
    background: white;
    border-radius: 10px;
    padding: 20px;
    box-shadow: 0 2px 8px rgba(0,0,0,0.06);
    margin-bottom: 16px;
}

/* ── Threat Banners ── */
.threat-banner-high {
    background: linear-gradient(135deg, #DC2626, #991B1B);
    color: white;
    padding: 20px 28px;
    border-radius: 10px;
    margin: 16px 0;
    box-shadow: 0 4px 16px rgba(220,38,38,0.3);
}
.threat-banner-medium {
    background: linear-gradient(135deg, #D97706, #92400E);
    color: white;
    padding: 20px 28px;
    border-radius: 10px;
    margin: 16px 0;
    box-shadow: 0 4px 16px rgba(217,119,6,0.3);
}
.threat-banner-low {
    background: linear-gradient(135deg, #4A5E3A, #2D3B23);
    color: white;
    padding: 20px 28px;
    border-radius: 10px;
    margin: 16px 0;
    box-shadow: 0 4px 16px rgba(74,94,58,0.25);
}
.threat-level-text {
    font-size: 28px;
    font-weight: 700;
    letter-spacing: 2px;
    margin: 0;
}
.threat-sub {
    font-size: 13px;
    opacity: 0.85;
    margin-top: 4px;
    letter-spacing: 0.5px;
}
.threat-meta {
    display: flex;
    gap: 32px;
    margin-top: 14px;
    padding-top: 14px;
    border-top: 1px solid rgba(255,255,255,0.25);
}
.threat-meta-item { font-size: 13px; opacity: 0.9; }
.threat-meta-label { font-size: 10px; opacity: 0.65; text-transform: uppercase; letter-spacing: 1px; }

/* ── Anomaly Alert ── */
.anomaly-alert {
    background: #FEF2F2;
    border: 2px solid #DC2626;
    border-radius: 8px;
    padding: 12px 18px;
    color: #991B1B;
    font-weight: 600;
    font-size: 14px;
    margin-bottom: 20px;
    display: flex;
    align-items: center;
    gap: 10px;
}

/* ── Intelligence Report ── */
.intel-report {
    background: white;
    border: 1px solid #E5E7EB;
    border-radius: 10px;
    overflow: hidden;
    margin-top: 16px;
    box-shadow: 0 2px 8px rgba(0,0,0,0.06);
}
.intel-report-header {
    background: #1B4F8A;
    color: white;
    padding: 10px 18px;
    font-size: 11px;
    font-weight: 600;
    letter-spacing: 1.5px;
    text-transform: uppercase;
    display: flex;
    justify-content: space-between;
    align-items: center;
}
.intel-report-body {
    padding: 18px 20px;
    font-size: 14px;
    color: #1F2937;
    line-height: 1.75;
}
.intel-source {
    background: #F0F9FF;
    border-top: 1px solid #E0F2FE;
    padding: 8px 18px;
    font-size: 11px;
    color: #0369A1;
    font-weight: 500;
}

/* ── Chart Panels ── */
.chart-panel {
    background: white;
    border-radius: 10px;
    padding: 20px;
    box-shadow: 0 2px 8px rgba(0,0,0,0.06);
    margin-bottom: 16px;
}
.chart-title {
    font-size: 13px;
    font-weight: 600;
    color: #374151;
    margin-bottom: 14px;
    padding-bottom: 10px;
    border-bottom: 2px solid #F3F4F6;
    text-transform: uppercase;
    letter-spacing: 0.8px;
}

/* ── Sidebar ── */
.sidebar-section {
    background: white;
    border-radius: 8px;
    padding: 14px;
    margin-bottom: 14px;
    border-left: 3px solid #1B4F8A;
}
.sidebar-title {
    font-size: 10px;
    font-weight: 700;
    color: #6B7280;
    text-transform: uppercase;
    letter-spacing: 1.2px;
    margin-bottom: 10px;
}
.sidebar-item {
    font-size: 12px;
    color: #374151;
    padding: 3px 0;
}
.sidebar-badge {
    display: inline-block;
    background: #EFF6FF;
    color: #1D4ED8;
    font-size: 10px;
    font-weight: 600;
    padding: 2px 8px;
    border-radius: 4px;
    margin-top: 6px;
}

/* ── Tabs ── */
.stTabs [data-baseweb="tab-list"] {
    background: white;
    border-radius: 8px;
    padding: 4px;
    box-shadow: 0 2px 6px rgba(0,0,0,0.06);
    gap: 4px;
}
.stTabs [data-baseweb="tab"] {
    border-radius: 6px;
    font-weight: 500;
    font-size: 14px;
    padding: 8px 20px;
    color: #6B7280;
}
.stTabs [aria-selected="true"] {
    background: #1B4F8A !important;
    color: white !important;
}

/* ── Buttons ── */
.stButton > button {
    background: linear-gradient(135deg, #1B4F8A, #0D3060) !important;
    color: white !important;
    border: none !important;
    border-radius: 8px !important;
    font-weight: 600 !important;
    font-size: 15px !important;
    padding: 12px 0 !important;
    letter-spacing: 0.5px !important;
    box-shadow: 0 4px 12px rgba(27,79,138,0.3) !important;
    transition: all 0.2s !important;
}
.stButton > button:hover {
    box-shadow: 0 6px 16px rgba(27,79,138,0.4) !important;
    transform: translateY(-1px) !important;
}

/* ── Sliders ── */
.stSlider [data-baseweb="slider"] { accent-color: #1B4F8A; }

/* ── Dataframe ── */
.stDataFrame { border-radius: 8px; overflow: hidden; }

/* 1. Hide the Main Menu (Hamburger) */
    #MainMenu { visibility: hidden; }
    
    /* 2. Hide the Footer */
    footer { visibility: hidden; }

    /* 3. INSTEAD of hiding 'header', only hide the top decoration line */
    header[data-testid="stHeader"] {
        background: rgba(0,0,0,0); /* Makes it transparent */
    }

    /* 4. Ensure the sidebar button remains visible and clickable */
    button[kind="headerNoPadding"] {
        visibility: visible !important;
    }

    /* 1. Hide the 'Close' button inside the sidebar */
    /* ── Sidebar fixed width ── */
    section[data-testid="stSidebar"] {
        min-width: 260px !important;
        max-width: 260px !important;
    }

    /* ── Hide Streamlit branding ── */
    #MainMenu { visibility: hidden; }
    footer { visibility: hidden; }
    header { visibility: hidden; }

    /* 3. Ensure the sidebar cannot be collapsed by the user */
    section[data-testid="stSidebar"] {
        min-width: 300px !important;
        max-width: 300px !important;
    }
</style>
""", unsafe_allow_html=True)

# ── SIDEBAR ──
with st.sidebar:
    st.markdown("""
    <div style="text-align:center; padding: 16px 0 24px 0;">
        <svg width="72" height="72" viewBox="0 0 72 72" fill="none" xmlns="http://www.w3.org/2000/svg">
            <defs>
                <linearGradient id="shieldGrad" x1="0" y1="0" x2="0" y2="1">
                    <stop offset="0%" stop-color="#1B4F8A"/>
                    <stop offset="100%" stop-color="#0D3060"/>
                </linearGradient>
            </defs>
            <path d="M36 4 L62 14 L62 36 C62 52 50 63 36 68 C22 63 10 52 10 36 L10 14 Z" fill="url(#shieldGrad)" stroke="#2563EB" stroke-width="1"/>
            <path d="M36 12 L55 20 L55 36 C55 48 46 57 36 61 C26 57 17 48 17 36 L17 20 Z" fill="none" stroke="rgba(255,255,255,0.15)" stroke-width="1"/>
            <circle cx="36" cy="37" r="11" fill="none" stroke="rgba(255,255,255,0.9)" stroke-width="1.2"/>
            <line x1="36" y1="22" x2="36" y2="30" stroke="rgba(255,255,255,0.7)" stroke-width="1.2" stroke-linecap="round"/>
            <line x1="36" y1="44" x2="36" y2="52" stroke="rgba(255,255,255,0.7)" stroke-width="1.2" stroke-linecap="round"/>
            <line x1="21" y1="37" x2="29" y2="37" stroke="rgba(255,255,255,0.7)" stroke-width="1.2" stroke-linecap="round"/>
            <line x1="43" y1="37" x2="51" y2="37" stroke="rgba(255,255,255,0.7)" stroke-width="1.2" stroke-linecap="round"/>
            <circle cx="36" cy="37" r="2.5" fill="white"/>
            <line x1="28" y1="19" x2="44" y2="19" stroke="rgba(255,255,255,0.3)" stroke-width="0.8"/>
        </svg>
        <div style="font-size:14px;font-weight:700;color:#1B4F8A;letter-spacing:3px;margin-top:8px;">BORDERSCAN</div>
        <div style="font-size:9px;color:#9CA3AF;letter-spacing:3px;margin-top:3px;">THREAT INTELLIGENCE</div>
        <div style="width:40px;height:1px;background:linear-gradient(to right,transparent,#1B4F8A,transparent);margin:8px auto 0 auto;"></div>
    </div>
    """, unsafe_allow_html=True)

    stats, _, _ = get_stats()
    total = sum(stats.values()) if stats else 0
    high  = stats.get('HIGH',   0) if stats else 0
    med   = stats.get('MEDIUM', 0) if stats else 0
    low   = stats.get('LOW',    0) if stats else 0

    st.markdown(f"""
    <div class="sidebar-section">
        <div class="sidebar-title">Live System Stats</div>
        <div class="sidebar-item">Total Scans &nbsp;<strong>{total}</strong></div>
        <div class="sidebar-item" style="color:#DC2626">HIGH Threats &nbsp;<strong>{high}</strong></div>
        <div class="sidebar-item" style="color:#D97706">MEDIUM Threats &nbsp;<strong>{med}</strong></div>
        <div class="sidebar-item" style="color:#4A5E3A">LOW Threats &nbsp;<strong>{low}</strong></div>
    </div>
    <div class="sidebar-section">
        <div class="sidebar-title">System Configuration</div>
        <div class="sidebar-item">ML Model: Random Forest</div>
        <div class="sidebar-item">Explainability: SHAP</div>
        <div class="sidebar-item">AI Agent: Ollama Gemma3</div>
        <div class="sidebar-item">Database: SQLite</div>
        <div class="sidebar-badge">v1.0 — ACTIVE</div>
    </div>
    <div class="sidebar-section">
        <div class="sidebar-title">Monitored Zones</div>
        <div class="sidebar-item">&#128309; Zone A &mdash; High Priority</div>
        <div class="sidebar-item">&#128993; Zone B &mdash; Medium Priority</div>
        <div class="sidebar-item">&#128994; Zone C &mdash; Standard</div>
        <div class="sidebar-item">&#128994; Zone D &mdash; Standard</div>
    </div>
    """, unsafe_allow_html=True)

    from datetime import datetime
    st.caption(f"Last updated: {datetime.now().strftime('%d %b %Y, %I:%M %p')}")

# ── HEADER ──
st.markdown(f"""
<div class="main-header">
    <div class="header-left">
        <div style="font-size:36px;">🛡️</div>
        <div>
            <div class="header-title">BorderScan Threat Intelligence System</div>
            <div class="header-sub">AI-Powered Border Security &nbsp;|&nbsp; ML Classification &nbsp;|&nbsp; Real-Time Analysis</div>
        </div>
    </div>
    <div class="status-dot">
        <div class="status-indicator"></div>
        SYSTEM ACTIVE
    </div>
</div>
""", unsafe_allow_html=True)

# ── TOP METRIC CARDS ──
st.markdown(f"""
<div class="metric-row">
    <div class="metric-card total">
        <div class="metric-label">Total Scans</div>
        <div class="metric-value">{total}</div>
        <div class="metric-sub">All time predictions</div>
    </div>
    <div class="metric-card high">
        <div class="metric-label">High Threats</div>
        <div class="metric-value">{high}</div>
        <div class="metric-sub">Immediate action required</div>
    </div>
    <div class="metric-card med">
        <div class="metric-label">Medium Threats</div>
        <div class="metric-value">{med}</div>
        <div class="metric-sub">Under surveillance</div>
    </div>
    <div class="metric-card low">
        <div class="metric-label">Low Threats</div>
        <div class="metric-value">{low}</div>
        <div class="metric-sub">Standard monitoring</div>
    </div>
</div>
""", unsafe_allow_html=True)

# ── TABS ──
tab1, tab2, tab3, tab4 = st.tabs([
    "🔍  Threat Analysis",
    "📊  Analytics Dashboard",
    "📋  Prediction History",
    "🤖  AI Assistant"
])

# ════════════════════════════════════════
# TAB 1 — PREDICT
# ════════════════════════════════════════
with tab1:
    col1, col2 = st.columns(2, gap="large")

    # ════════════════════════════════════════
    # YOLO IMAGE UPLOAD SECTION (Tab 1 — Top)
    # ════════════════════════════════════════
    with st.expander("📷  [Optional] Upload Border Camera Image — Auto-fill via AI Vision", expanded=False):
        st.markdown("""
        <div style="background:#EFF6FF; border-left:4px solid #1B4F8A; padding:10px 16px;
                    border-radius:6px; font-size:13px; color:#1E3A5F; margin-bottom:12px;">
            Upload a border camera image. YOLOv8 will detect persons and equipment,
            then auto-fill the <strong>Group Size</strong> and <strong>Carrying Equipment</strong>
            sliders below. You can still adjust them manually before analysing.
        </div>
        """, unsafe_allow_html=True)

        uploaded_img = st.file_uploader(
            "Choose a border camera image",
            type=['jpg', 'jpeg', 'png', 'bmp', 'webp'],
            help="Supported formats: JPG, PNG, BMP, WEBP"
        )

        if uploaded_img is not None:
            from yolo_detector import save_uploaded_image, run_detection, get_detection_summary

            col_orig, col_annot = st.columns(2, gap="medium")

            with col_orig:
                st.markdown("**Original Image**")
                st.image(uploaded_img, use_container_width=True)

            with st.spinner("🔍 YOLOv8 scanning image..."):
                saved_path = save_uploaded_image(uploaded_img)
                det_result = run_detection(saved_path)

            with col_annot:
                st.markdown("**Detected Objects**")
                if det_result['annotated_image'] is not None:
                    st.image(det_result['annotated_image'], use_container_width=True)
                else:
                    st.warning("Could not generate annotated image.")

            # ── DETECTION SUMMARY ──
            summary = get_detection_summary(det_result)
            if det_result['error']:
                st.error(summary)
            else:
                persons = det_result['person_count']
                equip   = det_result['carrying_equipment']

                st.markdown(f"""
                <div style="background:white; border:1px solid #E5E7EB; border-radius:8px;
                            padding:14px 20px; margin-top:10px; box-shadow:0 2px 6px rgba(0,0,0,0.05);">
                    <div style="font-size:11px; font-weight:700; color:#6B7280;
                                text-transform:uppercase; letter-spacing:1px; margin-bottom:8px;">
                        YOLOv8 Detection Results
                    </div>
                    <div style="display:flex; gap:32px;">
                        <div>
                            <div style="font-size:11px; color:#9CA3AF;">Persons Detected</div>
                            <div style="font-size:24px; font-weight:700; color:#1B4F8A;">{persons}</div>
                        </div>
                        <div>
                            <div style="font-size:11px; color:#9CA3AF;">Equipment Found</div>
                            <div style="font-size:24px; font-weight:700;
                                        color:{'#DC2626' if equip else '#4A5E3A'};">
                                {'YES ⚠️' if equip else 'NO ✅'}
                            </div>
                        </div>
                        <div style="flex:1;">
                            <div style="font-size:11px; color:#9CA3AF;">Objects Detected</div>
                            <div style="font-size:13px; color:#374151; margin-top:2px;">
                                {', '.join(det_result['all_objects']) if det_result['all_objects'] else 'None'}
                            </div>
                        </div>
                    </div>
                    {f'<div style="margin-top:10px; font-size:12px; color:#D97706; font-weight:600;">⚠️ Equipment identified: {", ".join(det_result["equipment_found"])}</div>' if det_result['equipment_found'] else ''}
                </div>
                """, unsafe_allow_html=True)

                # ── AUTO-FILL SESSION STATE ──
                st.session_state['yolo_group_size']    = min(persons, 30) if persons > 0 else 1
                st.session_state['yolo_carrying_equip']= equip

                st.success(f"✅ Auto-fill ready — Group Size set to **{min(persons,30) if persons > 0 else 1}**, "
                           f"Equipment set to **{'Yes' if equip else 'No'}**. "
                           f"Adjust sliders below if needed, then click Analyse Threat.")

    st.divider()
    
    with col1:
        st.markdown('<div class="section-header">👤 Personnel & Movement Data</div>', unsafe_allow_html=True)
        with st.container():
            group_size     = st.slider("Group Size (individuals)", 1, 30,
                                       st.session_state.get('yolo_group_size', 1))
            movement_speed = st.slider("Movement Speed (km/h)", 0.5, 15.0, 0.5)
            crossing_freq  = st.slider("Crossing Frequency (times)", 1, 20, 1)
            prior_incidents= st.slider("Prior Incidents in Zone", 0, 10, 0)

    with col2:
        st.markdown('<div class="section-header">🌍 Environmental & Location Data</div>', unsafe_allow_html=True)
        with st.container():
            time_of_day    = st.slider("Time of Incident (24hr format)", 0, 23, 4,
                                       help="0 = midnight, 12 = noon, 22+ = night")
            weather        = st.selectbox("Weather Condition",
                                          ['clear','foggy','rainy','stormy'])
            zone           = st.selectbox("Location Zone",
                                          ['Zone_A','Zone_B','Zone_C','Zone_D'])
            carrying_equip = st.radio("Carrying Equipment / Suspicious Items?",
                                      [0, 1],
                                      index=st.session_state.get('yolo_carrying_equip', 0),
                                      format_func=lambda x: "✅ Yes — Equipment Detected" if x else "❌ No Equipment")

    st.divider()
    analyse_clicked = st.button("🔍  ANALYSE THREAT", type="primary", use_container_width=True)

    if analyse_clicked:
        inputs = {
            'time_of_day':        time_of_day,
            'group_size':         group_size,
            'movement_speed':     movement_speed,
            'crossing_frequency': crossing_freq,
            'weather_condition':  weather,
            'location_zone':      zone,
            'carrying_equipment': carrying_equip,
            'prior_incidents':    prior_incidents
        }

        input_df = pd.DataFrame([{
            'time_of_day':        time_of_day,
            'group_size':         group_size,
            'movement_speed':     movement_speed,
            'crossing_frequency': crossing_freq,
            'carrying_equipment': carrying_equip,
            'prior_incidents':    prior_incidents,
            'weather_encoded':    le_weather.transform([weather])[0],
            'zone_encoded':       le_zone.transform([zone])[0]
        }])[features]

        prediction = model.predict(input_df)[0]
        proba      = model.predict_proba(input_df)[0]
        confidence = round(max(proba) * 100, 2)
        last_5     = get_last_5()

        save_prediction(inputs, prediction, confidence)

        is_night   = time_of_day >= 22 or time_of_day <= 5
        time_label = f"{time_of_day:02d}:00 — {'Night Operations' if is_night else 'Daytime'}"

        if prediction == "HIGH":
            banner_class = "threat-banner-high"
            icon = "🔴"
            threat_desc = "IMMEDIATE RESPONSE REQUIRED"
        elif prediction == "MEDIUM":
            banner_class = "threat-banner-medium"
            icon = "🟡"
            threat_desc = "ELEVATED SURVEILLANCE REQUIRED"
        else:
            banner_class = "threat-banner-low"
            icon = "🟢"
            threat_desc = "STANDARD MONITORING PROTOCOL"

        st.markdown(f"""
        <div class="{banner_class}">
            <div class="threat-level-text">{icon} &nbsp; {prediction} THREAT DETECTED</div>
            <div class="threat-sub">{threat_desc}</div>
            <div class="threat-meta">
                <div class="threat-meta-item">
                    <div class="threat-meta-label">Confidence</div>
                    <strong>{confidence}%</strong>
                </div>
                <div class="threat-meta-item">
                    <div class="threat-meta-label">Zone</div>
                    <strong>{zone}</strong>
                </div>
                <div class="threat-meta-item">
                    <div class="threat-meta-label">Time</div>
                    <strong>{time_label}</strong>
                </div>
                <div class="threat-meta-item">
                    <div class="threat-meta-label">Group Size</div>
                    <strong>{group_size} individuals</strong>
                </div>
                <div class="threat-meta-item">
                    <div class="threat-meta-label">Weather</div>
                    <strong>{weather.title()}</strong>
                </div>
            </div>
        </div>
        """, unsafe_allow_html=True)

        # --- WOW FACTOR #3: SHAP EXPLAINABILITY (STABLE LOGIC) ---
        st.subheader("📊 Why this threat level? (Model Explainability)")
        with st.spinner("Calculating feature impact..."):
            import shap
            import matplotlib.pyplot as plt
            import numpy as np

            try:
                # 1. Load the explainer
                explainer = joblib.load('explainer.pkl')
                
                # 2. Get SHAP values
                raw_vals = explainer.shap_values(input_df)
                
                # 3. Identify Class Index
                class_names = list(model.classes_)
                target_idx = class_names.index(prediction)

                # 4. Extract Values based on SHAP Output Shape
                # Logic: If it's a list, pick by index. If it's a 3D array, pick by last axis.
                if isinstance(raw_vals, list):
                    # List of [1, 8] arrays
                    v = raw_vals[target_idx]
                elif len(raw_vals.shape) == 3:
                    # Array of shape [1, 8, 3]
                    v = raw_vals[0, :, target_idx]
                else:
                    # Array of shape [1, 8]
                    v = raw_vals

                # 5. Flatten for Explanation Object
                final_values = np.array(v).flatten()
                final_data = np.array(input_df.values).flatten()
                
                # Handle base values (expected_value)
                if isinstance(explainer.expected_value, (list, np.ndarray)):
                    base_val = explainer.expected_value[target_idx]
                else:
                    base_val = explainer.expected_value

                # 6. Create Explanation Object
                exp = shap.Explanation(
                    values=final_values, 
                    base_values=float(base_val),
                    data=None,
                    feature_names=features 
                )

                # 7. Plot
                fig, ax = plt.subplots(figsize=(10, 5))
                shap.plots.bar(exp, show=False)
                plt.title(f"SHAP Analysis: Factors driving '{prediction}' Rating")
                plt.tight_layout()
                st.pyplot(fig)

            except Exception as e:
                st.error(f"SHAP Library Error: {e}")

        # ── AI INTELLIGENCE REPORT ──
        st.markdown('<div class="section-header">🤖 AI Intelligence Report</div>',
                    unsafe_allow_html=True)
        with st.spinner("AI Agent compiling situational intelligence..."):
            explanation, source = get_ai_explanation(inputs, prediction, confidence, last_5)
            source_label = "Ollama Gemma2 — Local AI" if source == "ollama" else "Rule-Based Intelligence Engine"
            source_color = "#059669" if source == "ollama" else "#6B7280"

        st.markdown(f"""
        <div class="intel-report">
            <div class="intel-report-header">
                <span>📋 &nbsp; FIELD INTELLIGENCE REPORT</span>
                <span style="font-size:10px; opacity:0.7;">
                    {zone} &nbsp;|&nbsp; {time_of_day:02d}:00 HRS &nbsp;|&nbsp; {prediction} THREAT
                </span>
            </div>
            <div class="intel-report-body">{_md_to_html(explanation)}</div>
            <div class="intel-source">
                ⚡ Analysis Source: &nbsp;
                <span style="color:{source_color}; font-weight:600;">{source_label}</span>
            </div>
        </div>
        """, unsafe_allow_html=True)

# ════════════════════════════════════════
# TAB 2 — ANALYTICS
# ════════════════════════════════════════
with tab2:
    st.markdown('<div class="section-header">📊 Threat Analytics Dashboard</div>', unsafe_allow_html=True)
    stats, zone_data, time_data = get_stats()

    if not stats:
        st.info("No data yet. Run predictions in the Threat Analysis tab first.")
    else:
        total = sum(stats.values())
        c1, c2, c3, c4 = st.columns(4)
        c1.metric("Total Scans", total)
        c2.metric("HIGH Threats", stats.get('HIGH', 0))
        c3.metric("MEDIUM Threats", stats.get('MEDIUM', 0))
        c4.metric("LOW Threats", stats.get('LOW', 0))

        st.divider()
        col_a, col_b = st.columns(2, gap="large")

        with col_a:
            st.markdown('<div class="chart-title">Threat Level Distribution</div>', unsafe_allow_html=True)
            color_map = {'HIGH':'#DC2626','MEDIUM':'#D97706','LOW':'#4A5E3A'}
            color_list = [color_map.get(l,'#6B7280') for l in stats.keys()]
            fig1 = go.Figure(data=[go.Pie(
                labels=list(stats.keys()),
                values=list(stats.values()),
                marker_colors=color_list,
                hole=0.45,
                textinfo='label+percent'
            )])
            fig1.update_layout(height=300, margin=dict(t=20,b=20,l=0,r=0), showlegend=False)
            st.plotly_chart(fig1, use_container_width=True)

        with col_b:
            st.markdown('<div class="chart-title">Threats by Zone</div>', unsafe_allow_html=True)
            if zone_data:
                zdf = pd.DataFrame(zone_data, columns=['Zone','Threat','Count'])
                cmap = {'HIGH':'#DC2626','MEDIUM':'#D97706','LOW':'#4A5E3A'}
                fig2 = px.bar(zdf, x='Zone', y='Count', color='Threat', color_discrete_map=cmap, barmode='group')
                fig2.update_layout(height=300, margin=dict(t=10,b=10,l=0,r=0))
                st.plotly_chart(fig2, use_container_width=True)

        st.divider()
        st.markdown('<div class="chart-title">Threat Activity by Hour of Day</div>', unsafe_allow_html=True)
        if time_data:
            tdf = pd.DataFrame(time_data, columns=['Hour','Threat','Count'])
            cmap = {'HIGH':'#DC2626','MEDIUM':'#D97706','LOW':'#4A5E3A'}
            fig3 = px.line(tdf, x='Hour', y='Count', color='Threat', color_discrete_map=cmap, markers=True)
            fig3.update_layout(height=300, xaxis_title="Hour of Day (0–23)")
            st.plotly_chart(fig3, use_container_width=True)

        st.divider()
        st.markdown('<div class="chart-title">Zone Risk Heatmap</div>',
                    unsafe_allow_html=True)
        from heatmap import build_zone_heatmap
        st.plotly_chart(build_zone_heatmap(), use_container_width=True)
        st.caption("Risk score = HIGH×3 + MEDIUM×2 + LOW×1 — darker red = higher risk zone")

        # ── GLOBAL SHAP SECTION (NOW PROPERLY INDENTED) ──
        st.divider()
        st.markdown('<div class="chart-title">Global Feature Importance — SHAP</div>', unsafe_allow_html=True)
        
        try:
            import shap
            import matplotlib.pyplot as plt

            df_raw = pd.read_csv('border_data.csv')
            df_raw['weather_encoded'] = le_weather.transform(df_raw['weather_condition'])
            df_raw['zone_encoded'] = le_zone.transform(df_raw['location_zone'])
            X_sample = df_raw[features].sample(100, random_state=42)

            shap_vals = explainer.shap_values(X_sample)
            # Logic to calculate mean absolute SHAP across classes
            mean_shap = np.mean([np.abs(shap_vals[i]).mean(axis=0) for i in range(len(shap_vals))], axis=0)
            sorted_idx = np.argsort(mean_shap)

            fig_s, ax_s = plt.subplots(figsize=(10, 4))
            ax_s.barh([features[i] for i in sorted_idx], mean_shap[sorted_idx], color='#1B4F8A', height=0.6)
            ax_s.set_title("Global Feature Impact on Threat Classification", fontweight='bold')
            plt.tight_layout()
            
            st.pyplot(fig_s)
            plt.close(fig_s)
            st.caption("Higher bar = stronger influence on threat level prediction")
            
        except Exception as e:
            st.image("feature_importance.png", caption="Global Feature Importance")

# ════════════════════════════════════════
# TAB 3 — HISTORY
# ════════════════════════════════════════
with tab3:
    st.markdown('<div class="section-header">📋 Prediction History Log</div>',
                unsafe_allow_html=True)
    rows = get_all_predictions()

    if not rows:
        st.info("No predictions logged yet.")
    else:
        df_hist = pd.DataFrame(rows, columns=[
            'ID','Timestamp','Time','Group Size','Speed',
            'Crossing Freq','Weather','Zone','Equipment',
            'Prior Incidents','Threat','Confidence'
        ])

        df_hist.index = df_hist.index + 1

        col_f1, col_f2, col_f3 = st.columns(3)
        with col_f1:
            filter_threat = st.selectbox("Filter by Threat Level",
                                         ['All','HIGH','MEDIUM','LOW'])
        with col_f2:
            filter_zone = st.selectbox("Filter by Zone",
                                       ['All','Zone_A','Zone_B','Zone_C','Zone_D'])
        with col_f3:
            filter_weather = st.selectbox("Filter by Weather",
                                          ['All','clear','foggy','rainy','stormy'])

        if filter_threat  != 'All': df_hist = df_hist[df_hist['Threat']  == filter_threat]
        if filter_zone    != 'All': df_hist = df_hist[df_hist['Zone']    == filter_zone]
        if filter_weather != 'All': df_hist = df_hist[df_hist['Weather'] == filter_weather]

        def colour_threat(val):
            if val == 'HIGH':   return 'background-color:#FEE2E2; color:#991B1B; font-weight:600'
            if val == 'MEDIUM': return 'background-color:#FEF3C7; color:#92400E; font-weight:600'
            if val == 'LOW':    return 'background-color:#D1FAE5; color:#065F46; font-weight:600'
            return ''

        styled = df_hist.style.map(colour_threat, subset=['Threat'])
        st.dataframe(styled, use_container_width=True, height=500)


        st.divider()
        col_del1, col_del2, col_del3 = st.columns([1, 1, 2])
        with col_del1:
            del_id = st.number_input("Delete by ID", min_value=1, step=1, label_visibility="visible")
        with col_del2:
            st.write("")
            st.write("")
            if st.button(" Delete Record", type="secondary"):
                delete_prediction(int(del_id))
                st.success(f"Record ID {int(del_id)} deleted successfully.")
                st.rerun()

        col_s1, col_s2 = st.columns(2)
        col_s1.caption(f"Showing {len(df_hist)} of {len(rows)} total records")
        with col_s2:
            csv = df_hist.to_csv(index=False).encode('utf-8')
            st.download_button("⬇️ Export to CSV", csv,
                               "threat_history.csv", "text/csv",
                               use_container_width=True)

with tab4:
    st.markdown('<div class="section-header">🤖 BorderScan AI Assistant</div>',
                unsafe_allow_html=True)

    st.markdown("""
    <div style="background:white; border-radius:10px; padding:16px; 
                border:1px solid #E5E7EB; margin-bottom:16px;
                box-shadow:0 2px 8px rgba(0,0,0,0.06);">
        <div style="font-size:13px; color:#374151; line-height:1.7;">
            Ask me anything about your border threat data. Examples:<br>
            <span style="color:#1B4F8A">→ "Which zone has the most HIGH threats?"</span><br>
            <span style="color:#1B4F8A">→ "What time of day is most dangerous?"</span><br>
            <span style="color:#1B4F8A">→ "Give me a security summary"</span><br>
            <span style="color:#1B4F8A">→ "How many total detections today?"</span>
        </div>
    </div>
    """, unsafe_allow_html=True)

    from chatbot import ask_chatbot

    if 'chat_history' not in st.session_state:
        st.session_state.chat_history = []

    for msg in st.session_state.chat_history:
        if msg['role'] == 'user':
            st.markdown(f"""
            <div style="display:flex; justify-content:flex-end; margin:8px 0;">
                <div style="background:#1B4F8A; color:white; padding:10px 14px;
                            border-radius:12px 12px 2px 12px; max-width:70%;
                            font-size:13px; line-height:1.5;">
                    {msg['content']}
                </div>
            </div>""", unsafe_allow_html=True)
        else:
            st.markdown(f"""
            <div style="display:flex; justify-content:flex-start; margin:8px 0;">
                <div style="background:white; border:1px solid #E5E7EB; 
                            color:#1F2937; padding:10px 14px;
                            border-radius:12px 12px 12px 2px; max-width:75%;
                            font-size:13px; line-height:1.6;
                            box-shadow:0 1px 4px rgba(0,0,0,0.06);">
                    🛡️ {msg['content']}
                </div>
            </div>""", unsafe_allow_html=True)

    st.divider()
    col_inp, col_btn = st.columns([5, 1])
    with col_inp:
        user_input = st.text_input(
            "Ask BorderScan AI",
            placeholder="e.g. Which zone is most dangerous right now?",
            label_visibility="collapsed",
            key="chat_input"
        )
    with col_btn:
        send = st.button("Send", type="primary", use_container_width=True)

    if send and user_input.strip():
        st.session_state.chat_history.append({
            'role': 'user',
            'content': user_input.strip()
        })
        with st.spinner("BorderScan AI thinking..."):
            reply, _ = ask_chatbot(
                user_input.strip(),
                st.session_state.chat_history
            )
        st.session_state.chat_history.append({
            'role': 'assistant',
            'content': reply
        })
        st.rerun()

    if st.session_state.chat_history:
        if st.button(" Clear Chat ", type="secondary"):
            st.session_state.chat_history = []
            st.rerun()