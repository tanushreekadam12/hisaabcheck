"""The look of the app: app bar with logo, step headings, tabs and cards."""

import base64

import streamlit as st

# HisaabCheck's own logo: a cash box with a tick.
LOGO_SVG = """
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64">
  <rect width="64" height="64" rx="18" fill="#FFF4DF"/>
  <rect x="12" y="27" width="40" height="24" rx="5" fill="#9A3F0B"/>
  <rect x="17" y="17" width="30" height="12" rx="3" fill="#E99A3C"/>
  <rect x="25" y="34" width="14" height="4" rx="2" fill="#FFF4DF"/>
  <circle cx="48" cy="47" r="12" fill="#2F7D32" stroke="#FFF4DF" stroke-width="3"/>
  <path d="M42.5 47l4 4 7-8" fill="none" stroke="#FFFFFF" stroke-width="4"
        stroke-linecap="round" stroke-linejoin="round"/>
</svg>
"""
LOGO_URI = "data:image/svg+xml;base64," + base64.b64encode(LOGO_SVG.encode()).decode()

CSS = """
<style>
.block-container { padding-top: 5.4rem; max-width: 760px; }

/* A straight top bar across the whole screen. */
[data-testid="stHeader"] { display: none; }
.step + div, h3 { scroll-margin-top: 6rem; }
.appbar {
    position: fixed;
    top: 0;
    left: 0;
    right: 0;
    z-index: 999;
    background: #4A1D0B;
    border-bottom: 4px solid #E99A3C;
    padding: 12px 20px;
}
.appbar .inner {
    display: flex;
    align-items: center;
    gap: 12px;
}
.appbar img { width: 46px; height: 46px; }
.appbar .name {
    color: #FFFFFF;
    font-size: 1.5rem;
    font-weight: 800;
    letter-spacing: -0.02em;
    line-height: 1.15;
}
.appbar .name b { color: #FDBA74; }
.appbar .tag { color: #F5D9C0; font-size: 0.85rem; }

[data-testid="stTabs"] [role="tablist"] {
    gap: 6px;
    background: #F3E2C6;
    border-radius: 14px;
    padding: 6px;
}
[data-testid="stTabs"] [role="tab"] {
    flex: 1;
    justify-content: center;
    border-radius: 10px;
    height: 44px;
}
[data-testid="stTabs"] [role="tab"] p { font-size: 1rem; font-weight: 700; }
[data-testid="stTabs"] [role="tab"][aria-selected="true"] { background: #B4530A; }
[data-testid="stTabs"] [role="tab"][aria-selected="true"] p { color: #FFFFFF; }
.react-aria-SelectionIndicator,
[data-baseweb="tab-highlight"], [data-baseweb="tab-border"] { display: none; }

.step { display: flex; align-items: center; gap: 12px; margin-top: 18px; }
.step .badge {
    background: #B4530A;
    color: #FFFFFF;
    border-radius: 12px;
    width: 38px;
    height: 38px;
    display: flex;
    align-items: center;
    justify-content: center;
    font-weight: 800;
}
.step .title { color: #3B2416; font-size: 1.5rem; font-weight: 700; }

[data-testid="stForm"], .st-key-entries_card, [data-testid="stExpander"] details {
    background: #FFFFFF;
    border: 1px solid #EBD9BC;
    border-radius: 16px;
    box-shadow: 0 4px 14px rgba(59, 36, 22, 0.08);
}
[data-testid="stMetric"] { background: #FFFFFF; border-radius: 16px; }
.st-key-gap_short [data-testid="stMetric"] {
    background: #FDE8E4;
    border-color: #C2331D;
}
.st-key-gap_match [data-testid="stMetric"] {
    background: #E5F4E4;
    border-color: #2F7D32;
}
.stButton button, .stFormSubmitButton button { font-weight: 600; }

/* White input boxes with a clear border. */
[data-testid="stNumberInputContainer"],
[data-testid="stTextInputRootElement"],
[data-testid="stTextAreaRootElement"],
[data-testid="stSelectbox"] [role="group"],
[data-testid="stSelectbox"] [data-baseweb="select"] > div {
    background: #FFFFFF;
    border: 1.5px solid #D9BC93;
}
[data-testid="stNumberInputContainer"] input,
[data-testid="stTextInputRootElement"] input,
[data-testid="stTextAreaRootElement"] textarea { background: #FFFFFF; }

.st-key-helper_card {
    background: #FFF1DC;
    border: 2px solid #E99A3C;
    border-radius: 16px;
}
</style>
"""

APP_BAR = f"""
<div class="appbar"><div class="inner">
  <img src="{LOGO_URI}" alt="HisaabCheck logo">
  <div>
    <div class="name">Hisaab<b>Check</b></div>
    <div class="tag">Voice account book that checks your cash box</div>
  </div>
</div></div>
"""


def show_header():
    st.html(CSS)
    st.html(APP_BAR)


def step_heading(number, title):
    st.html(
        f'<div class="step"><div class="badge">{number}</div>'
        f'<div class="title">{title}</div></div>'
    )
