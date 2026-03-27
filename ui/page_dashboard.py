"""
Universal Analytics AI - Auto-Dashboard Page
Auto-generates interactive charts from uploaded data with dynamic filters.
"""

import streamlit as st
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import seaborn as sns
import pandas as pd
import numpy as np
from ui.styles import gradient_divider, glass_card


def render_dashboard_page():
    """Render the auto-generated interactive dashboard."""

    st.markdown("# 📊 Auto-Dashboard")
    st.markdown(
        '<p style="color: #8888aa; font-size: 1.1rem;">'
        "Interactive charts auto-generated from your data. Use filters to explore."
        "</p>",
        unsafe_allow_html=True,
    )

    st.markdown(gradient_divider(), unsafe_allow_html=True)

    df = st.session_state.get("combined_df")
    if df is None:
        st.warning("⚠️ Please upload tabular data first on the Upload page.")
        return

    # ---- Filters ----
    filtered_df = _render_filters(df)

    st.markdown(
        f'<p style="color: #8888aa; font-size: 0.9rem;">'
        f"Showing {len(filtered_df)} of {len(df)} rows after filters"
        f"</p>",
        unsafe_allow_html=True,
    )

    st.markdown(gradient_divider(), unsafe_allow_html=True)

    # ---- Auto Charts ----
    numeric_cols = filtered_df.select_dtypes(include=[np.number]).columns.tolist()
    categorical_cols = filtered_df.select_dtypes(include=["object", "category"]).columns.tolist()
    datetime_cols = filtered_df.select_dtypes(include=["datetime64"]).columns.tolist()

    # Try to detect datetime columns stored as strings
    for col in categorical_cols[:]:
        try:
            pd.to_datetime(filtered_df[col], infer_datetime_format=True)
            datetime_cols.append(col)
            categorical_cols.remove(col)
        except (ValueError, TypeError):
            pass

    if not numeric_cols and not categorical_cols:
        st.info("📭 No suitable columns found for visualization.")
        return

    # KPI row
    if numeric_cols:
        st.markdown("### 📈 Key Metrics")
        kpi_cols = st.columns(min(len(numeric_cols), 4))
        for i, col in enumerate(numeric_cols[:4]):
            with kpi_cols[i]:
                val = filtered_df[col].mean()
                st.markdown(
                    glass_card(
                        f"<div style='text-align: center;'>"
                        f"<p style='font-size: 1.8rem; font-weight: 800; color: #729eff !important; margin: 0;'>"
                        f"{val:,.2f}</p>"
                        f"<p style='font-size: 0.8rem; color: #8888aa !important; text-transform: uppercase; "
                        f"letter-spacing: 1px; margin: 4px 0 0 0;'>avg {col}</p>"
                        f"</div>"
                    ),
                    unsafe_allow_html=True,
                )

    st.markdown(gradient_divider(), unsafe_allow_html=True)

    # ---- Chart Grid ----
    chart_count = 0

    # 1. Distribution charts for numeric columns
    if numeric_cols:
        st.markdown("### 📊 Distributions")
        dist_cols = st.columns(2)
        for i, col in enumerate(numeric_cols[:4]):
            with dist_cols[i % 2]:
                try:
                    fig, ax = plt.subplots(figsize=(8, 4))
                    sns.histplot(filtered_df[col].dropna(), kde=True, ax=ax,
                                 color="#729eff", edgecolor="none", alpha=0.7)
                    ax.set_facecolor("#0f0c29")
                    fig.patch.set_facecolor("#0f0c29")
                    ax.tick_params(colors="#8888aa")
                    ax.set_xlabel(col, color="#c8c8e0")
                    ax.set_ylabel("Count", color="#c8c8e0")
                    ax.set_title(f"Distribution of {col}", color="#e0e0ff", fontsize=12)
                    for spine in ax.spines.values():
                        spine.set_color("#333355")
                    plt.tight_layout()
                    st.pyplot(fig)
                    plt.close(fig)
                    chart_count += 1
                except Exception:
                    plt.close("all")

    # 2. Bar charts for categorical columns
    if categorical_cols:
        st.markdown("### 📋 Categories")
        cat_cols_layout = st.columns(2)
        for i, col in enumerate(categorical_cols[:4]):
            with cat_cols_layout[i % 2]:
                try:
                    top_values = filtered_df[col].value_counts().head(10)
                    fig, ax = plt.subplots(figsize=(8, 4))
                    bars = ax.barh(
                        top_values.index.astype(str),
                        top_values.values,
                        color=sns.color_palette("cool", len(top_values)),
                        edgecolor="none",
                    )
                    ax.set_facecolor("#0f0c29")
                    fig.patch.set_facecolor("#0f0c29")
                    ax.tick_params(colors="#8888aa")
                    ax.set_xlabel("Count", color="#c8c8e0")
                    ax.set_title(f"Top {col}", color="#e0e0ff", fontsize=12)
                    for spine in ax.spines.values():
                        spine.set_color("#333355")
                    ax.invert_yaxis()
                    plt.tight_layout()
                    st.pyplot(fig)
                    plt.close(fig)
                    chart_count += 1
                except Exception:
                    plt.close("all")

    # 3. Correlation heatmap (if 2+ numeric cols)
    if len(numeric_cols) >= 2:
        st.markdown("### 🔥 Correlation Heatmap")
        try:
            fig, ax = plt.subplots(figsize=(10, 6))
            corr = filtered_df[numeric_cols].corr()
            mask = np.triu(np.ones_like(corr, dtype=bool))
            sns.heatmap(
                corr, mask=mask, annot=True, fmt=".2f",
                cmap="cool", ax=ax, linewidths=0.5,
                cbar_kws={"shrink": 0.8},
                annot_kws={"size": 9, "color": "#e0e0ff"},
            )
            ax.set_facecolor("#0f0c29")
            fig.patch.set_facecolor("#0f0c29")
            ax.tick_params(colors="#8888aa")
            ax.set_title("Feature Correlation Matrix", color="#e0e0ff", fontsize=14)
            plt.tight_layout()
            st.pyplot(fig)
            plt.close(fig)
            chart_count += 1
        except Exception:
            plt.close("all")

    # 4. Scatter plot (first 2 numeric cols)
    if len(numeric_cols) >= 2:
        st.markdown("### 🔵 Scatter Plot")
        sc_col1, sc_col2 = st.columns(2)
        with sc_col1:
            x_col = st.selectbox("X-axis", numeric_cols, index=0, key="scatter_x")
        with sc_col2:
            y_col = st.selectbox("Y-axis", numeric_cols, index=min(1, len(numeric_cols) - 1), key="scatter_y")

        color_col = None
        if categorical_cols:
            color_col = st.selectbox("Color by (optional)", ["None"] + categorical_cols, key="scatter_color")
            if color_col == "None":
                color_col = None

        try:
            fig, ax = plt.subplots(figsize=(10, 6))
            if color_col and color_col in filtered_df.columns:
                unique_cats = filtered_df[color_col].nunique()
                if unique_cats <= 10:
                    for cat in filtered_df[color_col].unique()[:10]:
                        subset = filtered_df[filtered_df[color_col] == cat]
                        ax.scatter(subset[x_col], subset[y_col], label=str(cat), alpha=0.6, s=30)
                    ax.legend(fontsize=8, facecolor="#1a1a2e", edgecolor="#333355", labelcolor="#c8c8e0")
                else:
                    ax.scatter(filtered_df[x_col], filtered_df[y_col], alpha=0.5, s=30, color="#729eff")
            else:
                ax.scatter(filtered_df[x_col], filtered_df[y_col], alpha=0.5, s=30, color="#729eff")

            ax.set_facecolor("#0f0c29")
            fig.patch.set_facecolor("#0f0c29")
            ax.tick_params(colors="#8888aa")
            ax.set_xlabel(x_col, color="#c8c8e0")
            ax.set_ylabel(y_col, color="#c8c8e0")
            ax.set_title(f"{x_col} vs {y_col}", color="#e0e0ff", fontsize=14)
            for spine in ax.spines.values():
                spine.set_color("#333355")
            plt.tight_layout()
            st.pyplot(fig)
            plt.close(fig)
            chart_count += 1
        except Exception:
            plt.close("all")

    st.markdown(gradient_divider(), unsafe_allow_html=True)

    # 5. Anomaly Detection
    if numeric_cols:
        st.markdown("### 🚨 Anomaly Detection")
        anom_col1, anom_col2 = st.columns(2)
        with anom_col1:
            anom_method = st.selectbox("Method", ["IQR", "Z-Score"], key="anom_method")
        with anom_col2:
            anom_sens = st.slider(
                "Sensitivity",
                0.5, 5.0,
                1.5 if anom_method == "IQR" else 3.0,
                0.5,
                key="anom_sens",
            )

        from modules.anomaly_detector import detect_anomalies
        results = detect_anomalies(filtered_df, method=anom_method.lower().replace("-", ""), sensitivity=anom_sens)

        if results["total_anomalies"] > 0:
            st.warning(f"🚨 Found **{results['total_anomalies']}** anomalies across {len(results['columns'])} columns")
            for col_name, info in results["columns"].items():
                with st.expander(f"⚠️ {col_name} — {info['count']} anomalies ({info['percentage']:.1f}%)"):
                    st.caption(
                        f"Normal range: [{info['normal_range']['min']:.2f}, {info['normal_range']['max']:.2f}] | "
                        f"Anomaly range: [{info['min_anomaly']:.2f}, {info['max_anomaly']:.2f}]"
                    )
                    anomaly_df = pd.DataFrame({
                        "Index": info["indices"][:10],
                        "Value": info["values"][:10],
                    })
                    st.dataframe(anomaly_df, use_container_width=True)
        else:
            st.success("✅ No anomalies detected with current settings.")

    st.markdown(gradient_divider(), unsafe_allow_html=True)
    st.markdown(
        f'<p style="text-align: center; color: #8888aa;">'
        f"📊 {chart_count} charts generated from your data"
        f"</p>",
        unsafe_allow_html=True,
    )


def _render_filters(df: pd.DataFrame) -> pd.DataFrame:
    """Render dynamic filters and return filtered DataFrame."""
    filtered = df.copy()

    categorical_cols = df.select_dtypes(include=["object", "category"]).columns.tolist()
    numeric_cols = df.select_dtypes(include=[np.number]).columns.tolist()

    # Only show filters if there are reasonable filter candidates
    filter_cats = [c for c in categorical_cols if 2 <= df[c].nunique() <= 50]
    filter_nums = [c for c in numeric_cols if df[c].nunique() > 1]

    if not filter_cats and not filter_nums:
        return filtered

    with st.expander("🔍 Filters", expanded=False):
        # Categorical filters
        if filter_cats:
            cat_filter_cols = st.columns(min(len(filter_cats), 3))
            for i, col in enumerate(filter_cats[:3]):
                with cat_filter_cols[i]:
                    options = ["All"] + sorted(df[col].dropna().unique().astype(str).tolist())
                    selected = st.selectbox(f"📋 {col}", options, key=f"filter_{col}")
                    if selected != "All":
                        filtered = filtered[filtered[col].astype(str) == selected]

        # Numeric range filters
        if filter_nums:
            num_filter_cols = st.columns(min(len(filter_nums), 3))
            for i, col in enumerate(filter_nums[:3]):
                with num_filter_cols[i]:
                    min_val = float(df[col].min())
                    max_val = float(df[col].max())
                    if min_val < max_val:
                        values = st.slider(
                            f"📊 {col}",
                            min_val, max_val, (min_val, max_val),
                            key=f"slider_{col}",
                        )
                        filtered = filtered[
                            (filtered[col] >= values[0]) & (filtered[col] <= values[1])
                        ]

    return filtered
