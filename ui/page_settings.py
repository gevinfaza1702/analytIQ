"""
Universal Analytics AI - Settings Page
Global settings: language toggle, theme, and app configuration.
"""

import streamlit as st
from ui.styles import gradient_divider, glass_card


# UI Labels for multi-language support
LABELS = {
    "en": {
        "settings_title": "⚙️ Settings",
        "settings_desc": "Configure your AnalytIQ experience.",
        "language": "🌐 Interface Language",
        "output_lang": "🤖 AI Output Language",
        "model_config": "🧠 Model Configuration",
        "current_model": "Current Model",
        "temperature": "Temperature",
        "about": "ℹ️ About",
        "version": "Version",
        "total_pages": "Total Pages",
        "total_agents": "Total Agents",
        "features": "Features",
        "save": "💾 Save Settings",
        "saved": "✅ Settings saved!",
        "reset": "🔄 Reset All Data",
        "reset_confirm": "⚠️ This will clear all uploaded data and analysis results.",
        "reset_done": "✅ All session data cleared!",
    },
    "id": {
        "settings_title": "⚙️ Pengaturan",
        "settings_desc": "Konfigurasi pengalaman AnalytIQ Anda.",
        "language": "🌐 Bahasa Antarmuka",
        "output_lang": "🤖 Bahasa Output AI",
        "model_config": "🧠 Konfigurasi Model",
        "current_model": "Model Saat Ini",
        "temperature": "Temperatur",
        "about": "ℹ️ Tentang",
        "version": "Versi",
        "total_pages": "Total Halaman",
        "total_agents": "Total Agen",
        "features": "Fitur",
        "save": "💾 Simpan Pengaturan",
        "saved": "✅ Pengaturan tersimpan!",
        "reset": "🔄 Reset Semua Data",
        "reset_confirm": "⚠️ Ini akan menghapus semua data yang diunggah dan hasil analisis.",
        "reset_done": "✅ Semua data sesi dihapus!",
    },
}


def get_label(key: str) -> str:
    """Get a label in the current language."""
    lang = st.session_state.get("ui_language", "en")
    return LABELS.get(lang, LABELS["en"]).get(key, key)


def render_settings_page():
    """Render the settings page."""
    L = lambda key: get_label(key)

    st.markdown(f"# {L('settings_title')}")
    st.markdown(
        f'<p style="color: #8888aa; font-size: 1.1rem;">'
        f"{L('settings_desc')}"
        f"</p>",
        unsafe_allow_html=True,
    )

    st.markdown(gradient_divider(), unsafe_allow_html=True)

    # Language settings
    st.markdown(f"### {L('language')}")

    lang_col1, lang_col2 = st.columns(2)
    with lang_col1:
        ui_lang = st.selectbox(
            L("language"),
            ["English", "Bahasa Indonesia"],
            index=0 if st.session_state.get("ui_language", "en") == "en" else 1,
            label_visibility="collapsed",
        )
    with lang_col2:
        output_lang = st.selectbox(
            L("output_lang"),
            ["English", "Bahasa Indonesia"],
            index=0 if st.session_state.get("output_language", "english") == "english" else 1,
            label_visibility="collapsed",
        )

    st.markdown(gradient_divider(), unsafe_allow_html=True)

    # Model config
    st.markdown(f"### {L('model_config')}")
    from config import OLLAMA_MODEL, OLLAMA_BASE_URL, OLLAMA_TEMPERATURE

    model_cols = st.columns(3)
    model_cols[0].markdown(
        glass_card(f"<div style='text-align:center;'>"
                   f"<p style='font-size:0.8rem;color:#8888aa!important;margin:0;'>{L('current_model')}</p>"
                   f"<p style='font-size:1.1rem;font-weight:700;color:#729eff!important;margin:4px 0;'>{OLLAMA_MODEL}</p></div>"),
        unsafe_allow_html=True,
    )
    model_cols[1].markdown(
        glass_card(f"<div style='text-align:center;'>"
                   f"<p style='font-size:0.8rem;color:#8888aa!important;margin:0;'>Base URL</p>"
                   f"<p style='font-size:1.1rem;font-weight:700;color:#a78bfa!important;margin:4px 0;'>{OLLAMA_BASE_URL}</p></div>"),
        unsafe_allow_html=True,
    )
    model_cols[2].markdown(
        glass_card(f"<div style='text-align:center;'>"
                   f"<p style='font-size:0.8rem;color:#8888aa!important;margin:0;'>{L('temperature')}</p>"
                   f"<p style='font-size:1.1rem;font-weight:700;color:#f472b6!important;margin:4px 0;'>{OLLAMA_TEMPERATURE}</p></div>"),
        unsafe_allow_html=True,
    )

    st.markdown(gradient_divider(), unsafe_allow_html=True)

    # About
    st.markdown(f"### {L('about')}")

    about_data = {
        L("version"): "2.0.0",
        L("total_pages"): "17",
        L("total_agents"): "9 AI Agents",
        "Tech Stack": "CrewAI + Ollama + Streamlit + FAISS",
    }

    about_cols = st.columns(len(about_data))
    colors = ["#729eff", "#a78bfa", "#f472b6", "#4ade80"]
    for i, (key, val) in enumerate(about_data.items()):
        about_cols[i].markdown(
            glass_card(f"<div style='text-align:center;'>"
                       f"<p style='font-size:0.8rem;color:#8888aa!important;margin:0;'>{key}</p>"
                       f"<p style='font-size:1.1rem;font-weight:700;color:{colors[i]}!important;margin:4px 0;'>{val}</p></div>"),
            unsafe_allow_html=True,
        )

    st.markdown(gradient_divider(), unsafe_allow_html=True)

    # Save button
    if st.button(L("save"), type="primary", use_container_width=True):
        st.session_state.ui_language = "en" if ui_lang == "English" else "id"
        st.session_state.output_language = "english" if output_lang == "English" else "indonesian"
        st.success(L("saved"))
        st.rerun()

    # Reset
    st.markdown(gradient_divider(), unsafe_allow_html=True)
    st.markdown(f"### {L('reset')}")
    st.caption(L("reset_confirm"))

    if st.button(L("reset"), use_container_width=True):
        keys_to_clear = [
            "parsed_files", "combined_df", "analysis_results",
            "data_profile_text", "chat_history", "sql_result",
            "sentiment_results", "data_story", "custom_agent_result",
            "web_search_results",
        ]
        for key in keys_to_clear:
            if key in st.session_state:
                del st.session_state[key]
        st.success(L("reset_done"))
        st.rerun()
