"""
Universal Analytics AI - Interactive Chart Builder Page
Build custom charts with column selection: bar, line, scatter, pie, box, area.
"""

import streamlit as st
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import seaborn as sns
import numpy as np
import pandas as pd
from ui.styles import gradient_divider, glass_card


def render_chart_builder_page():
    """Render the interactive chart builder page."""

    st.markdown("# 📊 Chart Builder")
    st.markdown(
        '<p style="color: #8888aa; font-size: 1.1rem;">'
        "Build custom charts — choose your axes, colors, and chart type."
        "</p>",
        unsafe_allow_html=True,
    )

    st.markdown(gradient_divider(), unsafe_allow_html=True)

    df = st.session_state.get("combined_df")
    if df is None:
        st.warning("⚠️ Please upload data first on the Upload page.")
        return

    numeric_cols = df.select_dtypes(include=[np.number]).columns.tolist()
    categorical_cols = df.select_dtypes(include=["object", "category"]).columns.tolist()
    all_cols = df.columns.tolist()

    # Chart type
    chart_type = st.selectbox(
        "📊 Chart Type",
        ["Bar Chart", "Line Chart", "Scatter Plot", "Pie Chart", "Box Plot",
         "Area Chart", "Histogram", "Heatmap"],
    )

    st.markdown(gradient_divider(), unsafe_allow_html=True)

    # Axis configuration
    st.markdown("### ⚙️ Configure Axes")

    if chart_type == "Pie Chart":
        col1, col2 = st.columns(2)
        with col1:
            labels_col = st.selectbox("🏷️ Labels", categorical_cols if categorical_cols else all_cols)
        with col2:
            values_col = st.selectbox("📊 Values", numeric_cols if numeric_cols else all_cols)
    elif chart_type == "Histogram":
        col1, col2 = st.columns(2)
        with col1:
            x_col = st.selectbox("📊 Column", numeric_cols if numeric_cols else all_cols)
        with col2:
            bins = st.slider("📏 Bins", 5, 100, 30)
    elif chart_type == "Heatmap":
        selected_cols = st.multiselect("📊 Numeric Columns", numeric_cols, default=numeric_cols[:5])
    elif chart_type == "Box Plot":
        col1, col2 = st.columns(2)
        with col1:
            y_col = st.selectbox("📊 Value (Y)", numeric_cols if numeric_cols else all_cols)
        with col2:
            x_col = st.selectbox("👥 Group (X, optional)", ["None"] + categorical_cols)
    else:
        col1, col2 = st.columns(2)
        with col1:
            x_col = st.selectbox("➡️ X-axis", all_cols, index=0)
        with col2:
            y_col = st.selectbox("⬆️ Y-axis", numeric_cols if numeric_cols else all_cols,
                                index=min(1, len(numeric_cols) - 1) if numeric_cols else 0)

    # Styling
    st.markdown("### 🎨 Styling")
    style_cols = st.columns(3)
    with style_cols[0]:
        color = st.color_picker("🎨 Primary Color", "#729eff")
    with style_cols[1]:
        title = st.text_input("📝 Chart Title", value=f"{chart_type}")
    with style_cols[2]:
        fig_size = st.selectbox("📐 Size", ["Small (8x4)", "Medium (10x6)", "Large (14x8)"])

    size_map = {"Small (8x4)": (8, 4), "Medium (10x6)": (10, 6), "Large (14x8)": (14, 8)}
    figsize = size_map.get(fig_size, (10, 6))

    # Generate button
    if st.button("📊 Generate Chart", type="primary", use_container_width=True):
        st.markdown(gradient_divider(), unsafe_allow_html=True)
        try:
            fig, ax = plt.subplots(figsize=figsize)

            if chart_type == "Bar Chart":
                if df[x_col].dtype == "object":
                    plot_data = df.groupby(x_col)[y_col].mean().head(20)
                    ax.bar(plot_data.index.astype(str), plot_data.values, color=color, edgecolor="none")
                else:
                    ax.bar(range(min(50, len(df))), df[y_col].head(50), color=color, edgecolor="none")
                ax.set_xlabel(x_col, color="#c8c8e0")
                ax.set_ylabel(y_col, color="#c8c8e0")

            elif chart_type == "Line Chart":
                ax.plot(df[x_col].head(200), df[y_col].head(200), color=color, linewidth=2)
                ax.set_xlabel(x_col, color="#c8c8e0")
                ax.set_ylabel(y_col, color="#c8c8e0")

            elif chart_type == "Scatter Plot":
                ax.scatter(df[x_col], df[y_col], color=color, alpha=0.5, s=30, edgecolor="none")
                ax.set_xlabel(x_col, color="#c8c8e0")
                ax.set_ylabel(y_col, color="#c8c8e0")

            elif chart_type == "Pie Chart":
                pie_data = df[labels_col].value_counts().head(8)
                colors_list = sns.color_palette("cool", len(pie_data))
                ax.pie(pie_data.values, labels=pie_data.index.astype(str),
                       colors=colors_list, autopct="%1.1f%%",
                       textprops={"color": "#e0e0ff"})

            elif chart_type == "Histogram":
                ax.hist(df[x_col].dropna(), bins=bins, color=color, edgecolor="none", alpha=0.7)
                ax.set_xlabel(x_col, color="#c8c8e0")
                ax.set_ylabel("Count", color="#c8c8e0")

            elif chart_type == "Box Plot":
                if x_col != "None":
                    groups = df[x_col].unique()[:10]
                    data = [df[df[x_col] == g][y_col].dropna().values for g in groups]
                    bp = ax.boxplot(data, labels=[str(g)[:15] for g in groups], patch_artist=True)
                    for patch in bp["boxes"]:
                        patch.set_facecolor(color)
                        patch.set_alpha(0.6)
                else:
                    bp = ax.boxplot(df[y_col].dropna(), patch_artist=True)
                    bp["boxes"][0].set_facecolor(color)
                ax.set_ylabel(y_col, color="#c8c8e0")

            elif chart_type == "Area Chart":
                ax.fill_between(range(min(200, len(df))), df[y_col].head(200), alpha=0.4, color=color)
                ax.plot(range(min(200, len(df))), df[y_col].head(200), color=color, linewidth=1.5)
                ax.set_xlabel(x_col, color="#c8c8e0")
                ax.set_ylabel(y_col, color="#c8c8e0")

            elif chart_type == "Heatmap":
                if selected_cols and len(selected_cols) >= 2:
                    corr = df[selected_cols].corr()
                    sns.heatmap(corr, annot=True, fmt=".2f", cmap="cool", ax=ax,
                                linewidths=0.5, annot_kws={"color": "#e0e0ff"})

            # Dark theme styling
            ax.set_facecolor("#0f0c29")
            fig.patch.set_facecolor("#0f0c29")
            ax.tick_params(colors="#8888aa")
            ax.set_title(title, color="#e0e0ff", fontsize=14, pad=15)
            for spine in ax.spines.values():
                spine.set_color("#333355")
            plt.xticks(rotation=45, ha="right")
            plt.tight_layout()

            st.pyplot(fig)
            plt.close(fig)

        except Exception as e:
            plt.close("all")
            st.error(f"❌ Chart error: {str(e)}")
