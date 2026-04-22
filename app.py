import streamlit as st
import requests
import pandas as pd
import plotly.graph_objects as go
import plotly.express as px
from datetime import datetime
import time

st.set_page_config(
    page_title="AquaShield — Water Monitor",
    page_icon=None,
    layout="wide",
    initial_sidebar_state="collapsed",
)

SAFE_COLOR     = "#00E676"
MODERATE_COLOR = "#FFD600"
HAZARD_COLOR   = "#FF1744"
PRIMARY        = "#00B0FF"
ACCENT         = "#E040FB"
BG_DARK        = "#060B18"
CARD_BG        = "#0D1526"
CARD_BG2       = "#101E35"
TEXT_DIM       = "#7B93B5"

API_BASE = "http://localhost:8080"

st.markdown(f"""
<style>
  @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;600;700;900&display=swap');

  html, body, [data-testid="stAppViewContainer"] {{
    background: {BG_DARK};
    font-family: 'Inter', sans-serif;
  }}
  [data-testid="stAppViewContainer"] > .main {{
    background: {BG_DARK};
  }}
  [data-testid="block-container"] {{
    padding: 1.5rem 2rem 2rem;
  }}

  /* Header */
  .aq-header {{
    display: flex;
    align-items: center;
    gap: 14px;
    margin-bottom: 0.25rem;
  }}
  .aq-title {{
    font-size: 2.2rem;
    font-weight: 900;
    background: linear-gradient(90deg, {PRIMARY} 0%, {ACCENT} 100%);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    background-clip: text;
    letter-spacing: -1px;
    margin: 0;
  }}
  .aq-sub {{
    color: {TEXT_DIM};
    font-size: 0.82rem;
    letter-spacing: 0.06em;
    text-transform: uppercase;
    margin-bottom: 1.4rem;
  }}

  /* Status pill */
  .status-pill {{
    display: inline-flex;
    align-items: center;
    gap: 7px;
    padding: 5px 14px;
    border-radius: 999px;
    font-size: 0.78rem;
    font-weight: 700;
    letter-spacing: 0.05em;
    text-transform: uppercase;
  }}
  .pill-safe     {{ background: rgba(0,230,118,0.15); color: {SAFE_COLOR};     border: 1px solid rgba(0,230,118,0.4); }}
  .pill-moderate {{ background: rgba(255,214,0,0.12); color: {MODERATE_COLOR}; border: 1px solid rgba(255,214,0,0.4); }}
  .pill-hazard   {{ background: rgba(255,23,68,0.15);  color: {HAZARD_COLOR};  border: 1px solid rgba(255,23,68,0.45); }}

  /* HAZARD banner */
  .hazard-banner {{
    background: linear-gradient(90deg,
      rgba(255,23,68,0.22) 0%,
      rgba(255,100,0,0.22) 50%,
      rgba(255,23,68,0.22) 100%);
    border: 1.5px solid {HAZARD_COLOR};
    border-radius: 12px;
    padding: 18px 28px;
    margin-bottom: 1.6rem;
    display: flex;
    align-items: center;
    gap: 16px;
    animation: pulse-border 2s ease-in-out infinite;
  }}
  @keyframes pulse-border {{
    0%,100% {{ box-shadow: 0 0 0 0 rgba(255,23,68,0.0); }}
    50%      {{ box-shadow: 0 0 18px 4px rgba(255,23,68,0.45); }}
  }}
  .hazard-text {{ flex: 1; }}
  .hazard-title {{ color: {HAZARD_COLOR}; font-size: 1.1rem; font-weight: 800; letter-spacing: 0.04em; margin: 0; }}
  .hazard-detail {{ color: rgba(255,100,80,0.85); font-size: 0.82rem; margin: 3px 0 0; }}
  .hazard-score {{
    font-size: 2.4rem; font-weight: 900; color: {HAZARD_COLOR};
    text-shadow: 0 0 24px rgba(255,23,68,0.7);
    line-height: 1;
  }}

  /* Section headers */
  .section-title {{
    color: #FFFFFF;
    font-size: 1rem;
    font-weight: 700;
    margin: 0 0 10px;
    display: flex;
    align-items: center;
    gap: 8px;
  }}
  .section-title span {{ color: {PRIMARY}; }}

  /* Sync badge */
  .sync-badge {{
    color: {TEXT_DIM}; font-size: 0.75rem;
    display: flex; align-items: center; gap: 6px;
    margin-bottom: 1.2rem;
  }}
  .dot-live {{
    width: 7px; height: 7px; border-radius: 50%;
    background: {SAFE_COLOR};
    animation: blink 1.4s infinite;
  }}
  @keyframes blink {{
    0%,100% {{ opacity: 1; }}
    50% {{ opacity: 0.3; }}
  }}

  /* Table styling */
  [data-testid="stDataFrame"] table {{
    background: {CARD_BG2} !important;
    border-radius: 10px;
  }}
  [data-testid="stDataFrame"] th {{
    background: rgba(0,176,255,0.08) !important;
    color: {PRIMARY} !important;
    font-size: 0.75rem !important;
    font-weight: 700 !important;
    text-transform: uppercase !important;
    letter-spacing: 0.06em !important;
  }}
  [data-testid="stDataFrame"] td {{ color: #C8D8EE !important; font-size: 0.82rem !important; }}

  /* Expander */
  [data-testid="stExpander"] {{
    background: {CARD_BG} !important;
    border: 1px solid rgba(0,176,255,0.15) !important;
    border-radius: 12px !important;
  }}

  /* Buttons */
  [data-testid="stFormSubmitButton"] button {{
    background: linear-gradient(90deg, {PRIMARY}, {ACCENT}) !important;
    color: #fff !important;
    border: none !important;
    font-weight: 700 !important;
    letter-spacing: 0.04em !important;
    border-radius: 8px !important;
    width: 100% !important;
  }}

  /* Hide Streamlit chrome */
  #MainMenu, footer, header {{ visibility: hidden; }}
  .stDeployButton {{ display: none; }}
</style>
""", unsafe_allow_html=True)


def fetch_latest():
    try:
        r = requests.get(f"{API_BASE}/api/sensor-data/latest", timeout=5)
        return r.json() if r.status_code == 200 else None
    except Exception:
        return None


def fetch_history(limit=60):
    try:
        r = requests.get(f"{API_BASE}/api/sensor-data", params={"limit": limit}, timeout=5)
        return r.json() if r.status_code == 200 else []
    except Exception:
        return []


def post_reading(ph, tds, turbidity, temperature):
    try:
        r = requests.post(
            f"{API_BASE}/api/sensor-data",
            json={"ph": ph, "tds": tds, "turbidity": turbidity, "temperature": temperature},
            timeout=10,
        )
        return r.json() if r.status_code == 200 else None
    except Exception:
        return None


def level_color(level):
    return {"SAFE": SAFE_COLOR, "MODERATE": MODERATE_COLOR, "HAZARDOUS": HAZARD_COLOR}.get(level, PRIMARY)


def gauge_fig(value, label, unit, lo, hi, vmin, vmax, level):
    color = level_color(level)

    pct       = max(0.0, min(100.0, (value - vmin) / (vmax - vmin) * 100))
    remaining = 100.0 - pct
    lo_pct    = max(0.0, (lo - vmin) / (vmax - vmin) * 100)
    hi_pct    = min(100.0, (hi - vmin) / (vmax - vmin) * 100)

    zone_vals   = [lo_pct, hi_pct - lo_pct, 100.0 - hi_pct]
    zone_colors = [
        "rgba(255,60,60,0.45)",
        "rgba(0,230,118,0.45)",
        "rgba(255,60,60,0.45)",
    ]
    # drop zero-width segments so plotly rotation stays correct
    filtered = [(v, c) for v, c in zip(zone_vals, zone_colors) if v > 0]
    zone_vals_f, zone_colors_f = zip(*filtered) if filtered else ([100], ["rgba(255,60,60,0.45)"])

    fmt_val = f"{int(value)}" if value >= 100 else f"{value:.1f}"

    fig = go.Figure()

    # Outer thin ring — zone bands (red / green / red)
    fig.add_trace(go.Pie(
        values=list(zone_vals_f),
        marker=dict(
            colors=list(zone_colors_f),
            line=dict(color=CARD_BG, width=2),
        ),
        hole=0.80,
        textinfo="none",
        hoverinfo="skip",
        sort=False,
        direction="clockwise",
        rotation=90,
        domain={"x": [0, 1], "y": [0, 1]},
    ))

    # Inner thick ring — value fill
    fig.add_trace(go.Pie(
        values=[pct, remaining],
        marker=dict(
            colors=[color, "rgba(255,255,255,0.04)"],
            line=dict(width=0),
        ),
        hole=0.62,
        textinfo="none",
        hoverinfo="skip",
        sort=False,
        direction="clockwise",
        rotation=90,
        domain={"x": [0.08, 0.92], "y": [0.08, 0.92]},
    ))

    fig.update_layout(
        annotations=[
            dict(
                text=f"<b>{fmt_val}</b>",
                x=0.5, y=0.56,
                font=dict(size=30, color=color, family="Inter"),
                showarrow=False,
            ),
            dict(
                text=unit,
                x=0.5, y=0.38,
                font=dict(size=12, color=TEXT_DIM, family="Inter"),
                showarrow=False,
            ),
            dict(
                text=f"<b>{label}</b>",
                x=0.5, y=0.96,
                font=dict(size=12, color=TEXT_DIM, family="Inter"),
                showarrow=False,
            ),
        ],
        showlegend=False,
        paper_bgcolor=CARD_BG,
        plot_bgcolor=CARD_BG,
        height=220,
        margin=dict(l=8, r=8, t=8, b=8),
    )
    return fig


def risk_timeline_fig(history):
    if not history:
        return None
    df = pd.DataFrame(history)
    df["created_at"] = pd.to_datetime(df["created_at"])
    df = df.sort_values("created_at")
    colors = [level_color(lvl) for lvl in df["risk_level"]]

    fig = go.Figure()

    fig.add_hrect(y0=0, y1=40, fillcolor=SAFE_COLOR, opacity=0.04, line_width=0)
    fig.add_hrect(y0=40, y1=80, fillcolor=MODERATE_COLOR, opacity=0.04, line_width=0)
    fig.add_hrect(y0=80, y1=100, fillcolor=HAZARD_COLOR, opacity=0.06, line_width=0)

    fig.add_trace(go.Scatter(
        x=df["created_at"], y=df["risk_score"],
        mode="lines",
        name="Risk %",
        line=dict(color=PRIMARY, width=2.5, shape="spline", smoothing=1.1),
        fill="tozeroy",
        fillcolor="rgba(0,176,255,0.08)",
        showlegend=False,
    ))
    fig.add_trace(go.Scatter(
        x=df["created_at"], y=df["risk_score"],
        mode="markers",
        name="Readings",
        marker=dict(
            color=colors, size=10,
            line=dict(width=2, color=BG_DARK),
            symbol="circle",
        ),
        showlegend=False,
    ))
    fig.add_hline(
        y=80,
        line=dict(color=HAZARD_COLOR, dash="dot", width=1.8),
        annotation_text="Hazard Threshold",
        annotation_position="top left",
        annotation_font_color=HAZARD_COLOR,
        annotation_font_size=11,
    )
    fig.add_hline(
        y=40,
        line=dict(color=MODERATE_COLOR, dash="dot", width=1),
        annotation_text="Moderate",
        annotation_position="top left",
        annotation_font_color=MODERATE_COLOR,
        annotation_font_size=10,
    )
    fig.update_layout(
        title=dict(text="<b>Risk Score Over Time</b>", font=dict(color="#FFFFFF", size=14, family="Inter")),
        xaxis=dict(
            title=None, color=TEXT_DIM,
            gridcolor="rgba(123,147,181,0.1)",
            showgrid=True, zeroline=False,
        ),
        yaxis=dict(
            title="Risk %", range=[-2, 105],
            color=TEXT_DIM, gridcolor="rgba(123,147,181,0.1)",
            showgrid=True, zeroline=False,
        ),
        paper_bgcolor=CARD_BG,
        plot_bgcolor=CARD_BG,
        font=dict(family="Inter", color=TEXT_DIM),
        height=310,
        margin=dict(l=12, r=12, t=46, b=12),
    )
    return fig


def risk_donut_fig(risk_score, level):
    color = level_color(level)
    remaining = max(0, 100 - risk_score)
    fig = go.Figure(go.Pie(
        values=[risk_score, remaining],
        hole=0.72,
        marker=dict(colors=[color, "rgba(255,255,255,0.05)"]),
        textinfo="none",
        hoverinfo="skip",
        rotation=90,
    ))
    fig.update_layout(
        annotations=[dict(
            text=f"<b>{risk_score:.0f}%</b>",
            x=0.5, y=0.5, font_size=30,
            font_color=color, font_family="Inter",
            showarrow=False,
        )],
        showlegend=False,
        paper_bgcolor=CARD_BG,
        plot_bgcolor=CARD_BG,
        height=200,
        margin=dict(l=10, r=10, t=10, b=10),
    )
    return fig


def param_bar_fig(history):
    if not history:
        return None
    df = pd.DataFrame(history[:20]).iloc[::-1]
    fig = go.Figure()
    for param, color, label in [
        ("ph", "#00B0FF", "pH"),
        ("tds", "#E040FB", "TDS /100"),
        ("turbidity", "#FFD600", "Turb"),
        ("temperature", "#00E676", "Temp"),
    ]:
        fig.add_trace(go.Scatter(
            x=pd.to_datetime(df["created_at"]),
            y=df[param] / 100 if param == "tds" else df[param],
            mode="lines",
            name=label,
            line=dict(color=color, width=2, shape="spline", smoothing=0.9),
        ))
    fig.update_layout(
        title=dict(text="<b>Parameter Trends</b>", font=dict(color="#FFFFFF", size=14, family="Inter")),
        xaxis=dict(title=None, color=TEXT_DIM, gridcolor="rgba(123,147,181,0.1)", showgrid=True, zeroline=False),
        yaxis=dict(title="Value", color=TEXT_DIM, gridcolor="rgba(123,147,181,0.1)", showgrid=True, zeroline=False),
        paper_bgcolor=CARD_BG, plot_bgcolor=CARD_BG,
        font=dict(family="Inter", color=TEXT_DIM),
        height=250,
        margin=dict(l=12, r=12, t=46, b=12),
        legend=dict(
            orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1,
            bgcolor="rgba(0,0,0,0)", font=dict(size=11),
        ),
    )
    return fig


latest = fetch_latest()
history = fetch_history(limit=60)

st.markdown("""
<div class="aq-header">
  <div>
    <div class="aq-title">AquaShield</div>
  </div>
</div>
<div class="aq-sub">IoT Water Quality Telemetry &amp; Risk Analysis Platform</div>
""", unsafe_allow_html=True)

if not latest:
    st.warning("No sensor data yet — submit your first reading below.")
    with st.form("first_form"):
        c1, c2, c3, c4 = st.columns(4)
        ph  = c1.number_input("pH", 0.0, 14.0, 7.0, 0.1)
        tds = c2.number_input("TDS (ppm)", 0.0, 2000.0, 250.0, 10.0)
        trb = c3.number_input("Turbidity (NTU)", 0.0, 500.0, 2.0, 0.5)
        tmp = c4.number_input("Temp (°C)", -10.0, 100.0, 22.0, 0.5)
        if st.form_submit_button("Submit Reading"):
            res = post_reading(ph, tds, trb, tmp)
            if res:
                st.success(f"Stored — Risk: {res['risk_score']}% ({res['risk_level']})")
                st.rerun()
            else:
                st.error("API unreachable — is FastAPI running?")
    time.sleep(5)
    st.rerun()

level = latest["risk_level"]
score = latest["risk_score"]
pill  = {"SAFE": "pill-safe", "MODERATE": "pill-moderate", "HAZARDOUS": "pill-hazard"}.get(level, "pill-safe")

top_left, top_right = st.columns([7, 1])
with top_left:
    st.markdown(
        f'<div class="sync-badge"><div class="dot-live"></div>'
        f'Live · Last sync {datetime.utcnow().strftime("%H:%M:%S")} UTC · '
        f'Auto-refresh every 5 s</div>',
        unsafe_allow_html=True,
    )
with top_right:
    st.markdown(
        f'<div class="status-pill {pill}" style="float:right">{level}</div>',
        unsafe_allow_html=True,
    )

if level == "HAZARDOUS":
    st.markdown(f"""
    <div class="hazard-banner">
      <div class="hazard-text">
        <div class="hazard-title">HAZARDOUS WATER QUALITY DETECTED</div>
        <div class="hazard-detail">
          Threshold exceeded · {latest["created_at"]} UTC ·
          Alerts dispatched via SMS &amp; Email
        </div>
      </div>
      <div class="hazard-score">{score:.1f}%</div>
    </div>
    """, unsafe_allow_html=True)
elif level == "MODERATE":
    st.markdown(f"""
    <div style="background:rgba(255,214,0,0.1);border:1.5px solid {MODERATE_COLOR};
         border-radius:12px;padding:14px 22px;margin-bottom:1.4rem;
         display:flex;align-items:center;gap:14px;">
      <div style="color:{MODERATE_COLOR};font-weight:700;font-size:0.95rem">
        Moderate water quality — Risk Score: {score:.1f}% &nbsp;·&nbsp; {latest["created_at"]} UTC
      </div>
    </div>
    """, unsafe_allow_html=True)

g1, g2, g3, g4 = st.columns(4)

with g1:
    ph_level = "HAZARDOUS" if latest["ph"] < 5 or latest["ph"] > 9 else "MODERATE" if (latest["ph"] < 6.5 or latest["ph"] > 8.5) else "SAFE"
    st.plotly_chart(gauge_fig(latest["ph"], "pH Level", "pH", 6.5, 8.5, 0, 14, ph_level), use_container_width=True, config={"displayModeBar": False})

with g2:
    tds_level = "HAZARDOUS" if latest["tds"] > 700 else "MODERATE" if latest["tds"] > 300 else "SAFE"
    st.plotly_chart(gauge_fig(latest["tds"], "TDS", "ppm", 0, 300, 0, 1000, tds_level), use_container_width=True, config={"displayModeBar": False})

with g3:
    turb_level = "HAZARDOUS" if latest["turbidity"] > 25 else "MODERATE" if latest["turbidity"] > 5 else "SAFE"
    st.plotly_chart(gauge_fig(latest["turbidity"], "Turbidity", "NTU", 0, 5, 0, 100, turb_level), use_container_width=True, config={"displayModeBar": False})

with g4:
    temp_level = "HAZARDOUS" if latest["temperature"] > 40 or latest["temperature"] < 5 else "MODERATE" if (latest["temperature"] > 30 or latest["temperature"] < 15) else "SAFE"
    st.plotly_chart(gauge_fig(latest["temperature"], "Temperature", "C", 15, 30, 0, 50, temp_level), use_container_width=True, config={"displayModeBar": False})

col_timeline, col_risk = st.columns([3, 1])
with col_timeline:
    tl_fig = risk_timeline_fig(history)
    if tl_fig:
        st.plotly_chart(tl_fig, use_container_width=True, config={"displayModeBar": False})

with col_risk:
    st.markdown(f"""
    <div style="background:{CARD_BG};border:1px solid rgba(0,176,255,0.12);
         border-radius:14px;padding:16px 16px 12px;margin-bottom:0;">
      <div style="color:{TEXT_DIM};font-size:0.72rem;font-weight:700;
           text-transform:uppercase;letter-spacing:0.08em;margin-bottom:4px">
        Current Risk Score
      </div>
    """, unsafe_allow_html=True)
    st.plotly_chart(risk_donut_fig(score, level), use_container_width=True, config={"displayModeBar": False})
    lc = level_color(level)
    st.markdown(f"""
      <div style="text-align:center;color:{lc};font-weight:800;font-size:1rem;
           letter-spacing:0.06em;margin-top:-10px">{level}</div>
      <div style="text-align:center;color:{TEXT_DIM};font-size:0.72rem;margin-top:4px">
        Threshold: 80%
      </div>
    </div>
    """, unsafe_allow_html=True)

col_trends, col_form = st.columns([2, 1])
with col_trends:
    pf = param_bar_fig(history)
    if pf:
        st.plotly_chart(pf, use_container_width=True, config={"displayModeBar": False})

with col_form:
    with st.expander("Inject Sensor Reading", expanded=False):
        with st.form("inject_form"):
            ph_in  = st.number_input("pH", 0.0, 14.0, 7.0, 0.1)
            tds_in = st.number_input("TDS (ppm)", 0.0, 2000.0, 250.0, 10.0)
            trb_in = st.number_input("Turbidity (NTU)", 0.0, 500.0, 2.0, 0.5)
            tmp_in = st.number_input("Temp (°C)", -10.0, 100.0, 22.0, 0.5)
            if st.form_submit_button("Submit Reading"):
                res = post_reading(ph_in, tds_in, trb_in, tmp_in)
                if res:
                    st.success(f"Risk: {res['risk_score']}% · {res['risk_level']}")
                else:
                    st.error("API error")

if history:
    st.markdown('<div class="section-title"><span>Recent Readings</span></div>', unsafe_allow_html=True)
    df = pd.DataFrame(history[:12])
    df["Time"] = pd.to_datetime(df["created_at"]).dt.strftime("%H:%M:%S")
    df["Status"] = df["risk_level"].map({"SAFE": "SAFE", "MODERATE": "MODERATE", "HAZARDOUS": "HAZARDOUS"})
    df["Alert"] = df["alert_sent"].map({True: "Sent", False: "—"})
    out = df[["Time", "ph", "tds", "turbidity", "temperature", "risk_score", "Status", "Alert"]].rename(columns={
        "ph": "pH", "tds": "TDS (ppm)", "turbidity": "Turb (NTU)",
        "temperature": "Temp (C)", "risk_score": "Risk %",
    })
    st.dataframe(out, use_container_width=True, hide_index=True)

st.markdown(f"""
<div style="margin-top:1.5rem;color:{TEXT_DIM};font-size:0.73rem;border-top:1px solid rgba(123,147,181,0.15);
     padding-top:12px;display:flex;justify-content:space-between;">
  <span>AquaShield · IoT Water Quality Monitor</span>
  <span>ML: drop <code style="color:{PRIMARY}">model.joblib</code> in project root to activate Random Forest</span>
</div>
""", unsafe_allow_html=True)

time.sleep(5)
st.rerun()
