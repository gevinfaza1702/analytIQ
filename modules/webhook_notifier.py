"""
Universal Analytics AI - Webhook Notifications Module
Send notifications to Discord/Slack when analysis is complete.
"""

import requests
import json


def send_discord_webhook(webhook_url: str, title: str, message: str, color: int = 7569711) -> str:
    """
    Send a notification to Discord via webhook.

    Args:
        webhook_url: Discord webhook URL
        title: Embed title
        message: Embed description
        color: Embed color (default: #729eff in decimal)

    Returns:
        Status message
    """
    payload = {
        "embeds": [{
            "title": f"🧠 {title}",
            "description": message[:2048],  # Discord limit
            "color": color,
            "footer": {"text": "Universal Analytics AI"},
        }]
    }

    try:
        response = requests.post(
            webhook_url,
            json=payload,
            headers={"Content-Type": "application/json"},
            timeout=10,
        )
        if response.status_code == 204:
            return "✅ Discord notification sent!"
        else:
            return f"⚠️ Discord returned status {response.status_code}"
    except Exception as e:
        return f"❌ Discord webhook failed: {str(e)}"


def send_slack_webhook(webhook_url: str, title: str, message: str) -> str:
    """
    Send a notification to Slack via webhook.

    Args:
        webhook_url: Slack webhook URL
        title: Message header
        message: Message body

    Returns:
        Status message
    """
    payload = {
        "blocks": [
            {
                "type": "header",
                "text": {"type": "plain_text", "text": f"🧠 {title}"},
            },
            {
                "type": "section",
                "text": {"type": "mrkdwn", "text": message[:3000]},
            },
            {
                "type": "context",
                "elements": [{"type": "mrkdwn", "text": "Sent by Universal Analytics AI"}],
            },
        ]
    }

    try:
        response = requests.post(
            webhook_url,
            json=payload,
            headers={"Content-Type": "application/json"},
            timeout=10,
        )
        if response.status_code == 200:
            return "✅ Slack notification sent!"
        else:
            return f"⚠️ Slack returned status {response.status_code}"
    except Exception as e:
        return f"❌ Slack webhook failed: {str(e)}"


def format_analysis_summary(results: dict) -> str:
    """Format analysis results into a notification-friendly summary."""
    parts = []

    if results.get("insights"):
        # Extract first 500 chars of insights
        insights = results["insights"][:500]
        parts.append(f"**Key Insights:**\n{insights}")

    if results.get("strategy"):
        strategy = results["strategy"][:300]
        parts.append(f"**Strategy:**\n{strategy}")

    if not parts:
        parts.append("Analysis completed successfully. Check the app for full results.")

    return "\n\n".join(parts)
