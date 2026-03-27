"""
Universal Analytics AI - Predictive Analytics Page
Simple ML model training, forecasting, and classification.
"""

import streamlit as st
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from ui.styles import gradient_divider, glass_card


def render_predict_page():
    """Render the predictive analytics page."""

    st.markdown("# 🔮 Predictive Analytics")
    st.markdown(
        '<p style="color: #8888aa; font-size: 1.1rem;">'
        "Train simple ML models on your data. Forecast trends and classify patterns."
        "</p>",
        unsafe_allow_html=True,
    )

    st.markdown(gradient_divider(), unsafe_allow_html=True)

    df = st.session_state.get("combined_df")
    if df is None:
        st.warning("⚠️ Please upload tabular data first on the Upload page.")
        return

    numeric_cols = df.select_dtypes(include=[np.number]).columns.tolist()
    if len(numeric_cols) < 2:
        st.info("📭 Need at least 2 numeric columns for prediction.")
        return

    # ---- Model Configuration ----
    st.markdown("### ⚙️ Configure Model")

    model_type = st.selectbox(
        "🧠 Model Type",
        ["Linear Regression", "Polynomial Regression", "Moving Average Forecast"],
    )

    col1, col2 = st.columns(2)
    with col1:
        target_col = st.selectbox("🎯 Target (Y)", numeric_cols, index=len(numeric_cols) - 1)
    with col2:
        feature_cols = st.multiselect(
            "📊 Features (X)",
            [c for c in numeric_cols if c != target_col],
            default=[c for c in numeric_cols if c != target_col][:3],
        )

    if not feature_cols:
        st.warning("Please select at least one feature column.")
        return

    if st.button("🚀 Train Model", type="primary", use_container_width=True):
        _train_and_display(df, feature_cols, target_col, model_type)


def _train_and_display(df, feature_cols, target_col, model_type):
    """Train model and display results."""
    from sklearn.model_selection import train_test_split
    from sklearn.metrics import mean_squared_error, r2_score, mean_absolute_error

    # Prepare data
    clean_df = df[feature_cols + [target_col]].dropna()
    if len(clean_df) < 10:
        st.error("❌ Not enough data rows after removing missing values (need ≥10).")
        return

    X = clean_df[feature_cols].values
    y = clean_df[target_col].values

    if model_type == "Moving Average Forecast":
        _moving_average_forecast(y, target_col)
        return

    # Train/test split
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

    if model_type == "Linear Regression":
        from sklearn.linear_model import LinearRegression
        model = LinearRegression()
    else:  # Polynomial
        from sklearn.preprocessing import PolynomialFeatures
        from sklearn.linear_model import LinearRegression
        from sklearn.pipeline import make_pipeline
        degree = st.session_state.get("poly_degree", 2)
        model = make_pipeline(PolynomialFeatures(degree), LinearRegression())

    with st.spinner("🧠 Training model..."):
        model.fit(X_train, y_train)
        y_pred_train = model.predict(X_train)
        y_pred_test = model.predict(X_test)

    # Metrics
    st.markdown(gradient_divider(), unsafe_allow_html=True)
    st.markdown("### 📊 Model Performance")

    met_cols = st.columns(3)
    r2 = r2_score(y_test, y_pred_test)
    rmse = np.sqrt(mean_squared_error(y_test, y_pred_test))
    mae = mean_absolute_error(y_test, y_pred_test)

    met_cols[0].markdown(
        glass_card(f"<div style='text-align:center;'>"
                   f"<p style='font-size:1.8rem;font-weight:800;color:#729eff!important;margin:0;'>{r2:.3f}</p>"
                   f"<p style='font-size:0.8rem;color:#8888aa!important;margin:4px 0 0;'>R² Score</p></div>"),
        unsafe_allow_html=True,
    )
    met_cols[1].markdown(
        glass_card(f"<div style='text-align:center;'>"
                   f"<p style='font-size:1.8rem;font-weight:800;color:#a78bfa!important;margin:0;'>{rmse:.2f}</p>"
                   f"<p style='font-size:0.8rem;color:#8888aa!important;margin:4px 0 0;'>RMSE</p></div>"),
        unsafe_allow_html=True,
    )
    met_cols[2].markdown(
        glass_card(f"<div style='text-align:center;'>"
                   f"<p style='font-size:1.8rem;font-weight:800;color:#f472b6!important;margin:0;'>{mae:.2f}</p>"
                   f"<p style='font-size:0.8rem;color:#8888aa!important;margin:4px 0 0;'>MAE</p></div>"),
        unsafe_allow_html=True,
    )

    # Actual vs Predicted chart
    st.markdown("### 📈 Actual vs Predicted")
    fig, ax = plt.subplots(figsize=(10, 5))
    ax.scatter(y_test, y_pred_test, alpha=0.5, s=30, color="#729eff", label="Test Data")
    min_val = min(y_test.min(), y_pred_test.min())
    max_val = max(y_test.max(), y_pred_test.max())
    ax.plot([min_val, max_val], [min_val, max_val], "r--", alpha=0.7, label="Perfect Prediction")
    ax.set_xlabel("Actual", color="#c8c8e0")
    ax.set_ylabel("Predicted", color="#c8c8e0")
    ax.set_title(f"{model_type} — {target_col}", color="#e0e0ff", fontsize=14)
    ax.set_facecolor("#0f0c29")
    fig.patch.set_facecolor("#0f0c29")
    ax.tick_params(colors="#8888aa")
    ax.legend(facecolor="#1a1a2e", edgecolor="#333355", labelcolor="#c8c8e0")
    for spine in ax.spines.values():
        spine.set_color("#333355")
    plt.tight_layout()
    st.pyplot(fig)
    plt.close(fig)

    # Residuals
    st.markdown("### 📉 Residuals Distribution")
    residuals = y_test - y_pred_test
    fig2, ax2 = plt.subplots(figsize=(10, 4))
    ax2.hist(residuals, bins=30, color="#a78bfa", edgecolor="none", alpha=0.7)
    ax2.axvline(x=0, color="#ff6b6b", linestyle="--", alpha=0.7)
    ax2.set_xlabel("Residual", color="#c8c8e0")
    ax2.set_ylabel("Count", color="#c8c8e0")
    ax2.set_facecolor("#0f0c29")
    fig2.patch.set_facecolor("#0f0c29")
    ax2.tick_params(colors="#8888aa")
    for spine in ax2.spines.values():
        spine.set_color("#333355")
    plt.tight_layout()
    st.pyplot(fig2)
    plt.close(fig2)

    # Feature importance (linear regression only)
    if model_type == "Linear Regression" and hasattr(model, "coef_"):
        st.markdown("### 🏆 Feature Importance")
        importance = pd.DataFrame({
            "Feature": feature_cols,
            "Coefficient": model.coef_,
            "Abs Importance": np.abs(model.coef_),
        }).sort_values("Abs Importance", ascending=False)
        st.dataframe(importance, use_container_width=True)


def _moving_average_forecast(y, col_name):
    """Simple moving average forecast."""
    window = 5

    st.markdown(gradient_divider(), unsafe_allow_html=True)
    st.markdown("### 📈 Moving Average Forecast")

    ma = pd.Series(y).rolling(window=window).mean()
    forecast_steps = min(20, len(y) // 5)
    last_val = ma.dropna().iloc[-1] if not ma.dropna().empty else y[-1]
    forecast = [last_val] * forecast_steps

    fig, ax = plt.subplots(figsize=(12, 5))
    ax.plot(range(len(y)), y, alpha=0.5, color="#729eff", label="Actual", linewidth=1)
    ax.plot(range(len(y)), ma, color="#a78bfa", label=f"MA({window})", linewidth=2)
    ax.plot(
        range(len(y), len(y) + forecast_steps),
        forecast, "--", color="#f472b6", label="Forecast", linewidth=2,
    )
    ax.axvline(x=len(y) - 1, color="#555577", linestyle=":", alpha=0.5)
    ax.set_xlabel("Index", color="#c8c8e0")
    ax.set_ylabel(col_name, color="#c8c8e0")
    ax.set_title(f"Moving Average Forecast — {col_name}", color="#e0e0ff", fontsize=14)
    ax.set_facecolor("#0f0c29")
    fig.patch.set_facecolor("#0f0c29")
    ax.tick_params(colors="#8888aa")
    ax.legend(facecolor="#1a1a2e", edgecolor="#333355", labelcolor="#c8c8e0")
    for spine in ax.spines.values():
        spine.set_color("#333355")
    plt.tight_layout()
    st.pyplot(fig)
    plt.close(fig)
