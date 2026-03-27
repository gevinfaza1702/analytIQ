"""
Universal Analytics AI - Time Series Decomposition Page
Decompose time series data into Trend, Seasonality, and Residuals.
"""

import streamlit as st
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from ui.styles import gradient_divider, glass_card


def render_timeseries_page():
    """Render the time series decomposition page."""

    st.markdown("# 📈 Time Series Analysis")
    st.markdown(
        '<p style="color: #8888aa; font-size: 1.1rem;">'
        "Decompose time series into Trend, Seasonality, and Residuals."
        "</p>",
        unsafe_allow_html=True,
    )

    st.markdown(gradient_divider(), unsafe_allow_html=True)

    df = st.session_state.get("combined_df")
    if df is None:
        st.warning("⚠️ Please upload data first on the Upload page.")
        return

    numeric_cols = df.select_dtypes(include=[np.number]).columns.tolist()
    if not numeric_cols:
        st.info("📭 No numeric columns found for time series analysis.")
        return

    # Config
    col1, col2, col3 = st.columns(3)
    with col1:
        value_col = st.selectbox("📊 Value Column", numeric_cols)
    with col2:
        # Try to auto-detect date/index column
        all_cols = ["(Use Row Index)"] + df.columns.tolist()
        index_col = st.selectbox("📅 Time/Index Column", all_cols)
    with col3:
        period = st.number_input("🔄 Seasonal Period", min_value=2, max_value=365, value=7)

    model_type = st.radio("📐 Decomposition Model", ["additive", "multiplicative"], horizontal=True)

    if st.button("📈 Decompose", type="primary", use_container_width=True):
        _decompose(df, value_col, index_col, period, model_type)


def _decompose(df, value_col, index_col, period, model_type):
    """Perform time series decomposition."""
    from statsmodels.tsa.seasonal import seasonal_decompose

    series = df[value_col].dropna()

    if len(series) < period * 2:
        st.error(f"❌ Need at least {period * 2} data points for period={period}. Got {len(series)}.")
        return

    # Set time index if available
    if index_col != "(Use Row Index)":
        try:
            time_index = pd.to_datetime(df[index_col])
            series.index = time_index[:len(series)]
        except Exception:
            pass  # Fall back to numeric index

    try:
        result = seasonal_decompose(series, model=model_type, period=period)
    except Exception as e:
        st.error(f"❌ Decomposition failed: {str(e)}")
        return

    st.markdown(gradient_divider(), unsafe_allow_html=True)
    st.markdown("### 📊 Decomposition Results")

    # 4-panel chart
    fig, axes = plt.subplots(4, 1, figsize=(12, 10), sharex=True)

    components = [
        ("Observed", series, "#729eff"),
        ("Trend", result.trend, "#a78bfa"),
        ("Seasonal", result.seasonal, "#f472b6"),
        ("Residual", result.resid, "#4ade80"),
    ]

    for ax, (title, data, color) in zip(axes, components):
        ax.plot(data, color=color, linewidth=1.5)
        ax.set_ylabel(title, color="#c8c8e0", fontsize=10)
        ax.set_facecolor("#0f0c29")
        ax.tick_params(colors="#8888aa", labelsize=8)
        for spine in ax.spines.values():
            spine.set_color("#333355")

    fig.patch.set_facecolor("#0f0c29")
    fig.suptitle(
        f"Time Series Decomposition — {value_col} ({model_type})",
        color="#e0e0ff", fontsize=14, y=0.98,
    )
    plt.tight_layout(rect=[0, 0, 1, 0.96])
    st.pyplot(fig)
    plt.close(fig)

    # Stats
    st.markdown("### 📊 Component Statistics")
    stats_cols = st.columns(3)

    trend_clean = result.trend.dropna()
    seasonal_clean = result.seasonal.dropna()
    resid_clean = result.resid.dropna()

    stats_data = [
        ("Trend", trend_clean, "#a78bfa"),
        ("Seasonal", seasonal_clean, "#f472b6"),
        ("Residual", resid_clean, "#4ade80"),
    ]

    for i, (name, comp, color) in enumerate(stats_data):
        stats_cols[i].markdown(
            glass_card(
                f"<div style='text-align:center;'>"
                f"<p style='font-size:0.8rem;color:#8888aa!important;margin:0;'>{name}</p>"
                f"<p style='font-size:1.2rem;font-weight:700;color:{color}!important;margin:4px 0;'>"
                f"μ={comp.mean():.2f}</p>"
                f"<p style='font-size:0.75rem;color:#8888aa!important;margin:0;'>"
                f"σ={comp.std():.2f} | Range: [{comp.min():.2f}, {comp.max():.2f}]</p></div>"
            ),
            unsafe_allow_html=True,
        )

    # Strength metrics
    st.markdown("### 💪 Signal Strength")
    total_var = series.var()
    trend_strength = 1 - (resid_clean.var() / (trend_clean.var() + resid_clean.var())) if (trend_clean.var() + resid_clean.var()) > 0 else 0
    seasonal_strength = 1 - (resid_clean.var() / (seasonal_clean.var() + resid_clean.var())) if (seasonal_clean.var() + resid_clean.var()) > 0 else 0

    str_cols = st.columns(2)
    str_cols[0].metric("📈 Trend Strength", f"{max(0, trend_strength):.1%}")
    str_cols[1].metric("🔄 Seasonality Strength", f"{max(0, seasonal_strength):.1%}")
