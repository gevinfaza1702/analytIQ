"""
Universal Analytics AI - Reports Page
Report preview and download (PDF & PowerPoint).
"""

import os
import streamlit as st
from reports.pdf_report import generate_pdf_report
from reports.pptx_report import generate_pptx_report
from ui.styles import glass_card, gradient_divider, metric_card


def render_reports_page():
    """Render the reports download page."""

    st.markdown("# 📥 Download Reports")
    st.markdown(
        '<p style="color: #8888aa; font-size: 1.1rem;">'
        "Export your analysis results as a professional PDF or PowerPoint presentation."
        "</p>",
        unsafe_allow_html=True,
    )

    st.markdown(gradient_divider(), unsafe_allow_html=True)

    # Check prerequisites
    if not st.session_state.get("analysis_results"):
        st.warning("⚠️ Please run the analysis first on the Analysis page.")
        return

    results = st.session_state.analysis_results

    # Data overview for report header
    data_overview = ""
    if st.session_state.get("parsed_files"):
        filenames = [pf["filename"] for pf in st.session_state.parsed_files]
        data_overview = ", ".join(filenames)

    # ---- Report Preview ----
    st.markdown("### 📋 Report Preview")

    with st.expander("View Executive Report Content", expanded=True):
        if results.get("report"):
            st.markdown(results["report"])
        else:
            st.info("Report content will be included from analysis results.")

    st.markdown(gradient_divider(), unsafe_allow_html=True)

    # ---- Download Buttons ----
    st.markdown("### 📤 Export Options")

    col1, col2 = st.columns(2)

    with col1:
        st.markdown(
            glass_card(
                "<div style='text-align: center;'>"
                "<p style='font-size: 2.5rem; margin: 0;'>📄</p>"
                "<p style='font-size: 1.2rem; color: #c8c8e0 !important; font-weight: 600;'>PDF Report</p>"
                "<p style='font-size: 0.85rem; color: #8888aa !important;'>"
                "Professional formatted document with sections and styling"
                "</p></div>"
            ),
            unsafe_allow_html=True,
        )

        if st.button("📄 Generate PDF", use_container_width=True, type="primary"):
            with st.spinner("Generating PDF..."):
                try:
                    pdf_path = generate_pdf_report(
                        analysis_results=results,
                        data_overview=data_overview,
                    )
                    st.session_state.pdf_path = pdf_path
                    st.success("✅ PDF generated!")
                except Exception as e:
                    st.error(f"❌ PDF generation failed: {str(e)}")

        if st.session_state.get("pdf_path"):
            with open(st.session_state.pdf_path, "rb") as f:
                st.download_button(
                    label="⬇️ Download PDF",
                    data=f,
                    file_name=os.path.basename(st.session_state.pdf_path),
                    mime="application/pdf",
                    use_container_width=True,
                )

    with col2:
        st.markdown(
            glass_card(
                "<div style='text-align: center;'>"
                "<p style='font-size: 2.5rem; margin: 0;'>📊</p>"
                "<p style='font-size: 1.2rem; color: #c8c8e0 !important; font-weight: 600;'>PowerPoint</p>"
                "<p style='font-size: 0.85rem; color: #8888aa !important;'>"
                "Presentation-ready slides with dark professional theme"
                "</p></div>"
            ),
            unsafe_allow_html=True,
        )

        if st.button("📊 Generate PPTX", use_container_width=True, type="primary"):
            with st.spinner("Generating PowerPoint..."):
                try:
                    pptx_path = generate_pptx_report(
                        analysis_results=results,
                        data_overview=data_overview,
                    )
                    st.session_state.pptx_path = pptx_path
                    st.success("✅ PowerPoint generated!")
                except Exception as e:
                    st.error(f"❌ PowerPoint generation failed: {str(e)}")

        if st.session_state.get("pptx_path"):
            with open(st.session_state.pptx_path, "rb") as f:
                st.download_button(
                    label="⬇️ Download PPTX",
                    data=f,
                    file_name=os.path.basename(st.session_state.pptx_path),
                    mime="application/vnd.openxmlformats-officedocument.presentationml.presentation",
                    use_container_width=True,
                )

    # ---- Report Stats ----
    st.markdown(gradient_divider(), unsafe_allow_html=True)
    st.markdown("### 📊 Report Contents")

    cols = st.columns(4)
    sections = [
        ("Analysis", bool(results.get("analysis"))),
        ("Insights", bool(results.get("insights"))),
        ("Strategy", bool(results.get("strategy"))),
        ("Visualizations", bool(results.get("visualizations"))),
    ]

    for i, (name, available) in enumerate(sections):
        status = "✅" if available else "❌"
        cols[i].markdown(
            metric_card(name, status),
            unsafe_allow_html=True,
        )

    # ---- Email Report ----
    st.markdown(gradient_divider(), unsafe_allow_html=True)
    st.markdown("### 📧 Email Report")

    st.markdown(
        '<p style="color: #8888aa; font-size: 0.9rem;">'
        "Send the PDF report directly to an email address. "
        "Configure SMTP credentials in your .env file."
        "</p>",
        unsafe_allow_html=True,
    )

    email_col1, email_col2 = st.columns([3, 1])
    with email_col1:
        to_email = st.text_input(
            "📧 Recipient Email",
            placeholder="example@gmail.com",
            label_visibility="collapsed",
        )
    with email_col2:
        send_clicked = st.button("📤 Send Report", use_container_width=True, type="primary")

    if send_clicked:
        if not to_email or "@" not in to_email:
            st.error("❌ Please enter a valid email address.")
        elif not st.session_state.get("pdf_path"):
            st.warning("⚠️ Please generate the PDF report first before sending.")
        else:
            from modules.email_sender import send_report_email
            with st.spinner("📤 Sending email..."):
                try:
                    msg = send_report_email(
                        to_email=to_email,
                        subject="Universal Analytics AI - Analysis Report",
                        attachment_path=st.session_state.pdf_path,
                    )
                    st.success(msg)
                except Exception as e:
                    st.error(f"❌ {str(e)}")

    # ---- Multi-Format Data Export ----
    df = st.session_state.get("combined_df")
    if df is not None:
        st.markdown(gradient_divider(), unsafe_allow_html=True)
        st.markdown("### 📤 Export Data")

        st.markdown(
            '<p style="color: #8888aa; font-size: 0.9rem;">'
            "Download your data in multiple formats."
            "</p>",
            unsafe_allow_html=True,
        )

        exp_cols = st.columns(3)

        # Excel
        with exp_cols[0]:
            try:
                import io
                buffer = io.BytesIO()
                df.to_excel(buffer, index=False, engine="openpyxl")
                st.download_button(
                    "📗 Excel (.xlsx)",
                    data=buffer.getvalue(),
                    file_name="data_export.xlsx",
                    mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                    use_container_width=True,
                )
            except Exception:
                st.button("📗 Excel (unavailable)", disabled=True, use_container_width=True)

        # JSON
        with exp_cols[1]:
            json_data = df.to_json(orient="records", indent=2)
            st.download_button(
                "📋 JSON (.json)",
                data=json_data,
                file_name="data_export.json",
                mime="application/json",
                use_container_width=True,
            )

        # CSV (always works)
        with exp_cols[2]:
            csv_data = df.to_csv(index=False)
            st.download_button(
                "📄 CSV (.csv)",
                data=csv_data,
                file_name="data_export.csv",
                mime="text/csv",
                use_container_width=True,
            )

    # ---- Webhook Notifications ----
    st.markdown(gradient_divider(), unsafe_allow_html=True)
    st.markdown("### 🔔 Webhook Notifications")

    st.markdown(
        '<p style="color: #8888aa; font-size: 0.9rem;">'
        "Send analysis notifications to Discord or Slack."
        "</p>",
        unsafe_allow_html=True,
    )

    webhook_col1, webhook_col2 = st.columns([3, 1])
    with webhook_col1:
        webhook_url = st.text_input(
            "🔗 Webhook URL",
            placeholder="https://discord.com/api/webhooks/... or https://hooks.slack.com/...",
            label_visibility="collapsed",
        )
    with webhook_col2:
        webhook_type = st.selectbox("Platform", ["Discord", "Slack"], label_visibility="collapsed")

    if st.button("🔔 Send Notification", use_container_width=True):
        if not webhook_url:
            st.error("❌ Please enter a webhook URL.")
        else:
            from modules.webhook_notifier import (
                send_discord_webhook, send_slack_webhook, format_analysis_summary,
            )
            summary = format_analysis_summary(st.session_state.get("analysis_results", {}))
            with st.spinner("🔔 Sending notification..."):
                if webhook_type == "Discord":
                    msg = send_discord_webhook(webhook_url, "Analysis Complete!", summary)
                else:
                    msg = send_slack_webhook(webhook_url, "Analysis Complete!", summary)
                if "✅" in msg:
                    st.success(msg)
                else:
                    st.warning(msg)
