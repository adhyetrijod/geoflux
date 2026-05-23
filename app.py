import streamlit as st
import plotly.graph_objects as go
import pandas as pd
import numpy as np
import yfinance as yf
from datetime import datetime
import yaml
import os

st.set_page_config(page_title="GeoFlux", layout="wide", initial_sidebar_state="collapsed")

# ── AUTH ──────────────────────────────────────────────────────────

if False:
    with open('auth_config.yaml') as f:
        config = yaml.safe_load(f)
    
    authenticator = stauth.Authenticate(
        config['credentials'],
        config['cookie']['name'],
        config['cookie']['key'],
        config['cookie']['expiry_days'],
    )
    
    # API-KEY AUTH
    VALID_KEYS = {'sl-admin-2024', 'sl-analyst-2024'}
    if 'authenticated' not in st.session_state:
        st.session_state.authenticated = False
    if not st.session_state.authenticated:
        with st.sidebar:
            api_key = st.text_input('Enter API Key', type='password')
            if st.button('Unlock'):
                if api_key in VALID_KEYS:
                    st.session_state.authenticated = True
                    st.rerun()
                else:
                    st.error('Invalid API key')
        st.stop()
    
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



st.markdown("""
<style>
#MainMenu,footer,header,[data-testid="stToolbar"],
[data-testid="collapsedControl"],[data-testid="stSidebar"]{display:none!important}
[data-testid="stAppViewContainer"]{background:#060d1a!important}
.block-container{padding:0!important;max-width:100%!important}
section[data-testid="stMain"]>div{padding:0!important}
*{font-family:'Inter',system-ui,sans-serif!important}

.tb{background:#060d1a;padding:0 2rem;height:54px;display:flex;align-items:center;
  justify-content:space-between;border-bottom:1px solid rgba(255,80,0,0.4)}
.brand{font-size:1.1rem;font-weight:800;color:#fff;letter-spacing:.05em}
.brand span{color:#ff4400}
.live-dot{width:8px;height:8px;background:#ff2200;border-radius:50%;display:inline-block;margin-right:5px;animation:blink 1s infinite}
@keyframes blink{0%,100%{opacity:1}50%{opacity:.2}}

.stRadio>div{display:flex!important;flex-direction:row!important;gap:0!important;
  background:#0a1628;flex-wrap:nowrap;overflow-x:auto;
  border-bottom:1px solid rgba(255,80,0,0.2);padding:0 1rem}
.stRadio>div label{padding:.6rem 1.2rem!important;border-radius:0!important;
  font-size:.78rem!important;font-weight:700!important;color:#4a6a8a!important;
  cursor:pointer;white-space:nowrap!important;border-bottom:2px solid transparent;
  margin-bottom:-1px;background:transparent!important;letter-spacing:.05em!important;
  text-transform:uppercase!important}
.stRadio>div label:has(input:checked){color:#ff4400!important;border-bottom:2px solid #ff4400!important}
.stRadio label>div:first-child{display:none!important}
.stRadio>label{display:none!important}

.body{padding:1rem 2rem 3rem}
h1,h2,h3{color:#ffffff!important;font-weight:700!important}
.stMarkdown p{color:#8aabb8!important}
[data-testid="stMetricLabel"]{color:#4a6a8a!important;font-size:.65rem!important;text-transform:uppercase!important;letter-spacing:.08em!important}
[data-testid="stMetricValue"]{color:#fff!important;font-size:1.6rem!important;font-weight:800!important}

.body div.stButton>button{border-radius:7px!important;font-weight:600!important;font-size:.84rem!important}
.body div.stButton>button[kind="primary"]{background:#1e90ff!important;color:#fff!important;border:none!important}

.stTabs [data-baseweb="tab-list"]{border-bottom:1px solid rgba(255,80,0,0.2)!important;gap:0}
.stTabs [data-baseweb="tab"]{background:transparent!important;border:none!important;color:#4a6a8a!important;font-weight:600!important;font-size:.83rem!important;padding:.6rem 1.2rem!important}
.stTabs [aria-selected="true"]{color:#ff4400!important;border-bottom:2px solid #ff4400!important}

.stDataFrame{border:1px solid rgba(255,80,0,0.2)!important;border-radius:8px!important}
.stAlert p{color:#1e2d3d!important}

.alert-cr{background:rgba(255,34,0,.12);border:1px solid rgba(255,34,0,.5);border-radius:6px;padding:.7rem 1rem;margin:.3rem 0;font-size:.82rem;color:#ff6644}
.alert-wa{background:rgba(255,170,0,.1);border:1px solid rgba(255,170,0,.4);border-radius:6px;padding:.7rem 1rem;margin:.3rem 0;font-size:.82rem;color:#ffcc44}
.alert-ok{background:rgba(0,255,136,.08);border:1px solid rgba(0,255,136,.3);border-radius:6px;padding:.7rem 1rem;margin:.3rem 0;font-size:.82rem;color:#00ff88}

label{color:#4a6a8a!important;font-weight:600!important;font-size:.75rem!important;text-transform:uppercase!important;letter-spacing:.06em!important}
.stSelectbox>div>div{background:#0a1628!important;border-color:rgba(255,80,0,0.3)!important;color:#fff!important}
</style>
""", unsafe_allow_html=True)

CONFLICT_DATA = {
    "Russia": [95, "CRITICAL", "Gas, Wheat, Steel"],
    "Ukraine": [95, "CRITICAL", "Wheat, Steel, Sunflower oil"],
    "Sudan": [90, "CRITICAL", "Gold, Cotton"],
    "Myanmar": [88, "CRITICAL", "Rare earths, Timber"],
    "Yemen": [92, "CRITICAL", "Oil shipping"],
    "Syria": [85, "CRITICAL", "Phosphates"],
    "Somalia": [80, "CRITICAL", "Shipping lanes"],
    "Ethiopia": [75, "HIGH", "Coffee, Gold"],
    "Iraq": [70, "HIGH", "Oil, Gas"],
    "Afghanistan": [85, "CRITICAL", "Lithium, Copper"],
    "Libya": [72, "HIGH", "Oil"],
    "Mali": [78, "HIGH", "Gold"],
    "Niger": [74, "HIGH", "Uranium"],
    "Democratic Republic of Congo": [80, "CRITICAL", "Cobalt, Coltan, Gold"],
    "Pakistan": [58, "MODERATE", "Textiles, Cotton"],
    "Nigeria": [65, "HIGH", "Oil, Gas"],
    "Iran": [65, "HIGH", "Oil, Petrochemicals"],
    "Venezuela": [62, "MODERATE", "Oil"],
    "Colombia": [45, "MODERATE", "Coal, Coffee, Oil"],
    "Mexico": [40, "MODERATE", "Auto parts, Silver"],
    "India": [20, "LOW", "Steel, Pharma, IT"],
    "China": [25, "LOW-MODERATE", "Manufacturing, Rare earths"],
    "United States": [10, "LOW", "LNG, Grains, Tech"],
    "Saudi Arabia": [55, "MODERATE", "Oil"],
    "Israel": [75, "HIGH", "Tech, Diamonds"],
    "Turkey": [40, "MODERATE", "Steel, Textiles"],
    "Brazil": [15, "LOW", "Iron ore, Soy, Sugar"],
    "Australia": [5, "MINIMAL", "Iron ore, Coal, LNG"],
    "Germany": [8, "LOW", "Auto, Chemicals"],
}

ALERTS = [
    {"level":"CRITICAL","region":"Red Sea / Bab-el-Mandeb","impact":"30% of global container traffic rerouting via Cape of Good Hope. +12-18 days shipping. +$800-1200/TEU.","commodities":"Oil, LNG, Consumer goods, Steel"},
    {"level":"CRITICAL","region":"Black Sea","impact":"Ukrainian grain exports severely disrupted. Wheat prices elevated +35%.","commodities":"Wheat, Sunflower oil, Corn, Steel"},
    {"level":"HIGH","region":"Taiwan Strait","impact":"Military tensions. Semiconductor supply chain under watch. Insurance premiums rising.","commodities":"Semiconductors, Electronics"},
    {"level":"HIGH","region":"Strait of Hormuz","impact":"20% of global oil transits this chokepoint. Tanker insurance +40%.","commodities":"Crude oil, LNG, Petrochemicals"},
    {"level":"HIGH","region":"DRC / Central Africa","impact":"Cobalt mining disrupted. EV battery supply chain risk.","commodities":"Cobalt, Coltan, Lithium"},
    {"level":"MODERATE","region":"Panama Canal","impact":"Low water levels. Backlog of 200+ vessels. +7-10 days rerouting.","commodities":"LNG, Grains, Containers"},
]

COMMODITIES = {
    "Iron Ore":       {"ticker":"TIO=F",  "unit":"$/tonne",   "steel":True},
    "Coking Coal":    {"ticker":"MTF=F",  "unit":"$/tonne",   "steel":True},
    "Crude Oil (WTI)":{"ticker":"CL=F",   "unit":"$/barrel",  "steel":False},
    "Natural Gas":    {"ticker":"NG=F",   "unit":"$/MMBtu",   "steel":True},
    "Copper":         {"ticker":"HG=F",   "unit":"$/lb",      "steel":False},
    "Zinc":           {"ticker":"ZNC=F",  "unit":"$/tonne",   "steel":True},
    "Nickel":         {"ticker":"NIK=F",  "unit":"$/tonne",   "steel":False},
    "Gold":           {"ticker":"GC=F",   "unit":"$/oz",      "steel":False},
    "Wheat":          {"ticker":"ZW=F",   "unit":"c/bushel",  "steel":False},
}

PAGES = ["Threat Map","Commodity Prices","Price Forecast","Route Alerts","Supply Chain","Risk Intelligence","War Room","Market Signal","Winners & Losers","Trade Flow Intel","Tenders & Contracts"]

for k,v in {"page":"Threat Map"}.items():
    if k not in st.session_state: st.session_state[k]=v

def nav(p): st.session_state.page=p; st.rerun()

now = datetime.now().strftime("%Y-%m-%d %H:%M UTC+5:30")
st.markdown(f'<div class="tb"><div><span class="brand">Geo<span>Flux</span></span>&nbsp;&nbsp;<span style="font-size:.65rem;color:#2a4a6a;text-transform:uppercase;letter-spacing:.1em">Global Supply Chain Intelligence</span></div><div><span class="live-dot"></span><span style="font-size:.72rem;color:#ff6633;font-weight:700;letter-spacing:.1em">LIVE</span>&nbsp;&nbsp;<span style="font-size:.72rem;color:#4a6a8a">{now}</span></div></div>',unsafe_allow_html=True)

cur = PAGES.index(st.session_state.page) if st.session_state.page in PAGES else 0
sel = st.radio("nav", PAGES, index=cur, horizontal=True, label_visibility="collapsed")
if sel != st.session_state.page: nav(sel)

st.markdown('<div class="body">', unsafe_allow_html=True)

def cfg(): return {"displayModeBar":False}
def bl(**kw):
    b=dict(plot_bgcolor="#0a1628",paper_bgcolor="#0a1628",font=dict(size=11,color="#8aabb8"),margin=dict(l=0,r=40,t=30,b=0))
    b.update(kw); return b

@st.cache_data(ttl=300)
def get_price(ticker):
    try:
        t=yf.Ticker(ticker); hist=t.history(period="5d")
        if len(hist)>=2:
            cur=hist["Close"].iloc[-1]; prev=hist["Close"].iloc[-2]
            return round(cur,2),round(((cur-prev)/prev)*100,2)
        return None,None
    except: return None,None

@st.cache_data(ttl=3600)
def get_history(ticker, period="3mo"):
    try: return yf.Ticker(ticker).history(period=period)
    except: return pd.DataFrame()

# ── THREAT MAP ──────────────────────────────────────────────────────
if st.session_state.page == "Threat Map":
    st.title("Global Conflict & Supply Chain Threat Map")
    st.caption("Conflict risk scores by country. Colour intensity = supply chain disruption risk.")

    df_map=pd.DataFrame([{"country":k,"risk":v[0],"status":v[1],"impact":v[2]} for k,v in CONFLICT_DATA.items()])
    fig=go.Figure(go.Choropleth(
        locations=df_map["country"],locationmode="country names",z=df_map["risk"],
        text=df_map.apply(lambda r:f"<b>{r['country']}</b><br>Risk: {r['risk']}/100<br>Status: {r['status']}<br>{r['impact']}",axis=1),
        hovertemplate="%{text}<extra></extra>",
        colorscale=[[0,"#001a0a"],[0.2,"#003d1a"],[0.4,"#806000"],[0.6,"#cc4400"],[0.8,"#dd1100"],[1,"#ff0000"]],
        zmin=0,zmax=100,
        colorbar=dict(title=dict(text="Risk",font=dict(color="#8aabb8",size=11)),tickfont=dict(color="#8aabb8"),bgcolor="rgba(6,13,26,0.8)",bordercolor="rgba(255,80,0,0.3)",thickness=12),
        marker_line_color="rgba(255,80,0,0.3)",marker_line_width=0.5,
    ))
    fig.update_layout(
        geo=dict(showframe=False,showcoastlines=True,coastlinecolor="rgba(255,80,0,0.3)",showland=True,landcolor="#0a1628",showocean=True,oceancolor="#060d1a",showcountries=True,countrycolor="rgba(255,80,0,0.2)",bgcolor="#060d1a",projection_type="orthographic",showlakes=False),
        plot_bgcolor="#060d1a",paper_bgcolor="#060d1a",margin=dict(l=0,r=0,t=0,b=0),height=550,font=dict(color="#8aabb8"),
    )
    st.plotly_chart(fig,use_container_width=True,config=cfg())
    col1,col2=st.columns(2)
    with col1:
        st.markdown("#### Critical Chokepoints")
        for a in [x for x in ALERTS if x["level"]=="CRITICAL"]:
            st.markdown(f'<div class="alert-cr"><b>{a["region"]}</b><br>{a["impact"]}<br><small>{a["commodities"]}</small></div>',unsafe_allow_html=True)
    with col2:
        st.markdown("#### High Risk Zones")
        for a in [x for x in ALERTS if x["level"]=="HIGH"]:
            st.markdown(f'<div class="alert-wa"><b>{a["region"]}</b><br>{a["impact"]}<br><small>{a["commodities"]}</small></div>',unsafe_allow_html=True)

# ── COMMODITY PRICES ────────────────────────────────────────────────
elif st.session_state.page == "Commodity Prices":
    st.title("Live Commodity Prices")
    st.caption("Global futures markets via Yahoo Finance. Refreshed every 5 minutes.")
    cols=st.columns(len(COMMODITIES))
    for col,(name,info) in zip(cols,COMMODITIES.items()):
        price,chg=get_price(info["ticker"])
        with col:
            if price:
                delta=f"+{chg}%" if chg and chg>0 else f"{chg}%"
                st.metric(name,f"{price}",delta)
            else:
                st.metric(name,"---","")
    st.divider()
    selected=st.selectbox("Select commodity for price chart",list(COMMODITIES.keys()))
    hist=get_history(COMMODITIES[selected]["ticker"])
    if not hist.empty:
        fig2=go.Figure()
        fig2.add_trace(go.Scatter(x=hist.index,y=hist["Close"],mode="lines",name=selected,line=dict(color="#ff4400",width=2),fill="tozeroy",fillcolor="rgba(255,68,0,0.08)"))
        fig2.update_layout(**bl(height=320,title=dict(text=f"{selected} - 3 Month Trend",font=dict(color="#fff",size=14)),xaxis=dict(showgrid=True,gridcolor="rgba(255,80,0,0.1)",zeroline=False),yaxis=dict(showgrid=True,gridcolor="rgba(255,80,0,0.1)",zeroline=False,title=COMMODITIES[selected]["unit"])))
        st.plotly_chart(fig2,use_container_width=True,config=cfg())

# ── PRICE FORECAST ──────────────────────────────────────────────────
elif st.session_state.page == "Price Forecast":
    st.title("Commodity Price Forecast")
    st.caption("90-day forecast using Facebook Prophet time-series model on 2 years of historical futures data.")

    try:
        from prophet import Prophet
        prophet_ok=True
    except ImportError:
        prophet_ok=False
        st.error("Prophet not installed. Run: pip3 install prophet --break-system-packages")

    if prophet_ok:
        c1,c2=st.columns(2)
        with c1: selected_fc=st.selectbox("Commodity to forecast",list(COMMODITIES.keys()))
        with c2: horizon=st.slider("Forecast horizon (days)",30,180,90)

        @st.cache_data(ttl=3600)
        def get_forecast(ticker,days):
            try:
                hist=yf.Ticker(ticker).history(period="2y")
                if len(hist)<60: return None,None
                df=hist[["Close"]].reset_index()
                df.columns=["ds","y"]
                df["ds"]=pd.to_datetime(df["ds"]).dt.tz_localize(None)
                m=Prophet(daily_seasonality=False,weekly_seasonality=True,yearly_seasonality=True,changepoint_prior_scale=0.15,interval_width=0.85)
                m.fit(df)
                future=m.make_future_dataframe(periods=days)
                return df,m.predict(future)
            except Exception as e:
                return None,None

        with st.spinner("Running Prophet forecast..."):
            hist_df,fc_df=get_forecast(COMMODITIES[selected_fc]["ticker"],horizon)

        if hist_df is not None and fc_df is not None:
            future_only=fc_df[fc_df["ds"]>hist_df["ds"].max()]
            current=hist_df["y"].iloc[-1]
            forecast_end=future_only["yhat"].iloc[-1]
            change_pct=((forecast_end-current)/current)*100

            fig_fc=go.Figure()
            fig_fc.add_trace(go.Scatter(x=hist_df["ds"],y=hist_df["y"],mode="lines",name="Historical",line=dict(color="#4a6a8a",width=1.5)))
            fig_fc.add_trace(go.Scatter(x=future_only["ds"],y=future_only["yhat"],mode="lines",name=f"{horizon}-Day Forecast",line=dict(color="#ff4400",width=2.5,dash="dot")))
            fig_fc.add_trace(go.Scatter(
                x=list(future_only["ds"])+list(future_only["ds"])[::-1],
                y=list(future_only["yhat_upper"])+list(future_only["yhat_lower"])[::-1],
                fill="toself",fillcolor="rgba(255,68,0,0.12)",line=dict(color="rgba(0,0,0,0)"),name="85% Confidence",
            ))
            fig_fc.update_layout(**bl(height=400,title=dict(text=f"{selected_fc} - {horizon}-Day Forecast",font=dict(color="#fff",size=14)),xaxis=dict(showgrid=True,gridcolor="rgba(255,80,0,0.1)",zeroline=False),yaxis=dict(showgrid=True,gridcolor="rgba(255,80,0,0.1)",zeroline=False,title=COMMODITIES[selected_fc]["unit"]),legend=dict(bgcolor="rgba(10,22,40,0.8)",bordercolor="rgba(255,80,0,0.3)")))
            st.plotly_chart(fig_fc,use_container_width=True,config=cfg())

            k1,k2,k3,k4=st.columns(4)
            k1.metric("Current Price",f"{current:.2f}")
            k2.metric(f"{horizon}-Day Forecast",f"{forecast_end:.2f}")
            k3.metric("Predicted Change",f"{change_pct:+.1f}%")
            k4.metric("Unit",COMMODITIES[selected_fc]["unit"])

            st.markdown("#### Procurement Recommendation")
            if change_pct>10:
                st.markdown(f'<div class="alert-cr">SIGNIFICANT PRICE INCREASE PREDICTED: {selected_fc} forecast +{change_pct:.1f}% in {horizon} days. Consider forward contracts or alternative sourcing now.</div>',unsafe_allow_html=True)
            elif change_pct>3:
                st.markdown(f'<div class="alert-wa">MODERATE PRICE RISE: {selected_fc} expected +{change_pct:.1f}%. Review procurement strategy and buffer stock levels.</div>',unsafe_allow_html=True)
            elif change_pct<-10:
                st.markdown(f'<div class="alert-ok">PRICE DECLINE FORECAST: {selected_fc} may fall {abs(change_pct):.1f}%. Delay large purchases to benefit from lower prices.</div>',unsafe_allow_html=True)
            else:
                st.markdown(f'<div class="alert-ok">STABLE OUTLOOK: {selected_fc} expected range-bound ({change_pct:+.1f}%). No immediate procurement action required.</div>',unsafe_allow_html=True)
        else:
            st.warning("Insufficient historical data. Try another commodity.")

# ── ROUTE ALERTS ────────────────────────────────────────────────────
elif st.session_state.page == "Route Alerts":
    st.title("Global Shipping Route Intelligence")
    st.caption("Key maritime chokepoints and routing disruptions affecting global supply chains")

    CHOKEPOINTS={
        "Bab-el-Mandeb":{"lat":12.5,"lon":43.3,"risk":95,"note":"Red Sea entry. Houthi attacks. 30% global shipping diverted."},
        "Strait of Hormuz":{"lat":26.6,"lon":56.3,"risk":80,"note":"20% global oil. Iran tension. Tanker insurance +40%."},
        "Strait of Malacca":{"lat":2.5,"lon":103.0,"risk":40,"note":"25% global trade. Piracy risk. Stable but critical."},
        "Suez Canal":{"lat":30.5,"lon":32.3,"risk":70,"note":"Traffic down 60% due to Red Sea diversion."},
        "Panama Canal":{"lat":9.0,"lon":-79.5,"risk":55,"note":"Low water levels. 30% capacity reduction."},
        "Taiwan Strait":{"lat":24.5,"lon":119.5,"risk":65,"note":"Military tension. Semiconductor supply chain at risk."},
        "Black Sea":{"lat":43.0,"lon":33.0,"risk":90,"note":"War zone. Grain exports disrupted. Mine risk."},
        "Cape of Good Hope":{"lat":-34.4,"lon":18.5,"risk":20,"note":"Alternate route for Red Sea bypass. +14 days transit."},
    }

    fig3=go.Figure()
    for name,data in CHOKEPOINTS.items():
        r=data["risk"]
        color="#ff0000" if r>=80 else "#ffaa00" if r>=55 else "#00ff88"
        size=18 if r>=80 else 14 if r>=55 else 10
        fig3.add_trace(go.Scattergeo(
            lat=[data["lat"]],lon=[data["lon"]],mode="markers+text",
            marker=dict(size=size,color=color,opacity=0.8,line=dict(color=color,width=2)),
            text=[name],textposition="top center",textfont=dict(color=color,size=9,family="monospace"),
            hovertext=f"<b>{name}</b><br>Risk: {r}/100<br>{data['note']}",
            hovertemplate="%{hovertext}<extra></extra>",name=name,showlegend=False,
        ))
    fig3.update_layout(
        geo=dict(showframe=False,showcoastlines=True,coastlinecolor="rgba(255,80,0,0.3)",showland=True,landcolor="#0a1628",showocean=True,oceancolor="#060d1a",showcountries=True,countrycolor="rgba(255,80,0,0.15)",bgcolor="#060d1a",projection_type="natural earth"),
        plot_bgcolor="#060d1a",paper_bgcolor="#060d1a",margin=dict(l=0,r=0,t=30,b=0),height=480,
        font=dict(color="#8aabb8"),title=dict(text="Global Maritime Chokepoints — Risk Level",font=dict(color="#fff",size=14)),
    )
    st.plotly_chart(fig3,use_container_width=True,config=cfg())
    rows=[{"Level":a["level"],"Region":a["region"],"Impact":a["impact"],"Commodities":a["commodities"]} for a in ALERTS]
    st.dataframe(pd.DataFrame(rows),use_container_width=True,hide_index=True,height=260)

# ── SUPPLY CHAIN INTELLIGENCE ─────────────────────────────────────────
elif st.session_state.page == "Supply Chain":
    st.markdown("## Supply Chain Intelligence")
    st.caption("End-to-end sourcing risk and disruption exposure for major global commodities")
    COMMODITY_CHAINS = {
        "Crude Oil": {"inputs": {"Saudi Arabia": {"risk":45,"note":"OPEC core, geopolitical risk"}, "Russia": {"risk":90,"note":"Sanctioned, rerouted via India"}, "UAE": {"risk":25,"note":"Stable, expanding"}, "US Shale": {"risk":15,"note":"Most stable supplier"}}, "chain": "Extraction to Refining to Tanker to Port to Pipeline to End user", "chokepoints": "Strait of Hormuz (40% global), Suez Canal, Bosphorus"},
        "Iron Ore": {"inputs": {"Australia": {"risk":20,"note":"62% seaborne, stable"}, "Brazil": {"risk":40,"note":"Vale, environmental risk"}, "India": {"risk":30,"note":"Export policy uncertainty"}, "South Africa": {"risk":55,"note":"Rail/port infrastructure weak"}}, "chain": "Mining to Rail to Port to Bulk carrier to Steel mill", "chokepoints": "Pilbara ports, Cape of Good Hope routing"},
        "Copper": {"inputs": {"Chile": {"risk":50,"note":"28% global, strike risk"}, "Peru": {"risk":65,"note":"Political instability"}, "DRC": {"risk":80,"note":"Conflict minerals"}, "China Smelting": {"risk":70,"note":"50% global smelting concentration"}}, "chain": "Mining to Concentrating to Smelting to Refining to Fabrication", "chokepoints": "Chilean ports, Panama Canal"},
        "Wheat": {"inputs": {"Ukraine": {"risk":95,"note":"Active conflict zone"}, "Russia": {"risk":85,"note":"Sanctioned, Black Sea risk"}, "Australia": {"risk":25,"note":"El Nino drought risk"}, "Canada": {"risk":15,"note":"Stable, climate variability"}}, "chain": "Farm to Grain elevator to Rail to Port to Bulk carrier to Mill", "chokepoints": "Black Sea ports, Bosphorus Strait"},
        "Natural Gas": {"inputs": {"Qatar": {"risk":30,"note":"20% global LNG, stable"}, "Australia": {"risk":15,"note":"Most reliable LNG"}, "Russia": {"risk":95,"note":"Sanctioned, cut off from Europe"}, "USA": {"risk":10,"note":"Fastest growing LNG exporter"}}, "chain": "Extraction to Liquefaction to LNG tanker to Regasification to Pipeline to End user", "chokepoints": "Strait of Hormuz, Suez, Panama Canal"},
        "Rare Earths": {"inputs": {"China": {"risk":90,"note":"85% of global processing"}, "Australia": {"risk":20,"note":"Lynas, largest ex-China"}, "USA": {"risk":25,"note":"MP Materials ramping up"}, "Myanmar": {"risk":85,"note":"Military junta instability"}}, "chain": "Mining to Separation to Processing to Magnet/Battery manufacturing", "chokepoints": "Chinese processing monopoly"},
        "Cobalt": {"inputs": {"DRC": {"risk":90,"note":"72% global, conflict minerals"}, "Russia": {"risk":80,"note":"Sanctioned"}, "Australia": {"risk":15,"note":"Clean supply, premium"}, "Philippines": {"risk":40,"note":"Environmental regulation risk"}}, "chain": "Mine to Refinery to Battery precursor to Cell manufacturing to EV", "chokepoints": "DRC production + Chinese refining = double concentration"},
    }
    selected = st.selectbox("Select Commodity", list(COMMODITY_CHAINS.keys()))
    chain_data = COMMODITY_CHAINS[selected]
    inputs = chain_data["inputs"]
    df_chain = pd.DataFrame([{"Supplier": k, "Risk": v["risk"], "Note": v["note"]} for k,v in inputs.items()]).sort_values("Risk", ascending=True)
    colors = ["#ff4400" if r>70 else "#ff9900" if r>40 else "#00cc44" for r in df_chain["Risk"]]
    fig = go.Figure(go.Bar(x=df_chain["Risk"], y=df_chain["Supplier"], orientation="h", marker_color=colors, text=df_chain["Risk"].astype(str)+"/100", textposition="outside", textfont=dict(color="#fff",size=10)))
    fig.update_layout(**bl(height=260, title=dict(text=f"{selected} — Supplier Risk Index", font=dict(color="#fff",size=13)), xaxis=dict(range=[0,120])))
    st.plotly_chart(fig, use_container_width=True, config=cfg())
    cols = st.columns(len(inputs))
    for i, (supplier, data) in enumerate(inputs.items()):
        with cols[i]:
            r = data["risk"]
            c = "#ff4400" if r>70 else "#ff9900" if r>40 else "#00cc44"
            st.markdown(f"<div style='background:rgba(10,22,40,0.9);border:1px solid {c};padding:10px;border-radius:6px'><div style='color:{c};font-weight:700'>{supplier}</div><div style='color:#fff;font-size:1.3rem;font-weight:700'>{r}/100</div><div style='color:#ccc;font-size:.78rem;margin-top:4px'>{data.get('note','')}</div></div>", unsafe_allow_html=True)
    st.markdown("---")
    col1,col2 = st.columns(2)
    with col1:
        st.markdown("**Supply Chain Flow**")
        st.markdown(f"<div style='color:#ccc'>{chain_data['chain']}</div>", unsafe_allow_html=True)
    with col2:
        st.markdown("**Critical Chokepoints**")
        st.markdown(f"<div style='color:#ff9900'>{chain_data['chokepoints']}</div>", unsafe_allow_html=True)

    # Extended intelligence
    EXTENDED = {
        "Crude Oil": {
            "stats": {"Global daily demand":"103M barrels","Seaborne trade":"60% of supply","Avg tanker cost":"$25,000-45,000/day","Disruption buffer":"90-day IEA reserve"},
            "alt_routes": [("Suez Canal blocked","Cape of Good Hope (+14 days, +$1.2M/voyage)"),("Hormuz blocked","Saudi East-West pipeline (limited capacity)"),("Standard route","Persian Gulf → Suez → Med → Europe")],
            "cost_drivers": {"Tanker freight":"8-12% of delivered cost","Insurance (war zone)":"+$0.50-2.00/barrel","Pipeline tariff":"$1-3/barrel","Refining margin":"$8-15/barrel"}
        },
        "Iron Ore": {
            "stats": {"Annual seaborne trade":"1.5B tonnes","China imports":"70% of global seaborne","Avg vessel size":"180,000 DWT Capesize","Freight benchmark":"C3 route (Brazil-China)"},
            "alt_routes": [("Australia to China","~10 days, $12-18/tonne freight"),("Brazil to China","~35 days, $22-28/tonne freight"),("India to China","~8 days, $8-12/tonne freight (when exports allowed)")],
            "cost_drivers": {"Mining cost (Australia)":"$18-22/tonne","Rail to port":"$6-10/tonne","Ocean freight":"$12-28/tonne","Port handling":"$3-5/tonne"}
        },
        "Copper": {
            "stats": {"Annual production":"22M tonnes","Deficit 2024":"500,000 tonnes","LME price range":"$8,000-11,000/tonne","EV demand growth":"+40% by 2030"},
            "alt_routes": [("Chile to Asia","Cape Horn → Pacific, 25 days"),("Chile to Europe","Panama Canal → Atlantic, 20 days"),("DRC to China","Indian Ocean routing, 18 days")],
            "cost_drivers": {"Mining C1 cash cost":"$1.50-2.20/lb","Smelting/refining":"$80-120/tonne RC","Ocean freight":"$60-90/tonne","LME premium":"$80-150/tonne"}
        },
        "Wheat": {
            "stats": {"Annual trade":"200M tonnes","Black Sea share":"30% pre-war","India buffer stock":"50M tonnes","Price range (CBOT)":"$5.50-8.00/bushel"},
            "alt_routes": [("Black Sea (disrupted)","Overland rail via Poland/Romania (+$40/tonne)"),("Alternative: Australia","Longer lead time, +$15-20/tonne premium"),("Alternative: Canada","St Lawrence routing, +8-12 days")],
            "cost_drivers": {"Farm gate (Ukraine)":"$150-180/tonne","Rail to port":"$20-30/tonne","Ocean freight":"$35-55/tonne","Insurance (Black Sea)":"+$15-25/tonne war risk"}
        },
        "Natural Gas": {
            "stats": {"Global LNG trade":"400M tonnes/year","Spot LNG price":"$10-15/MMBtu (Asia)","EU storage":"85-90% full","US Henry Hub":"$2.50-3.50/MMBtu"},
            "alt_routes": [("Russia pipeline (cut off)","Replaced by US LNG (+$4-6/MMBtu landed cost)"),("Qatar to Europe","Suez routing, 18 days"),("US Gulf to Europe","Atlantic crossing, 9 days")],
            "cost_drivers": {"Production cost":"$0.50-2.00/MMBtu","Liquefaction":"$2.50-3.50/MMBtu","Shipping (LNG tanker)":"$1.50-2.50/MMBtu","Regasification":"$0.50-1.00/MMBtu"}
        },
        "Rare Earths": {
            "stats": {"Annual production":"300,000 tonnes REO","China processing share":"85%","Magnet demand growth":"+8% CAGR","US strategic reserve":"30-day supply only"},
            "alt_routes": [("China processed (standard)","Direct to manufacturer"),("Australia (Lynas)","Malaysia processing → Japan/US, +15-20% cost"),("US domestic","Mountain Pass → Texas processing, +25-30% cost premium")],
            "cost_drivers": {"Mining cost":"$5-15/kg REO","Separation/processing":"$10-25/kg","Magnet manufacturing":"$40-80/kg NdFeB","Strategic premium":"20-35% ex-China"}
        },
        "Cobalt": {
            "stats": {"Annual production":"190,000 tonnes","DRC share":"72%","EV battery demand":"70% of consumption","Price range":"$25,000-55,000/tonne"},
            "alt_routes": [("DRC to China (standard)","Indian Ocean → South China Sea, 22 days"),("DRC to Europe","Cape of Good Hope → Atlantic, 28 days"),("Australia supply","Direct Pacific routing, 12 days to Asia")],
            "cost_drivers": {"DRC mining cost":"$12,000-18,000/tonne","Refining (China)":"$4,000-6,000/tonne","Logistics":"$800-1,200/tonne","Ethical premium (ex-DRC)":"+30-50% for certified clean supply"}
        },
    }

    if selected in EXTENDED:
        ext = EXTENDED[selected]
        st.markdown("---")
        st.markdown("### Market Statistics")
        stat_cols = st.columns(len(ext["stats"]))
        for i, (k, v) in enumerate(ext["stats"].items()):
            with stat_cols[i]:
                st.markdown(f"<div style='background:rgba(255,80,0,0.08);border:1px solid rgba(255,80,0,0.2);padding:10px;border-radius:6px;text-align:center'><div style='color:#8aabb8;font-size:.72rem;text-transform:uppercase'>{k}</div><div style='color:#fff;font-weight:700;font-size:.95rem;margin-top:4px'>{v}</div></div>", unsafe_allow_html=True)

        st.markdown("### Alternate Routing Options")
        for route, detail in ext["alt_routes"]:
            st.markdown(f"<div style='background:rgba(10,22,40,0.8);border-left:3px solid #4488ff;padding:10px;margin:6px 0;border-radius:4px'><b style='color:#4488ff'>{route}</b><br><span style='color:#ccc;font-size:.87rem'>{detail}</span></div>", unsafe_allow_html=True)

        st.markdown("### Cost Structure Breakdown")
        cost_cols = st.columns(len(ext["cost_drivers"]))
        for i, (k, v) in enumerate(ext["cost_drivers"].items()):
            with cost_cols[i]:
                st.markdown(f"<div style='background:rgba(10,22,40,0.8);border:1px solid rgba(255,80,0,0.15);padding:10px;border-radius:6px;text-align:center'><div style='color:#8aabb8;font-size:.72rem'>{k}</div><div style='color:#ff9900;font-weight:700;margin-top:4px'>{v}</div></div>", unsafe_allow_html=True)


elif st.session_state.page == "Risk Intelligence":
    st.title("Supply Chain Risk Intelligence")
    st.caption("Country-level exposure analysis and scenario impact planning")

    COUNTRY_COMMODITY={
        "Australia":{"Iron Ore":5,"Coal":10,"LNG":15,"Copper":20},
        "Brazil":{"Iron Ore":15,"Soy":20,"Sugar":10},
        "Russia":{"Gas":95,"Wheat":90,"Steel":85,"Coal":80},
        "Ukraine":{"Wheat":95,"Steel":90,"Sunflower Oil":92},
        "DRC":{"Cobalt":85,"Copper":70,"Coltan":80},
        "Saudi Arabia":{"Oil":60,"Petrochemicals":55},
        "China":{"Rare Earths":40,"Steel":30,"Electronics":35},
        "Indonesia":{"Nickel":30,"Coal":25,"Palm Oil":20},
        "South Africa":{"Platinum":35,"Chrome":40,"Manganese":30},
        "Chile":{"Copper":25,"Lithium":30},
        "India":{"Steel":20,"Pharma":15,"Cotton":25},
    }
    countries=list(COUNTRY_COMMODITY.keys())
    all_comms=sorted(set(c for v in COUNTRY_COMMODITY.values() for c in v.keys()))
    mat=[[COUNTRY_COMMODITY[c].get(cm,0) for cm in all_comms] for c in countries]
    mat_arr=np.array(mat,dtype=float); mat_arr[mat_arr==0]=np.nan
    fig5=go.Figure(go.Heatmap(
        z=mat_arr,x=all_comms,y=countries,
        colorscale=[[0,"#001a0a"],[0.3,"#004d00"],[0.5,"#806000"],[0.7,"#cc4400"],[1,"#ff0000"]],
        zmin=0,zmax=100,text=np.where(np.isnan(mat_arr),"",mat_arr.astype(int).astype(str)),texttemplate="%{text}",
        hovertemplate="<b>%{y} - %{x}</b><br>Risk: %{z:.0f}/100<extra></extra>",
        colorbar=dict(title=dict(text="Risk",font=dict(color="#8aabb8",size=10)),tickfont=dict(color="#8aabb8"),bgcolor="rgba(6,13,26,0.8)",bordercolor="rgba(255,80,0,0.3)",thickness=12),
        xgap=2,ygap=2,textfont=dict(size=9,color="#fff"),
    ))
    fig5.update_layout(**bl(height=420,title=dict(text="Country x Commodity Supply Chain Risk Matrix",font=dict(color="#fff",size=14)),margin=dict(l=0,r=60,t=35,b=0),xaxis=dict(tickangle=-45,tickfont=dict(size=9)),yaxis=dict(tickfont=dict(size=9))))
    st.plotly_chart(fig5,use_container_width=True,config=cfg())

    st.divider()
    st.markdown("#### Scenario Impact Planner")
    scenario=st.selectbox("Select disruption scenario",[
        "Red Sea closure (complete)",
        "Russia-Ukraine escalation",
        "Taiwan Strait blockade",
        "DRC cobalt mine shutdown",
        "Australia iron ore export ban",
        "OPEC+ production cut -20%",
    ])
    SCENARIOS={
        "Red Sea closure (complete)":{"desc":"Full closure of Bab-el-Mandeb. All shipping diverts via Cape of Good Hope.","impacts":[("Shipping costs","+$1,500-2,500/TEU","HIGH"),("Transit time (Asia-Europe)","+14-18 days","HIGH"),("Oil price","+$8-15/barrel","HIGH"),("Steel import cost (India)","+$40-80/tonne","HIGH")]},
        "Russia-Ukraine escalation":{"desc":"Further escalation. Black Sea fully closed. Gas pipelines halted.","impacts":[("Wheat price","+40-60%","CRITICAL"),("European gas price","+80-120%","CRITICAL"),("Steel prices (EU)","+25-40%","HIGH"),("Indian steel exports to EU","+15% opportunity","MODERATE")]},
        "Taiwan Strait blockade":{"desc":"PLA blockade. Semiconductor supply chain severely disrupted.","impacts":[("Semiconductor prices","+200-400%","CRITICAL"),("Auto production","-40% globally","CRITICAL"),("Rare earth prices","+50-100%","HIGH")]},
        "DRC cobalt mine shutdown":{"desc":"Political instability shuts cobalt operations.","impacts":[("Cobalt price","+150-300%","CRITICAL"),("EV battery cost","+30-50%","HIGH")]},
        "Australia iron ore export ban":{"desc":"Hypothetical: Australia restricts iron ore exports to China.","impacts":[("Iron ore price","+80-120%","CRITICAL"),("Indian steel exports","High opportunity","MODERATE")]},
        "OPEC+ production cut -20%":{"desc":"OPEC+ announces coordinated 20% production cut.","impacts":[("Crude oil","+$25-40/barrel","HIGH"),("Steel production energy","+$30-50/tonne","HIGH"),("Bunker fuel","+20-30%","HIGH")]},
    }
    sc=SCENARIOS[scenario]
    st.markdown(f'<div class="alert-wa"><b>Scenario:</b> {sc["desc"]}</div>',unsafe_allow_html=True)
    for metric,impact,level in sc["impacts"]:
        cls="alert-cr" if level=="CRITICAL" else "alert-wa" if level=="HIGH" else "alert-ok"
        badge="CRITICAL" if level=="CRITICAL" else "HIGH" if level=="HIGH" else "MODERATE"
        st.markdown(f'<div class="{cls}"><b>{badge}</b> — {metric}: <b>{impact}</b></div>',unsafe_allow_html=True)

st.markdown('</div>',unsafe_allow_html=True)

# ── WAR ROOM ──────────────────────────────────────────────────────────
if st.session_state.page == "War Room":
    st.markdown("## War Room - Strategic Intelligence")
    st.caption("Geopolitical scenario modeling · Cascade impact · Actionable recommendations")
    SCENARIOS = {
        "Iran closes Strait of Hormuz": {"impacts": {"Crude Oil": (45, "BUY ENERGY ETFs"), "Natural Gas": (30, "HEDGE now"), "Copper": (12, "HOLD"), "Wheat": (8, "MONITOR")}, "risk": 92, "summary": "40% of global LNG passes through Hormuz. Immediate crude spike."},
        "China blockades Taiwan": {"impacts": {"Copper": (60, "BUY copper futures"), "Nickel": (40, "BUY"), "Crude Oil": (25, "HEDGE"), "Wheat": (5, "HOLD")}, "risk": 97, "summary": "90% of advanced chips at risk. Manufacturing halts within 3 months."},
        "Russia expands to Poland": {"impacts": {"Wheat": (80, "BUY grain ETFs NOW"), "Natural Gas": (55, "CRITICAL HEDGE"), "Crude Oil": (35, "BUY"), "Zinc": (20, "BUY")}, "risk": 95, "summary": "NATO Article 5. European energy crisis phase 2."},
        "US-China full trade war": {"impacts": {"Copper": (35, "BUY domestic"), "Crude Oil": (-15, "SHORT"), "Nickel": (25, "BUY"), "Wheat": (10, "MONITOR")}, "risk": 78, "summary": "Supply chains fragment. Domestic producers win."},
        "Saudi cuts oil 30%": {"impacts": {"Crude Oil": (55, "BUY energy NOW"), "Natural Gas": (20, "BUY"), "Copper": (-8, "SELL"), "Wheat": (12, "HEDGE")}, "risk": 85, "summary": "Stagflation trigger. Energy stocks outperform."},
    }
    col1, col2 = st.columns([2,1])
    with col1:
        scenario = st.selectbox("Select Conflict Scenario", list(SCENARIOS.keys()))
    with col2:
        st.metric("Threat Level", f"{SCENARIOS[scenario]['risk']}/100")
    sc = SCENARIOS[scenario]
    st.markdown(f'<div style="background:rgba(255,50,0,0.15);border-left:3px solid #ff4400;padding:12px;border-radius:4px;color:#fff"><b style="color:#ff6633">Assessment:</b> {sc["summary"]}</div>', unsafe_allow_html=True)
    st.markdown("### Cascade Impact Matrix")
    cols = st.columns(len(sc["impacts"]))
    for i, (commodity, (pct, action)) in enumerate(sc["impacts"].items()):
        with cols[i]:
            st.metric(commodity, f"+{pct}%" if pct > 0 else f"{pct}%")
            st.caption(action)
    st.markdown("### Recommended Actions")
    for commodity, (pct, action) in sc["impacts"].items():
        urgency = "IMMEDIATE" if pct > 40 else "THIS WEEK" if pct > 15 else "MONITOR"
        st.markdown(f"**{urgency}** — {commodity}: {action}")
    exposure_data = {c: pct for c, (pct, _) in sc["impacts"].items()}
    fig = go.Figure(go.Bar(x=list(exposure_data.keys()), y=list(exposure_data.values()),
        marker_color=["#ff4400" if v > 30 else "#ff9900" if v > 10 else "#00cc44" for v in exposure_data.values()]))
    fig.update_layout(**bl(title=dict(text="Price Impact % by Commodity", font=dict(color="#fff", size=13)), height=280))
    st.plotly_chart(fig, use_container_width=True, config=cfg())

# ── FINANCE AI ─────────────────────────────────────────────────────────
if st.session_state.page == "Market Signal":
    st.markdown("## Market Signal — Market Intelligence Engine")
    st.caption("AI-generated analysis on commodity movements, macro signals, and trading posture")
    
    SIGNALS = {
        "Crude Oil": {"ticker":"CL=F","macro":"Fed holding rates. Dollar strong. Demand weak from China. Supply tight from OPEC cuts.","posture":"NEUTRAL-BEARISH","action":"Hold existing positions. Wait for $88 resistance break before adding longs.","risk":"Iran escalation = +$15 overnight spike risk"},
        "Gold": {"ticker":"GC=F","macro":"Safe haven demand rising. Central banks buying. Real yields falling.","posture":"BULLISH","action":"Accumulate on dips below $2,300. Target $2,600 by Q4.","risk":"Dollar rally = short-term headwind"},
        "Copper": {"ticker":"HG=F","macro":"China stimulus expected. EV demand structural tailwind. Supply deficit widening.","posture":"STRONG BUY","action":"Buy spot. Add to copper miners (FCX, SCCO). 18-month horizon.","risk":"China disappointment = 20% drawdown risk"},
        "Wheat": {"ticker":"ZW=F","macro":"Black Sea exports disrupted. India export ban extended. El Nino impact on Australian crop.","posture":"BULLISH","action":"Buy wheat futures. Hedge food cost exposure now.","risk":"Ukraine deal extension = sharp reversal"},
        "Natural Gas": {"ticker":"NG=F","macro":"European storage near full. Mild winter expected. LNG export capacity rising.","posture":"BEARISH","action":"Avoid longs. Short rallies above $3.00.","risk":"Cold snap or supply disruption = violent reversal"},
    }
    
    selected = st.selectbox("Select Commodity for AI Analysis", list(SIGNALS.keys()))
    sig = SIGNALS[selected]
    
    col1, col2, col3 = st.columns(3)
    posture_color = {"BULLISH":"#00cc44","STRONG BUY":"#00ff55","BEARISH":"#ff4400","NEUTRAL-BEARISH":"#ff9900"}.get(sig["posture"],"#8aabb8")
    with col1:
        st.metric("AI Posture", sig["posture"])
    
    hist = get_history(sig["ticker"])
    if not hist.empty:
        price = hist["Close"].iloc[-1]
        chg = ((hist["Close"].iloc[-1] - hist["Close"].iloc[-5]) / hist["Close"].iloc[-5]) * 100
        with col2:
            st.metric("Current Price", f"{price:.2f}", f"{chg:+.2f}% 5d")
        with col3:
            vol = hist["Close"].pct_change().std() * 100
            st.metric("Volatility (30d)", f"{vol:.2f}%")
    
    st.markdown("---")
    st.markdown(f"**Macro Context:** {sig['macro']}")
    st.markdown(f"**Recommended Action:** {sig['action']}")
    st.markdown(f'<div style="background:rgba(255,50,0,0.15);border-left:3px solid #ff4400;padding:12px;border-radius:4px;color:#fff"><b style="color:#ff6633">Key Risk:</b> {sig["risk"]}</div>', unsafe_allow_html=True)
    
    if not hist.empty:
        ma20 = hist["Close"].rolling(20).mean()
        ma50 = hist["Close"].rolling(50).mean()
        fig = go.Figure()
        fig.add_trace(go.Scatter(x=hist.index, y=hist["Close"], name="Price", line=dict(color="#ff4400",width=2)))
        fig.add_trace(go.Scatter(x=hist.index, y=ma20, name="MA20", line=dict(color="#4488ff",width=1,dash="dot")))
        fig.add_trace(go.Scatter(x=hist.index, y=ma50, name="MA50", line=dict(color="#ffaa00",width=1,dash="dot")))
        fig.update_layout(**bl(height=300, title=dict(text=f"{selected} — Price + Moving Averages", font=dict(color="#fff",size=13))))
        st.plotly_chart(fig, use_container_width=True, config=cfg())

# ── WINNERS & LOSERS ───────────────────────────────────────────────────
if st.session_state.page == "Winners & Losers":
    st.markdown("## Winners & Losers — Supply Chain Disruption Map")
    st.caption("Which companies and sectors gain or lose from current geopolitical and commodity dynamics")
    
    ANALYSIS = {
        "Red Sea / Suez Disruption": {
            "winners": [
                ("Maersk (via Cape rerouting)", "Higher freight rates", "+$2B revenue upside"),
                ("Indian steel exporters", "Europe seeking alternatives to Suez-dependent routes", "+15-20% order flow"),
                ("Egyptian alternative logistics", "Land bridge demand rising", "Moderate upside"),
                ("Insurance companies (marine)", "Premium surge on rerouted vessels", "+30-40% premium increase"),
            ],
            "losers": [
                ("European auto manufacturers", "Parts delays from Asia", "+$800/car production cost"),
                ("Retail importers (EU/UK)", "Inventory delays 3-6 weeks", "Margin pressure"),
                ("Just-in-time manufacturers", "Buffer stock depletion risk", "HIGH disruption risk"),
            ]
        },
        "China-Taiwan Tension": {
            "winners": [
                ("TSMC alternatives (Samsung, Intel)", "Demand diversification", "Structural long-term gain"),
                ("Indian chip packaging firms", "Friend-shoring beneficiary", "Emerging opportunity"),
                ("Defense contractors globally", "Budget increases", "Strong multi-year tailwind"),
            ],
            "losers": [
                ("Apple", "60% of iPhones assembled near strait", "CRITICAL supply risk"),
                ("Global auto OEMs", "Chip shortage phase 2", "-30-40% production capacity"),
                ("Consumer electronics", "Across the board", "Price spike + shortage"),
            ]
        },
        "Russia-Ukraine War (ongoing)": {
            "winners": [
                ("US LNG exporters (Cheniere)", "Europe replacing Russian gas", "+$15B annual revenue"),
                ("Indian steel mills", "Cheap Russian coking coal", "-$40/tonne input cost advantage"),
                ("Brazilian grain exporters", "Filling wheat/corn gap", "Record export revenues"),
                ("Defense: Rheinmetall, BAE", "NATO rearmament", "Decade-long order books"),
            ],
            "losers": [
                ("European chemical industry (BASF)", "Energy cost 3x baseline", "Plant closures"),
                ("Fertilizer-dependent agriculture", "Natural gas = fertilizer = food cost", "Global food inflation"),
            ]
        }
    }
    
    scenario = st.selectbox("Select Disruption Scenario", list(ANALYSIS.keys()))
    sc = ANALYSIS[scenario]
    
    col1, col2 = st.columns(2)
    with col1:
        st.markdown("### Winners")
        for company, reason, impact in sc["winners"]:
            st.markdown(f"""<div style='background:rgba(0,180,0,0.1);border-left:3px solid #00cc44;padding:10px;margin:6px 0;border-radius:4px'>
            <b style='color:#00cc44'>{company}</b><br>
            <span style='color:#8aabb8;font-size:.85rem'>{reason}</span><br>
            <b style='color:#fff;font-size:.85rem'>{impact}</b></div>""", unsafe_allow_html=True)
    with col2:
        st.markdown("### Losers")
        for company, reason, impact in sc["losers"]:
            st.markdown(f"""<div style='background:rgba(255,50,0,0.1);border-left:3px solid #ff4400;padding:10px;margin:6px 0;border-radius:4px'>
            <b style='color:#ff4400'>{company}</b><br>
            <span style='color:#8aabb8;font-size:.85rem'>{reason}</span><br>
            <b style='color:#fff;font-size:.85rem'>{impact}</b></div>""", unsafe_allow_html=True)

# ── TRADE FLOW INTEL ───────────────────────────────────────────────────
if st.session_state.page == "Trade Flow Intel":
    st.markdown("## Trade Flow Intelligence")
    st.caption("Real-time trade redirection analysis — who is filling the gaps left by disrupted supply chains")
    
    FLOWS = [
        {"commodity":"Wheat","from_country":"Ukraine (disrupted)","to_country":"Russia/Black Sea","alternative":"India, Australia, Canada","india_angle":"India wheat export ban limits upside but domestic prices stabilize","opportunity":"HIGH"},
        {"commodity":"Natural Gas","from_country":"Russia","to_country":"Europe","alternative":"US LNG, Qatar, Norway","india_angle":"India benefits from discounted Russian pipeline gas spot deals","opportunity":"MEDIUM"},
        {"commodity":"Crude Oil","from_country":"Russia (sanctioned)","to_country":"Europe (pre-war)","alternative":"Saudi, UAE, US","india_angle":"India buying Russian Urals at $20-25 discount — massive refinery margin","opportunity":"CRITICAL ADVANTAGE"},
        {"commodity":"Semiconductors","from_country":"Taiwan (risk)","to_country":"Global","alternative":"South Korea, emerging India fabs","india_angle":"India CHIPS act — $10B incentive for fab investment. 5-year horizon.","opportunity":"STRATEGIC"},
        {"commodity":"Coking Coal","from_country":"Russia","to_country":"Europe","alternative":"Australia, Mozambique","india_angle":"India pivoting to Australian coal post-Russia sanctions","opportunity":"MEDIUM"},
        {"commodity":"Fertilizers","from_country":"Russia/Belarus","to_country":"Global","alternative":"Morocco, Middle East, Canada","india_angle":"India fertilizer subsidy bill rising — import dependency risk","opportunity":"HIGH RISK"},
    ]
    
    st.markdown("### Active Trade Redirections")
    for f in FLOWS:
        color = "#ff4400" if f["opportunity"] in ["CRITICAL ADVANTAGE","STRATEGIC"] else "#ffaa00" if f["opportunity"] == "HIGH" else "#4488ff"
        st.markdown(f"""<div style='background:rgba(10,22,40,0.8);border:1px solid rgba(255,80,0,0.2);padding:14px;margin:8px 0;border-radius:6px'>
        <div style='display:flex;justify-content:space-between'>
        <b style='color:#ff6633;font-size:1rem'>{f["commodity"]}</b>
        <span style='background:{color};color:#fff;padding:2px 10px;border-radius:12px;font-size:.75rem;font-weight:700'>{f["opportunity"]}</span>
        </div>
        <div style='color:#8aabb8;font-size:.85rem;margin-top:6px'>
        <b>Disrupted:</b> {f["from_country"]} → {f["to_country"]} &nbsp;|&nbsp; <b>Alternative suppliers:</b> {f["alternative"]}
        </div>
        <div style='color:#fff;font-size:.85rem;margin-top:4px'>India angle: {f["india_angle"]}</div>
        </div>""", unsafe_allow_html=True)

# ── TENDERS & CONTRACTS ────────────────────────────────────────────────
if st.session_state.page == "Tenders & Contracts":
    st.markdown("## Tenders & Contracts Intelligence")
    st.caption("Active and upcoming procurement opportunities in commodity-linked sectors globally")
    
    TENDERS = [
        {"id":"IND-STEEL-2024-047","title":"Indian Railways Steel Rail Procurement","value":"$1.2B","deadline":"2024-09-30","sector":"Steel","country":"India","status":"OPEN","notes":"800,000 tonnes rails. Domestic producers preferred. SAIL, JSW frontrunners."},
        {"id":"EU-LNG-2024-112","title":"European LNG Terminal Expansion — Netherlands","value":"$800M","deadline":"2024-08-15","sector":"Energy","country":"Netherlands","status":"OPEN","notes":"5 MTPA capacity addition. US/Qatar LNG suppliers invited."},
        {"id":"US-DOD-2024-889","title":"US DoD Critical Minerals Stockpile","value":"$2.1B","deadline":"2024-10-31","sector":"Critical Minerals","country":"USA","status":"OPEN","notes":"Cobalt, lithium, rare earths. Friend-shoring clause — non-China supply only."},
        {"id":"KSA-ARAMCO-2024-33","title":"Saudi Aramco Upstream Expansion","value":"$3.5B","deadline":"2024-12-01","sector":"Oil & Gas","country":"Saudi Arabia","status":"UPCOMING","notes":"12 MMBD capacity maintenance. International EPC firms invited."},
        {"id":"IND-COAL-2024-091","title":"Coal India Logistics Modernization","value":"$400M","deadline":"2024-07-20","sector":"Coal","country":"India","status":"CLOSING SOON","notes":"Rail-linked conveyor systems. Siemens, L&T competing."},
        {"id":"AU-IRON-2024-007","title":"Pilbara Iron Ore Port Infrastructure","value":"$900M","deadline":"2024-11-15","sector":"Iron Ore","country":"Australia","status":"OPEN","notes":"BHP/Rio Tinto joint port expansion. Chinese firms excluded."},
    ]
    
    col1, col2 = st.columns(2)
    with col1:
        sector_filter = st.selectbox("Filter by Sector", ["All"] + list(set(t["sector"] for t in TENDERS)))
    with col2:
        status_filter = st.selectbox("Filter by Status", ["All","OPEN","UPCOMING","CLOSING SOON"])
    
    filtered = [t for t in TENDERS if
        (sector_filter == "All" or t["sector"] == sector_filter) and
        (status_filter == "All" or t["status"] == status_filter)]
    
    for t in filtered:
        status_color = {"OPEN":"#00cc44","UPCOMING":"#4488ff","CLOSING SOON":"#ff4400"}.get(t["status"],"#8aabb8")
        st.markdown(f"""<div style='background:rgba(10,22,40,0.8);border:1px solid rgba(255,80,0,0.15);padding:16px;margin:10px 0;border-radius:6px'>
        <div style='display:flex;justify-content:space-between;align-items:center'>
        <b style='color:#fff;font-size:.95rem'>{t["title"]}</b>
        <span style='background:{status_color};color:#000;padding:3px 12px;border-radius:12px;font-size:.75rem;font-weight:700'>{t["status"]}</span>
        </div>
        <div style='color:#ff6633;font-size:1.1rem;font-weight:700;margin:4px 0'>{t["value"]}</div>
        <div style='color:#8aabb8;font-size:.82rem'>{t["country"]} · {t["sector"]} · Deadline: {t["deadline"]} · ID: {t["id"]}</div>
        <div style='color:#ccc;font-size:.85rem;margin-top:6px'>{t["notes"]}</div>
        </div>""", unsafe_allow_html=True)

