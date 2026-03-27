"""
Universal Analytics AI - A/B Test Analyzer Page
Statistical significance testing for A/B experiments.
"""

import streamlit as st
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from ui.styles import gradient_divider, glass_card


def render_abtest_page():
    """Render the A/B test analyzer page."""

    st.markdown("# 🧪 A/B Test Analyzer")
    st.markdown(
        '<p style="color: #8888aa; font-size: 1.1rem;">'
        "Test statistical significance between two groups."
        "</p>",
        unsafe_allow_html=True,
    )

    st.markdown(gradient_divider(), unsafe_allow_html=True)

    input_mode = st.radio("📊 Input Mode", ["From Uploaded Data", "Manual Input"], horizontal=True)

    if input_mode == "From Uploaded Data":
        _from_data()
    else:
        _manual_input()


def _from_data():
    """A/B test using uploaded DataFrame columns."""
    df = st.session_state.get("combined_df")
    if df is None:
        st.warning("⚠️ Please upload data first on the Upload page.")
        return

    numeric_cols = df.select_dtypes(include=[np.number]).columns.tolist()
    categorical_cols = df.select_dtypes(include=["object", "category"]).columns.tolist()

    if not numeric_cols:
        st.info("📭 No numeric columns for testing.")
        return

    col1, col2 = st.columns(2)
    with col1:
        metric_col = st.selectbox("📊 Metric Column (numeric)", numeric_cols)
    with col2:
        if categorical_cols:
            group_col = st.selectbox("👥 Group Column (A/B)", categorical_cols)
        else:
            st.info("No categorical column to define groups.")
            return

    unique_groups = df[group_col].dropna().unique()
    if len(unique_groups) < 2:
        st.warning("⚠️ Need at least 2 groups for A/B testing.")
        return

    grp_cols = st.columns(2)
    with grp_cols[0]:
        group_a = st.selectbox("🅰️ Group A", unique_groups, index=0)
    with grp_cols[1]:
        group_b = st.selectbox("🅱️ Group B", unique_groups, index=min(1, len(unique_groups) - 1))

    if st.button("🧪 Run A/B Test", type="primary", use_container_width=True):
        a_data = df[df[group_col] == group_a][metric_col].dropna().values
        b_data = df[df[group_col] == group_b][metric_col].dropna().values
        _run_test(a_data, b_data, str(group_a), str(group_b), metric_col)


def _manual_input():
    """Manual A/B test input."""
    st.markdown("### 🔢 Enter Test Data")

    col1, col2 = st.columns(2)
    with col1:
        st.markdown("**🅰️ Group A (Control)**")
        a_size = st.number_input("Sample Size A", min_value=1, value=1000, key="a_size")
        a_conversions = st.number_input("Conversions A", min_value=0, value=100, key="a_conv")
    with col2:
        st.markdown("**🅱️ Group B (Variant)**")
        b_size = st.number_input("Sample Size B", min_value=1, value=1000, key="b_size")
        b_conversions = st.number_input("Conversions B", min_value=0, value=120, key="b_conv")

    if st.button("🧪 Run A/B Test", type="primary", use_container_width=True):
        # Generate binary arrays
        a_data = np.array([1] * int(a_conversions) + [0] * int(a_size - a_conversions))
        b_data = np.array([1] * int(b_conversions) + [0] * int(b_size - b_conversions))
        _run_test(a_data, b_data, "Control", "Variant", "Conversion Rate")


def _run_test(a_data, b_data, a_name, b_name, metric_name):
    """Run statistical test and display results."""
    from scipy import stats

    if len(a_data) < 2 or len(b_data) < 2:
        st.error("❌ Each group needs at least 2 data points.")
        return

    # T-test
    t_stat, p_value = stats.ttest_ind(a_data, b_data)

    # Effect size (Cohen's d)
    pooled_std = np.sqrt((a_data.std()**2 + b_data.std()**2) / 2)
    cohens_d = (b_data.mean() - a_data.mean()) / pooled_std if pooled_std > 0 else 0

    # Mann-Whitney U test (non-parametric alternative)
    u_stat, u_pvalue = stats.mannwhitneyu(a_data, b_data, alternative="two-sided")

    # Significance
    alpha = 0.05
    is_significant = p_value < alpha

    st.markdown(gradient_divider(), unsafe_allow_html=True)
    st.markdown("### 📊 Test Results")

    # Key metrics
    met_cols = st.columns(4)

    met_cols[0].markdown(
        glass_card(f"<div style='text-align:center;'>"
                   f"<p style='font-size:1.5rem;font-weight:800;color:#729eff!important;margin:0;'>{a_data.mean():.4f}</p>"
                   f"<p style='font-size:0.75rem;color:#8888aa!important;margin:4px 0 0;'>Mean {a_name}</p></div>"),
        unsafe_allow_html=True,
    )
    met_cols[1].markdown(
        glass_card(f"<div style='text-align:center;'>"
                   f"<p style='font-size:1.5rem;font-weight:800;color:#a78bfa!important;margin:0;'>{b_data.mean():.4f}</p>"
                   f"<p style='font-size:0.75rem;color:#8888aa!important;margin:4px 0 0;'>Mean {b_name}</p></div>"),
        unsafe_allow_html=True,
    )

    sig_color = "#4ade80" if is_significant else "#f87171"
    sig_text = "SIGNIFICANT ✅" if is_significant else "NOT SIGNIFICANT ❌"
    met_cols[2].markdown(
        glass_card(f"<div style='text-align:center;'>"
                   f"<p style='font-size:1.2rem;font-weight:800;color:{sig_color}!important;margin:0;'>{p_value:.6f}</p>"
                   f"<p style='font-size:0.75rem;color:#8888aa!important;margin:4px 0 0;'>P-Value</p></div>"),
        unsafe_allow_html=True,
    )
    met_cols[3].markdown(
        glass_card(f"<div style='text-align:center;'>"
                   f"<p style='font-size:1.2rem;font-weight:800;color:#f472b6!important;margin:0;'>{cohens_d:.3f}</p>"
                   f"<p style='font-size:0.75rem;color:#8888aa!important;margin:4px 0 0;'>Cohen's d</p></div>"),
        unsafe_allow_html=True,
    )

    # Verdict
    lift = ((b_data.mean() - a_data.mean()) / a_data.mean() * 100) if a_data.mean() != 0 else 0
    st.markdown(
        glass_card(
            f"<div style='text-align:center; padding: 16px;'>"
            f"<p style='font-size:1.3rem;font-weight:700;color:{sig_color}!important;margin:0;'>{sig_text}</p>"
            f"<p style='color:#c8c8e0!important;margin:8px 0 0;'>"
            f"Lift: <strong>{lift:+.2f}%</strong> | t-stat: {t_stat:.3f} | α = {alpha}</p>"
            f"<p style='color:#8888aa!important;font-size:0.85rem;margin:4px 0 0;'>"
            f"Mann-Whitney U p-value: {u_pvalue:.6f} | Effect: {'Large' if abs(cohens_d) > 0.8 else 'Medium' if abs(cohens_d) > 0.5 else 'Small'}</p></div>"
        ),
        unsafe_allow_html=True,
    )

    # Distribution comparison
    st.markdown("### 📊 Distribution Comparison")
    fig, ax = plt.subplots(figsize=(10, 5))
    ax.hist(a_data, bins=30, alpha=0.6, color="#729eff", label=a_name, edgecolor="none")
    ax.hist(b_data, bins=30, alpha=0.6, color="#a78bfa", label=b_name, edgecolor="none")
    ax.axvline(a_data.mean(), color="#729eff", linestyle="--", linewidth=2, label=f"Mean {a_name}")
    ax.axvline(b_data.mean(), color="#a78bfa", linestyle="--", linewidth=2, label=f"Mean {b_name}")
    ax.set_facecolor("#0f0c29")
    fig.patch.set_facecolor("#0f0c29")
    ax.tick_params(colors="#8888aa")
    ax.set_xlabel(metric_name, color="#c8c8e0")
    ax.set_ylabel("Count", color="#c8c8e0")
    ax.legend(facecolor="#1a1a2e", edgecolor="#333355", labelcolor="#c8c8e0")
    for spine in ax.spines.values():
        spine.set_color("#333355")
    plt.tight_layout()
    st.pyplot(fig)
    plt.close(fig)
