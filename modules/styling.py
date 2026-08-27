import streamlit as st

def apply_custom_styling():
    """
    Injects custom CSS to enhance the UI based on the Data-Dense Dashboard design system.
    Uses Fira Sans and Fira Code.
    """
    st.markdown("""
        <style>
        /* Import Fonts */
        @import url('https://fonts.googleapis.com/css2?family=Fira+Code:wght@400;500;600&family=Fira+Sans:wght@300;400;500;600;700&display=swap');

        /* Global Typography Override */
        html, body, [class*="st-"] {
            font-family: 'Fira Sans', sans-serif !important;
        }
        
        /* Monospace font for data/numbers/metrics */
        .stMetricValue, .stDataFrame, code, pre, th, td {
            font-family: 'Fira Code', monospace !important;
        }

        /* Clean up main container padding */
        .block-container {
            padding-top: 2rem;
            padding-bottom: 2rem;
            max-width: 1400px; /* Wider for data dashboard */
        }
        
        /* Metric Card Styling */
        div[data-testid="stMetric"] {
            background-color: #FFFFFF;
            border: 1px solid #DBEAFE;
            border-radius: 8px;
            padding: 15px;
            box-shadow: 0 1px 3px rgba(0,0,0,0.05);
            transition: box-shadow 0.2s ease-in-out, transform 0.2s ease-in-out;
        }
        
        div[data-testid="stMetric"]:hover {
            box-shadow: 0 4px 6px rgba(0,0,0,0.1);
            transform: translateY(-2px);
        }
        
        /* Primary Headers */
        h1, h2, h3 {
            color: #1E3A8A !important;
            font-weight: 600 !important;
        }
        
        /* Top border for tabs to make them look crisper */
        div[data-testid="stTabs"] {
            border-top: 1px solid #DBEAFE;
            padding-top: 10px;
        }

        /* Button styling - adding subtle hover effect */
        .stButton > button {
            transition: all 0.2s ease;
            font-weight: 500;
        }
        
        .stButton > button[kind="primary"] {
            background-color: #1E40AF;
            color: white;
            border: none;
        }
        
        .stButton > button[kind="primary"]:hover {
            background-color: #1E3A8A;
            transform: scale(1.02);
            box-shadow: 0 4px 6px rgba(30, 64, 175, 0.2);
        }
        
        /* Information boxes */
        div[data-testid="stInfo"], div[data-testid="stSuccess"], div[data-testid="stWarning"], div[data-testid="stError"] {
            border-radius: 6px;
            border-left-width: 4px !important;
        }

        /* Sidebar styling */
        section[data-testid="stSidebar"] {
            background-color: #E9EEF6;
            border-right: 1px solid #DBEAFE;
        }
        
        /* Remove extra padding in sidebar */
        section[data-testid="stSidebar"] > div {
            padding-top: 2rem;
        }
        
        /* Tidy up dataframe header */
        thead tr th {
            background-color: #F8FAFC !important;
            color: #1E40AF !important;
            font-weight: 600 !important;
            border-bottom: 2px solid #DBEAFE !important;
        }
        </style>
    """, unsafe_allow_html=True)
