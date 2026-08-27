import streamlit as st

def setup_design_system():
    if "theme" not in st.session_state:
        st.session_state.theme = "light"
        
    IS_DARK = st.session_state.theme == "dark"
    
    # Setup CSS variables based on theme
    if IS_DARK:
        css_vars = """
        --bg: #09090b;
        --bg-subtle: #0c0c0f;
        --card: #0c0c0f;
        --card-hover: #131316;
        --border: #1e1e24;
        --border-subtle: #16161a;
        --text: #fafafa;
        --text-muted: #71717a;
        --text-dim: #52525b;
        --accent: #2563eb;
        --accent-muted: #1d4ed8;
        --green: #22c55e;
        --green-muted: rgba(34,197,94,0.12);
        --red: #ef4444;
        --red-muted: rgba(239,68,68,0.12);
        --amber: #f59e0b;
        --amber-muted: rgba(245,158,11,0.12);
        --shadow: none;
        --radius: 10px;
        """
    else:
        css_vars = """
        --bg: #f8fafc;
        --bg-subtle: #ffffff;
        --card: #ffffff;
        --card-hover: #f4f4f5;
        --border: #e2e8f0;
        --border-subtle: #f1f5f9;
        --text: #0f172a;
        --text-muted: #64748b;
        --text-dim: #94a3b8;
        --accent: #2563eb;
        --accent-muted: #1d4ed8;
        --green: #16a34a;
        --green-muted: rgba(22,163,74,0.08);
        --red: #dc2626;
        --red-muted: rgba(220,38,38,0.08);
        --amber: #d97706;
        --amber-muted: rgba(217,119,6,0.08);
        --shadow: 0 1px 3px rgba(0,0,0,0.04), 0 1px 2px rgba(0,0,0,0.03);
        --radius: 10px;
        """

    css = f"""
    <style>
    @import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;700&family=JetBrains+Mono:wght@400;500&display=swap');
    
    :root {{
        {css_vars}
    }}
    
    /* Hide Streamlit chrome */
    header[data-testid="stHeader"], #MainMenu, footer, [data-testid="stToolbar"],
    [data-testid="stDecoration"], [data-testid="stStatusWidget"], .stDeployButton,
    div[data-testid="stSidebarCollapsedControl"], section[data-testid="stSidebar"] {{
        display: none !important;
    }}
    
    /* Global App Styling */
    html, body, [data-testid="stAppViewContainer"], [data-testid="stApp"], .main, .block-container, section[data-testid="stMain"] {{
        background-color: var(--bg) !important;
        color: var(--text) !important;
        font-family: 'DM Sans', -apple-system, sans-serif !important;
    }}
    .block-container {{
        padding: 2rem 2.5rem 3rem !important;
        max-width: 1400px !important;
    }}
    
    /* Typography overrides for numbers */
    .metric-value, .data-table td, code {{
        font-family: 'JetBrains Mono', monospace !important;
    }}

    /* Tabs (pill-style) */
    button[data-baseweb="tab"] {{
        background: transparent !important;
        color: var(--text-muted) !important;
        font-size: 0.835rem !important;
        font-weight: 500 !important;
        padding: 0.6rem 1.2rem !important;
        border: 1px solid transparent !important;
        border-radius: 7px !important;
    }}
    button[data-baseweb="tab"][aria-selected="true"] {{
        color: var(--text) !important;
        background: var(--card) !important;
        border-color: var(--border) !important;
        box-shadow: var(--shadow);
    }}
    [data-baseweb="tab-highlight"], [data-baseweb="tab-border"] {{
        display: none !important;
    }}
    [data-baseweb="tab-list"] {{
        gap: 6px !important;
        background: var(--bg-subtle) !important;
        border: 1px solid var(--border) !important;
        border-radius: 10px !important;
        padding: 4px;
        margin-bottom: 2rem;
    }}
    
    /* Metric Cards */
    .metric-card {{ background: var(--card); border: 1px solid var(--border); border-radius: var(--radius); padding: 1.25rem 1.4rem; box-shadow: var(--shadow); }}
    .metric-label {{ font-size: 0.85rem; color: var(--text-muted); font-weight: 500; text-transform: uppercase; letter-spacing: 0.05em; margin-bottom: 0.5rem; }}
    .metric-value {{ font-size: 2rem; font-weight: 700; color: var(--text); letter-spacing: -0.03em; }}
    .metric-delta {{ font-size: 0.75rem; font-weight: 500; margin-top: 0.6rem; padding: 3px 8px; border-radius: 6px; display: inline-flex; align-items: center; gap: 4px; }}
    .delta-up {{ color: var(--green); background: var(--green-muted); }}
    .delta-down {{ color: var(--red); background: var(--red-muted); }}
    .delta-warn {{ color: var(--amber); background: var(--amber-muted); }}
    .delta-neutral {{ color: var(--accent); background: var(--bg-subtle); border: 1px solid var(--border); }}
    
    /* Chart Wrap */
    .chart-wrap {{ background: var(--card); border: 1px solid var(--border); border-radius: var(--radius); padding: 1.5rem 1.5rem 0.8rem; box-shadow: var(--shadow); margin-bottom: 1.5rem; }}
    .chart-title {{ font-size: 1rem; font-weight: 600; color: var(--text); margin-bottom: 0.2rem; }}
    .chart-subtitle {{ font-size: 0.8rem; color: var(--text-muted); margin-bottom: 1rem; }}
    
    /* Data Table */
    .data-table {{ width: 100%; border-collapse: separate; border-spacing: 0; font-size: 0.85rem; background: var(--card); border: 1px solid var(--border); border-radius: var(--radius); box-shadow: var(--shadow); overflow: hidden; }}
    .data-table th {{ text-align: left; padding: 1rem 1.2rem; color: var(--text-muted); font-weight: 600; font-size: 0.75rem; text-transform: uppercase; letter-spacing: 0.05em; border-bottom: 1px solid var(--border); background: var(--bg-subtle); }}
    .data-table td {{ padding: 1rem 1.2rem; color: var(--text); border-bottom: 1px solid var(--border-subtle); }}
    .data-table tr:last-child td {{ border-bottom: none; }}
    
    /* Badges */
    .badge {{ display: inline-block; padding: 4px 10px; border-radius: 6px; font-size: 0.75rem; font-weight: 600; }}
    .badge-green {{ color: var(--green); background: var(--green-muted); }}
    .badge-red {{ color: var(--red); background: var(--red-muted); }}
    .badge-amber {{ color: var(--amber); background: var(--amber-muted); }}
    .badge-blue {{ color: var(--accent); background: var(--accent-muted); }}
    
    /* Button overrides */
    .stButton > button {{
        border: 1px solid var(--border);
        background-color: var(--card);
        color: var(--text);
        border-radius: 8px;
        font-weight: 500;
        transition: all 0.2s;
    }}
    .stButton > button:hover {{
        border-color: var(--accent);
        color: var(--accent);
    }}
    .stButton > button[kind="primary"] {{
        background-color: var(--accent);
        color: white;
        border: none;
    }}
    .stButton > button[kind="primary"]:hover {{
        background-color: var(--accent-muted);
        color: white;
    }}
    
    /* File uploader styling */
    [data-testid="stFileUploadDropzone"] {{
        border: 2px dashed var(--border) !important;
        background-color: var(--bg-subtle) !important;
        border-radius: var(--radius) !important;
    }}
    
    /* Selectbox styling */
    div[data-baseweb="select"] > div {{
        background-color: var(--card) !important;
        border-color: var(--border) !important;
        border-radius: 8px !important;
    }}
    </style>
    """
    st.markdown(css, unsafe_allow_html=True)
    return IS_DARK

def metric_card(label, value, delta=None, delta_type="neutral"):
    arrow = ""
    if delta_type == "up": arrow = "↑"
    elif delta_type == "down": arrow = "↓"
    elif delta_type == "warn": arrow = "⚠"
    
    delta_html = f'<div class="metric-delta delta-{delta_type}">{arrow} {delta}</div>' if delta else ""
    st.markdown(f"""
    <div class="metric-card">
        <div class="metric-label">{label}</div>
        <div class="metric-value">{value}</div>
        {delta_html}
    </div>
    """, unsafe_allow_html=True)

def chart_wrap(title, subtitle, fig):
    st.markdown(f"""
    <div class="chart-wrap">
        <div class="chart-title">{title}</div>
        <div class="chart-subtitle">{subtitle}</div>
    """, unsafe_allow_html=True)
    
    st.plotly_chart(fig, use_container_width=True, config={"displayModeBar": False})
    
    st.markdown("</div>", unsafe_allow_html=True)

def plotly_layout(is_dark):
    return dict(
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(family="DM Sans, sans-serif", color="#71717a" if not is_dark else "#a1a1aa", size=12),
        margin=dict(l=0, r=0, t=10, b=0),
        xaxis=dict(
            gridcolor="rgba(0,0,0,0.04)" if not is_dark else "rgba(255,255,255,0.04)",
            zerolinecolor="rgba(0,0,0,0.04)" if not is_dark else "rgba(255,255,255,0.04)",
            tickfont=dict(size=11),
        ),
        yaxis=dict(
            gridcolor="rgba(0,0,0,0.04)" if not is_dark else "rgba(255,255,255,0.04)",
            zerolinecolor="rgba(0,0,0,0.04)" if not is_dark else "rgba(255,255,255,0.04)",
            tickfont=dict(size=11),
        ),
    )
