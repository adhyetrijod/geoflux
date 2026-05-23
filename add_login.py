"""Adds login wrapper to existing SupplyLens app.py"""
with open('app.py') as f:
    code = f.read()

LOGIN_HEADER = '''import streamlit as st
import plotly.graph_objects as go
import pandas as pd
import numpy as np
import yfinance as yf
from datetime import datetime
import yaml
import os

st.set_page_config(page_title="SupplyLens", layout="wide", initial_sidebar_state="collapsed")

# ── AUTH ──────────────────────────────────────────────────────────
try:
    import streamlit_authenticator as stauth
    auth_available = True
except ImportError:
    auth_available = False

def show_login():
    st.markdown("""
    <style>
    [data-testid="stAppViewContainer"]{background:#060d1a!important}
    .block-container{padding:3rem!important;max-width:480px!important;margin:0 auto}
    h1,h2,h3{color:#fff!important}
    .stTextInput input{background:#0a1628!important;color:#fff!important;border:1px solid rgba(255,80,0,0.4)!important}
    .stButton button{background:#ff4400!important;color:#fff!important;border:none!important;width:100%!important;font-weight:700!important;padding:.6rem!important;border-radius:7px!important}
    label{color:#8aabb8!important}
    </style>
    """, unsafe_allow_html=True)
    st.markdown("## SupplyLens")
    st.markdown("*Global Supply Chain Intelligence Platform*")
    st.markdown("---")

if auth_available and os.path.exists('auth_config.yaml'):
    with open('auth_config.yaml') as f:
        config = yaml.safe_load(f)
    
    authenticator = stauth.Authenticate(
        config['credentials'],
        config['cookie']['name'],
        config['cookie']['key'],
        config['cookie']['expiry_days'],
    )
    
    name, authentication_status, username = authenticator.login(
        location='main',
        fields={'Form name': 'SupplyLens Login', 'Username': 'Username', 'Password': 'Password', 'Login': 'Sign In'}
    )
    
    if authentication_status is False:
        st.error("Incorrect username or password")
        st.info("Demo: username=admin  password=admin123")
        st.stop()
    elif authentication_status is None:
        show_login()
        st.info("Demo credentials: username=admin  |  password=admin123")
        st.stop()
    else:
        # Logged in — show logout in corner
        authenticator.logout('Sign out', 'sidebar')
        st.sidebar.markdown(f"**{name}**")
        st.sidebar.markdown("---")
else:
    # No auth config — run without login
    pass

'''

# Replace the existing imports + page config with login-wrapped version
old_start = '''import streamlit as st
import plotly.graph_objects as go
import pandas as pd
import numpy as np
import yfinance as yf
from datetime import datetime

st.set_page_config(page_title="SupplyLens", layout="wide", initial_sidebar_state="collapsed")'''

if old_start in code:
    code = code.replace(old_start, LOGIN_HEADER)
    print("Login wrapper added successfully")
else:
    print("Could not find exact match - check app.py imports")

with open('app.py', 'w') as f:
    f.write(code)
print(f"app.py updated: {len(code.splitlines())} lines")
