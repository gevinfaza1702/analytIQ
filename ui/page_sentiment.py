"""
Universal Analytics AI - Sentiment Analysis Page
Analyze sentiment of text data using AI.
"""

import streamlit as st
import pandas as pd
from ui.styles import gradient_divider, glass_card


def render_sentiment_page():
    """Render the sentiment analysis page."""

    st.markdown("# 💬 Sentiment Analysis")
    st.markdown(
        '<p style="color: #8888aa; font-size: 1.1rem;">'
        "Analyze sentiment in text columns — detect positive, negative, and neutral tone."
        "</p>",
        unsafe_allow_html=True,
    )

    st.markdown(gradient_divider(), unsafe_allow_html=True)

    df = st.session_state.get("combined_df")
    if df is None:
        st.warning("⚠️ Please upload data first on the Upload page.")
        return

    # Find text columns
    text_cols = df.select_dtypes(include=["object"]).columns.tolist()
    if not text_cols:
        st.info("📭 No text columns found for sentiment analysis.")
        return

    col1, col2 = st.columns(2)
    with col1:
        text_col = st.selectbox("📝 Select Text Column", text_cols)
    with col2:
        sample_size = st.slider("📊 Sample Size", 10, min(500, len(df)), min(50, len(df)))

    # Preview
    with st.expander("👁️ Preview Text Data"):
        st.dataframe(df[[text_col]].head(10), use_container_width=True)

    if st.button("🧠 Analyze Sentiment", type="primary", use_container_width=True):
        _run_sentiment(df, text_col, sample_size)

    # Show cached results
    if st.session_state.get("sentiment_results") is not None:
        _display_sentiment_results()


def _run_sentiment(df: pd.DataFrame, text_col: str, sample_size: int):
    """Run sentiment analysis using AI."""
    from langchain_core.messages import HumanMessage, SystemMessage
    from agents.llm_config import get_langchain_llm

    sample = df[text_col].dropna().head(sample_size).tolist()
    if not sample:
        st.error("❌ No text data to analyze.")
        return

    llm = get_langchain_llm()

    results = []

    progress = st.progress(0, text="🧠 Analyzing sentiment...")

    for i, text in enumerate(sample):
        if not str(text).strip():
            results.append({"text": text, "sentiment": "neutral", "score": 0.0})
            continue

        try:
            messages = [
                SystemMessage(content=(
                    "You are a sentiment analyzer. Classify the sentiment of the text as "
                    "'positive', 'negative', or 'neutral'. Also provide a confidence score from "
                    "0.0 to 1.0. Respond in EXACTLY this format: sentiment|score\n"
                    "Example: positive|0.85\n"
                    "ONLY output the sentiment and score, nothing else."
                )),
                HumanMessage(content=str(text)[:500]),
            ]
            response = llm.invoke(messages)
            parts = response.content.strip().split("|")
            sentiment = parts[0].strip().lower()
            score = float(parts[1].strip()) if len(parts) > 1 else 0.5

            if sentiment not in ["positive", "negative", "neutral"]:
                sentiment = "neutral"

            results.append({"text": str(text)[:200], "sentiment": sentiment, "score": score})

        except Exception:
            results.append({"text": str(text)[:200], "sentiment": "neutral", "score": 0.5})

        progress.progress((i + 1) / len(sample), text=f"🧠 Analyzing {i+1}/{len(sample)}...")

    st.session_state.sentiment_results = pd.DataFrame(results)
    st.rerun()


def _display_sentiment_results():
    """Display sentiment analysis results."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    results_df = st.session_state.sentiment_results

    st.markdown(gradient_divider(), unsafe_allow_html=True)
    st.markdown("### 📊 Sentiment Results")

    # Summary metrics
    counts = results_df["sentiment"].value_counts()
    total = len(results_df)

    met_cols = st.columns(3)
    sentiments = [
        ("positive", "#4ade80", "😊"),
        ("neutral", "#fbbf24", "😐"),
        ("negative", "#f87171", "😠"),
    ]

    for i, (sent, color, emoji) in enumerate(sentiments):
        count = counts.get(sent, 0)
        pct = count / total * 100 if total > 0 else 0
        met_cols[i].markdown(
            glass_card(
                f"<div style='text-align:center;'>"
                f"<p style='font-size:2rem;margin:0;'>{emoji}</p>"
                f"<p style='font-size:1.5rem;font-weight:800;color:{color}!important;margin:4px 0;'>{pct:.1f}%</p>"
                f"<p style='font-size:0.8rem;color:#8888aa!important;margin:0;'>{sent.title()} ({count})</p></div>"
            ),
            unsafe_allow_html=True,
        )

    # Pie chart
    fig, ax = plt.subplots(figsize=(6, 4))
    colors_map = {"positive": "#4ade80", "negative": "#f87171", "neutral": "#fbbf24"}
    labels = counts.index.tolist()
    colors = [colors_map.get(l, "#8888aa") for l in labels]
    ax.pie(counts.values, labels=[l.title() for l in labels], colors=colors,
           autopct="%1.1f%%", textprops={"color": "#e0e0ff"})
    ax.set_facecolor("#0f0c29")
    fig.patch.set_facecolor("#0f0c29")
    plt.tight_layout()
    st.pyplot(fig)
    plt.close(fig)

    # Detail table
    st.markdown("### 📋 Detail")
    st.dataframe(results_df, use_container_width=True, height=300)

    # Average score
    avg_score = results_df["score"].mean()
    overall = "Positive 😊" if avg_score > 0.6 else ("Negative 😠" if avg_score < 0.4 else "Neutral 😐")
    st.markdown(
        glass_card(
            f"<div style='text-align:center; padding: 12px;'>"
            f"<p style='font-size:0.9rem;color:#8888aa!important;margin:0;'>Average Confidence Score</p>"
            f"<p style='font-size:2rem;font-weight:800;color:#729eff!important;margin:4px 0;'>{avg_score:.2f}</p>"
            f"<p style='font-size:1rem;color:#c8c8e0!important;margin:0;'>Overall: {overall}</p></div>"
        ),
        unsafe_allow_html=True,
    )
