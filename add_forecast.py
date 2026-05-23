with open('app.py') as f:
    code = f.read()

# Add Price Forecast to PAGES
code = code.replace(
    'PAGES = ["Threat Map", "Commodity Prices", "Route Alerts", "Steel Supply Chain", "Risk Intelligence"]',
    'PAGES = ["Threat Map", "Commodity Prices", "Price Forecast", "Route Alerts", "Steel Supply Chain", "Risk Intelligence"]'
)

# Add forecast page before the closing st.markdown
FORECAST_CODE = '''
# ═══════════════════════════════════════════════════
# PRICE FORECAST
# ═══════════════════════════════════════════════════
elif st.session_state.page == "Price Forecast":
    st.markdown("## 📈 Commodity Price Forecast")
    st.caption("90-day price forecast using Facebook Prophet time-series model. Based on 2 years of historical futures data.")

    try:
        from prophet import Prophet
        prophet_ok = True
    except ImportError:
        prophet_ok = False
        st.error("Prophet not installed. Run: pip3 install prophet --break-system-packages")

    if prophet_ok:
        col1, col2 = st.columns(2)
        with col1:
            selected_fc = st.selectbox("Select commodity to forecast", list(COMMODITIES.keys()), key="fc_sel")
        with col2:
            horizon = st.slider("Forecast horizon (days)", 30, 180, 90)

        @st.cache_data(ttl=3600)
        def get_forecast(ticker, days):
            import yfinance as yf
            import pandas as pd
            from prophet import Prophet
            try:
                t = yf.Ticker(ticker)
                hist = t.history(period="2y")
                if len(hist) < 60:
                    return None, None
                df = hist[["Close"]].reset_index()
                df.columns = ["ds", "y"]
                df["ds"] = pd.to_datetime(df["ds"]).dt.tz_localize(None)

                m = Prophet(
                    daily_seasonality=False,
                    weekly_seasonality=True,
                    yearly_seasonality=True,
                    changepoint_prior_scale=0.15,
                    interval_width=0.85,
                )
                m.fit(df)
                future = m.make_future_dataframe(periods=days)
                forecast = m.predict(future)
                return df, forecast
            except Exception as e:
                return None, None

        with st.spinner("Running Prophet forecast model..."):
            hist_df, fc_df = get_forecast(COMMODITIES[selected_fc]["ticker"], horizon)

        if hist_df is not None and fc_df is not None:
            # Main forecast chart
            fig_fc = go.Figure()

            # Historical
            fig_fc.add_trace(go.Scatter(
                x=hist_df["ds"], y=hist_df["y"],
                mode="lines", name="Historical",
                line=dict(color="#4a6a8a", width=1.5),
            ))

            # Forecast
            future_only = fc_df[fc_df["ds"] > hist_df["ds"].max()]
            fig_fc.add_trace(go.Scatter(
                x=future_only["ds"], y=future_only["yhat"],
                mode="lines", name=f"{horizon}-day Forecast",
                line=dict(color="#ff4400", width=2.5, dash="dot"),
            ))

            # Confidence interval
            fig_fc.add_trace(go.Scatter(
                x=list(future_only["ds"]) + list(future_only["ds"])[::-1],
                y=list(future_only["yhat_upper"]) + list(future_only["yhat_lower"])[::-1],
                fill="toself",
                fillcolor="rgba(255,68,0,0.12)",
                line=dict(color="rgba(255,0,0,0)"),
                name="85% Confidence Interval",
            ))

            # Current price line
            current = hist_df["y"].iloc[-1]
            forecast_end = future_only["yhat"].iloc[-1]
            change_pct = ((forecast_end - current) / current) * 100

            fig_fc.update_layout(
                plot_bgcolor="#0a1628", paper_bgcolor="#0a1628",
                font=dict(color="#8aabb8", size=11),
                height=400, margin=dict(l=0,r=0,t=35,b=0),
                title=dict(
                    text=f"{selected_fc} — {horizon}-Day Prophet Forecast",
                    font=dict(color="#fff", size=14)
                ),
                xaxis=dict(showgrid=True, gridcolor="rgba(255,80,0,0.1)", zeroline=False),
                yaxis=dict(showgrid=True, gridcolor="rgba(255,80,0,0.1)", zeroline=False,
                           title=COMMODITIES[selected_fc]["unit"]),
                legend=dict(bgcolor="rgba(10,22,40,0.8)", bordercolor="rgba(255,80,0,0.3)"),
            )
            st.plotly_chart(fig_fc, use_container_width=True, config={"displayModeBar":False})

            # KPIs
            k1,k2,k3,k4 = st.columns(4)
            direction = "▲" if change_pct > 0 else "▼"
            color = "#ff2200" if change_pct > 5 else "#00ff88" if change_pct < -5 else "#ffaa00"
            k1.metric("Current Price", f"{current:.2f}")
            k2.metric(f"{horizon}-Day Forecast", f"{forecast_end:.2f}")
            k3.metric("Predicted Change", f"{direction} {abs(change_pct):.1f}%")
            k4.metric("Unit", COMMODITIES[selected_fc]["unit"])

            # Supply chain implication
            st.markdown("#### Supply Chain Implication")
            if change_pct > 10:
                st.markdown(f'<div class="alert-cr">🔴 SIGNIFICANT PRICE INCREASE PREDICTED: {selected_fc} forecast to rise {change_pct:.1f}% in {horizon} days. Consider forward contracts or alternative sourcing now.</div>', unsafe_allow_html=True)
            elif change_pct > 3:
                st.markdown(f'<div class="alert-wa">🟡 MODERATE PRICE RISE: {selected_fc} expected to increase {change_pct:.1f}%. Review procurement strategy and buffer stock levels.</div>', unsafe_allow_html=True)
            elif change_pct < -10:
                st.markdown(f'<div class="alert-ok">🟢 PRICE DECLINE FORECAST: {selected_fc} may fall {abs(change_pct):.1f}%. Delay large purchases if possible to benefit from lower prices.</div>', unsafe_allow_html=True)
            else:
                st.markdown(f'<div class="alert-ok">🟢 STABLE OUTLOOK: {selected_fc} expected to remain range-bound ({change_pct:+.1f}%). No immediate procurement action required.</div>', unsafe_allow_html=True)

            # Multi-commodity comparison
            st.markdown("---")
            st.markdown("#### Multi-Commodity 30-Day Forecast Comparison")
            st.caption("Forecasted % price change over next 30 days across all tracked commodities")

            comparison_data = []
            progress = st.progress(0)
            for idx, (name, info) in enumerate(COMMODITIES.items()):
                progress.progress((idx+1)/len(COMMODITIES))
                h, f = get_forecast(info["ticker"], 30)
                if h is not None and f is not None:
                    cur_p = h["y"].iloc[-1]
                    future_p = f[f["ds"] > h["ds"].max()]["yhat"].iloc[-1] if len(f[f["ds"] > h["ds"].max()]) > 0 else cur_p
                    chg = ((future_p - cur_p) / cur_p) * 100
                    comparison_data.append({"Commodity": f"{info['icon']} {name}", "Change %": round(chg,2), "Current": round(cur_p,2), "30d Forecast": round(future_p,2)})
            progress.empty()

            if comparison_data:
                df_comp = pd.DataFrame(comparison_data).sort_values("Change %")
                colors_comp = ["#00ff88" if c < 0 else "#ff2200" for c in df_comp["Change %"]]
                fig_comp = go.Figure(go.Bar(
                    x=df_comp["Change %"], y=df_comp["Commodity"],
                    orientation="h",
                    marker_color=colors_comp,
                    text=[f"{v:+.1f}%" for v in df_comp["Change %"]],
                    textposition="outside",
                    textfont=dict(color="#fff", size=10),
                ))
                fig_comp.update_layout(
                    plot_bgcolor="#0a1628", paper_bgcolor="#0a1628",
                    font=dict(color="#8aabb8", size=11),
                    height=300, margin=dict(l=0,r=70,t=25,b=0),
                    xaxis=dict(title="Forecasted 30-Day Change (%)", showgrid=True, gridcolor="rgba(255,80,0,0.1)", zeroline=True, zerolinecolor="rgba(255,255,255,0.2)"),
                    yaxis=dict(title=""),
                )
                st.plotly_chart(fig_comp, use_container_width=True, config={"displayModeBar":False})
                st.dataframe(df_comp, use_container_width=True, hide_index=True)
        else:
            st.warning("Insufficient historical data for this commodity. Try another.")

'''

# Insert the forecast page before the closing div
code = code.replace(
    "elif st.session_state.page == \"Risk Intelligence\":",
    FORECAST_CODE + "\n    elif st.session_state.page == \"Risk Intelligence\":"
)

with open('app.py', 'w') as f:
    f.write(code)

print(f"Done. App is now {len(code.splitlines())} lines")
