"""Send HTML whale alerts via Gmail SMTP (SSL, port 465)."""

from __future__ import annotations

import html
import logging
import smtplib
import ssl
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText

import config

logger = logging.getLogger(__name__)


def _format_usd(n: float) -> str:
    return f"${n:,.0f}"


def _subject_emoji(usd: float) -> str:
    if usd >= 10_000:
        return "🐋"
    return "🦈"


def build_subject(alert: dict) -> str:
    usd = float(alert["usd_value"])
    emoji = _subject_emoji(usd)
    platform = alert["platform"]
    title = (alert.get("market_title") or "Market")[:120]
    return f"{emoji} Whale [{_format_usd(usd)}] [{platform}] {title}"


def build_html_body(alert: dict) -> str:
    title = html.escape(str(alert.get("market_title") or ""))
    platform = html.escape(str(alert.get("platform") or ""))
    side = html.escape(str(alert.get("side") or ""))
    contracts = html.escape(str(alert.get("contracts") or ""))
    price = html.escape(str(alert.get("price") or ""))
    usd = _format_usd(float(alert["usd_value"]))
    ts = html.escape(str(alert.get("timestamp") or ""))
    url = str(alert.get("url") or "")
    safe_url = html.escape(url, quote=True)
    return f"""\
<html>
<body style="font-family: system-ui, sans-serif; line-height: 1.5;">
  <h2 style="margin-bottom: 0.5em;">Whale trade alert</h2>
  <table style="border-collapse: collapse;">
    <tr><td style="padding: 4px 12px 4px 0;"><b>Platform</b></td><td>{platform}</td></tr>
    <tr><td style="padding: 4px 12px 4px 0;"><b>Market</b></td><td>{title}</td></tr>
    <tr><td style="padding: 4px 12px 4px 0;"><b>Side / outcome</b></td><td>{side}</td></tr>
    <tr><td style="padding: 4px 12px 4px 0;"><b>Contracts</b></td><td>{contracts}</td></tr>
    <tr><td style="padding: 4px 12px 4px 0;"><b>Price</b></td><td>{price}</td></tr>
    <tr><td style="padding: 4px 12px 4px 0;"><b>Implied USD</b></td><td>{usd}</td></tr>
    <tr><td style="padding: 4px 12px 4px 0;"><b>Timestamp</b></td><td>{ts}</td></tr>
  </table>
  <p style="margin-top: 1em;"><a href="{safe_url}">Open market</a></p>
</body>
</html>
"""


def send_whale_alert(alert: dict) -> None:
    if not config.EMAIL_PASSWORD or config.EMAIL_PASSWORD == "your-app-password":
        logger.warning("EMAIL_PASSWORD not set; skipping email send.")
        return
    subject = build_subject(alert)
    html_body = build_html_body(alert)
    plain = (
        f"Platform: {alert.get('platform')}\n"
        f"Market: {alert.get('market_title')}\n"
        f"Side: {alert.get('side')}\n"
        f"Contracts: {alert.get('contracts')}\n"
        f"Price: {alert.get('price')}\n"
        f"USD: {_format_usd(float(alert['usd_value']))}\n"
        f"Time: {alert.get('timestamp')}\n"
        f"Link: {alert.get('url')}\n"
    )

    msg = MIMEMultipart("alternative")
    msg["Subject"] = subject
    msg["From"] = config.EMAIL_SENDER
    msg["To"] = config.EMAIL_RECIPIENT
    msg.attach(MIMEText(plain, "plain", "utf-8"))
    msg.attach(MIMEText(html_body, "html", "utf-8"))

    context = ssl.create_default_context()
    with smtplib.SMTP_SSL("smtp.gmail.com", 465, context=context) as server:
        server.login(config.EMAIL_SENDER, config.EMAIL_PASSWORD)
        server.sendmail(config.EMAIL_SENDER, [config.EMAIL_RECIPIENT], msg.as_string())
    logger.info("Sent alert: %s", subject[:80])
