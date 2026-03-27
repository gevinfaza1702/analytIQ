"""
Universal Analytics AI - Scheduled Reports Page
Configure automated analysis runs and report delivery via email/webhook.
"""

import streamlit as st
import json
from datetime import datetime, time
from ui.styles import gradient_divider, glass_card


def render_scheduled_page():
    """Render the scheduled reports page."""

    st.markdown("# 🔄 Scheduled Reports")
    st.markdown(
        '<p style="color: #8888aa; font-size: 1.1rem;">'
        "Set up automated analysis runs and report delivery."
        "</p>",
        unsafe_allow_html=True,
    )

    st.markdown(gradient_divider(), unsafe_allow_html=True)

    # Initialize schedules
    if "schedules" not in st.session_state:
        st.session_state.schedules = []

    # Create new schedule
    st.markdown("### ➕ Create New Schedule")

    col1, col2, col3 = st.columns(3)
    with col1:
        schedule_name = st.text_input("📝 Schedule Name", placeholder="e.g. Weekly Sales Report")
    with col2:
        frequency = st.selectbox("🔄 Frequency", ["Daily", "Weekly", "Monthly"])
    with col3:
        run_time = st.time_input("⏰ Run Time", time(9, 0))

    # Delivery method
    st.markdown("### 📤 Delivery Method")
    delivery_cols = st.columns(3)

    with delivery_cols[0]:
        email_enabled = st.checkbox("📧 Email", value=True)
        email_to = st.text_input("Email to:", placeholder="user@email.com", key="sched_email") if email_enabled else ""

    with delivery_cols[1]:
        discord_enabled = st.checkbox("💬 Discord")
        discord_url = st.text_input("Webhook URL:", placeholder="https://discord.com/api/...", key="sched_discord") if discord_enabled else ""

    with delivery_cols[2]:
        slack_enabled = st.checkbox("📱 Slack")
        slack_url = st.text_input("Webhook URL:", placeholder="https://hooks.slack.com/...", key="sched_slack") if slack_enabled else ""

    # Analysis options
    st.markdown("### ⚙️ Analysis Options")
    opt_cols = st.columns(2)
    with opt_cols[0]:
        include_pdf = st.checkbox("📄 Generate PDF Report", value=True)
        include_charts = st.checkbox("📊 Include Charts", value=True)
    with opt_cols[1]:
        language = st.selectbox("🌐 Report Language", ["English", "Bahasa Indonesia"], key="sched_lang")
        auto_notify = st.checkbox("🔔 Notify on completion", value=True)

    if st.button("💾 Save Schedule", type="primary", use_container_width=True):
        if not schedule_name:
            st.error("❌ Please enter a schedule name.")
        else:
            schedule = {
                "name": schedule_name,
                "frequency": frequency,
                "time": run_time.strftime("%H:%M"),
                "email": {"enabled": email_enabled, "to": email_to},
                "discord": {"enabled": discord_enabled, "url": discord_url},
                "slack": {"enabled": slack_enabled, "url": slack_url},
                "options": {
                    "pdf": include_pdf,
                    "charts": include_charts,
                    "language": language,
                    "notify": auto_notify,
                },
                "status": "Active",
                "created": datetime.now().strftime("%Y-%m-%d %H:%M"),
                "last_run": "Never",
                "next_run": _calc_next_run(frequency, run_time),
            }
            st.session_state.schedules.append(schedule)
            st.success(f"✅ Schedule **{schedule_name}** saved!")

    # Existing schedules
    if st.session_state.schedules:
        st.markdown(gradient_divider(), unsafe_allow_html=True)
        st.markdown("### 📋 Active Schedules")

        for i, sched in enumerate(st.session_state.schedules):
            status_color = "#4ade80" if sched["status"] == "Active" else "#f87171"
            with st.expander(
                f"{'🟢' if sched['status'] == 'Active' else '🔴'} "
                f"**{sched['name']}** — {sched['frequency']} at {sched['time']}"
            ):
                info_cols = st.columns(3)
                info_cols[0].markdown(f"**Frequency:** {sched['frequency']}")
                info_cols[1].markdown(f"**Last Run:** {sched['last_run']}")
                info_cols[2].markdown(f"**Next Run:** {sched['next_run']}")

                # Delivery summary
                deliveries = []
                if sched["email"]["enabled"]:
                    deliveries.append(f"📧 {sched['email']['to']}")
                if sched["discord"]["enabled"]:
                    deliveries.append("💬 Discord")
                if sched["slack"]["enabled"]:
                    deliveries.append("📱 Slack")
                st.caption(f"**Delivery:** {' | '.join(deliveries) if deliveries else 'None configured'}")

                # Actions
                act_cols = st.columns(3)
                with act_cols[0]:
                    if st.button("▶️ Run Now", key=f"run_{i}", use_container_width=True):
                        _run_scheduled(sched, i)
                with act_cols[1]:
                    new_status = "Paused" if sched["status"] == "Active" else "Active"
                    if st.button(f"{'⏸️ Pause' if sched['status'] == 'Active' else '▶️ Resume'}",
                                key=f"toggle_{i}", use_container_width=True):
                        sched["status"] = new_status
                        st.rerun()
                with act_cols[2]:
                    if st.button("🗑️ Delete", key=f"del_{i}", use_container_width=True):
                        st.session_state.schedules.pop(i)
                        st.rerun()


def _run_scheduled(schedule, index):
    """Execute a scheduled analysis run."""
    st.info(f"🔄 Running **{schedule['name']}**...")

    has_data = st.session_state.get("combined_df") is not None
    has_analysis = st.session_state.get("analysis_results") is not None

    if not has_data:
        st.warning("⚠️ No data loaded. Upload data first before running scheduled analysis.")
        return

    if has_analysis:
        # Send notifications
        results = st.session_state.analysis_results

        if schedule["email"]["enabled"] and schedule["email"]["to"]:
            try:
                from modules.email_sender import send_report_email
                if st.session_state.get("pdf_path"):
                    msg = send_report_email(
                        to_email=schedule["email"]["to"],
                        subject=f"Scheduled Report: {schedule['name']}",
                        attachment_path=st.session_state.pdf_path,
                    )
                    st.success(f"📧 {msg}")
            except Exception as e:
                st.warning(f"📧 Email failed: {str(e)}")

        if schedule["discord"]["enabled"] and schedule["discord"]["url"]:
            try:
                from modules.webhook_notifier import send_discord_webhook, format_analysis_summary
                summary = format_analysis_summary(results)
                msg = send_discord_webhook(schedule["discord"]["url"], schedule["name"], summary)
                st.success(f"💬 {msg}")
            except Exception as e:
                st.warning(f"💬 Discord failed: {str(e)}")

        if schedule["slack"]["enabled"] and schedule["slack"]["url"]:
            try:
                from modules.webhook_notifier import send_slack_webhook, format_analysis_summary
                summary = format_analysis_summary(results)
                msg = send_slack_webhook(schedule["slack"]["url"], schedule["name"], summary)
                st.success(f"📱 {msg}")
            except Exception as e:
                st.warning(f"📱 Slack failed: {str(e)}")

        # Update schedule
        schedule["last_run"] = datetime.now().strftime("%Y-%m-%d %H:%M")
        st.success(f"✅ Schedule **{schedule['name']}** executed!")
    else:
        st.warning("⚠️ Run analysis first, then use scheduled delivery to send results.")


def _calc_next_run(frequency, run_time):
    """Calculate next run time display string."""
    now = datetime.now()
    if frequency == "Daily":
        return f"Tomorrow at {run_time.strftime('%H:%M')}"
    elif frequency == "Weekly":
        return f"Next week at {run_time.strftime('%H:%M')}"
    else:
        return f"Next month at {run_time.strftime('%H:%M')}"
