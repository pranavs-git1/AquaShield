import os
import smtplib
import logging
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from datetime import datetime

logger = logging.getLogger(__name__)


def _build_message(ph, tds, turbidity, temperature, risk_score):
    return (
        f"HAZARDOUS WATER QUALITY ALERT\n"
        f"Risk Score: {risk_score:.1f}%\n"
        f"pH: {ph}\n"
        f"TDS: {tds} ppm\n"
        f"Turbidity: {turbidity} NTU\n"
        f"Temperature: {temperature} C\n"
        f"Time: {datetime.utcnow().isoformat()}"
    )


def send_sms(ph, tds, turbidity, temperature, risk_score):
    account_sid = os.environ.get("TWILIO_ACCOUNT_SID")
    auth_token = os.environ.get("TWILIO_AUTH_TOKEN")
    from_number = os.environ.get("TWILIO_PHONE_FROM")
    to_number = os.environ.get("TWILIO_PHONE_TO")

    if not all([account_sid, auth_token, from_number, to_number]):
        logger.warning("Twilio credentials not configured — SMS skipped")
        return False

    try:
        from twilio.rest import Client
        client = Client(account_sid, auth_token)
        message = _build_message(ph, tds, turbidity, temperature, risk_score)
        client.messages.create(body=message, from_=from_number, to=to_number)
        logger.info("SMS alert sent via Twilio")
        return True
    except Exception as e:
        logger.error(f"Failed to send SMS: {e}")
        return False


def send_email(ph, tds, turbidity, temperature, risk_score):
    smtp_host = os.environ.get("SMTP_HOST")
    smtp_user = os.environ.get("SMTP_USER")
    smtp_pass = os.environ.get("SMTP_PASS")
    smtp_port = int(os.environ.get("SMTP_PORT", "587"))
    smtp_secure = os.environ.get("SMTP_SECURE", "false").lower() == "true"
    to_addr = os.environ.get("ALERT_EMAIL_TO")
    from_addr = os.environ.get("ALERT_EMAIL_FROM", smtp_user)

    if not all([smtp_host, smtp_user, smtp_pass, to_addr]):
        logger.warning("SMTP credentials not configured — email skipped")
        return False

    try:
        body = _build_message(ph, tds, turbidity, temperature, risk_score)
        html_body = f"""
        <h2 style='color:red'>HAZARDOUS Water Quality Detected</h2>
        <pre>{body}</pre>
        """
        msg = MIMEMultipart("alternative")
        msg["Subject"] = "HAZARDOUS Water Quality Alert"
        msg["From"] = from_addr
        msg["To"] = to_addr
        msg.attach(MIMEText(body, "plain"))
        msg.attach(MIMEText(html_body, "html"))

        if smtp_port == 465 or smtp_secure:
            with smtplib.SMTP_SSL(smtp_host, smtp_port) as server:
                server.login(smtp_user, smtp_pass)
                server.sendmail(from_addr, to_addr, msg.as_string())
        else:
            with smtplib.SMTP(smtp_host, smtp_port) as server:
                try:
                    server.starttls()
                except Exception:
                    pass
                server.login(smtp_user, smtp_pass)
                server.sendmail(from_addr, to_addr, msg.as_string())

        logger.info("Email alert sent via SMTP")
        return True
    except Exception as e:
        logger.error(f"Failed to send email: {e}")
        return False


def send_hazard_alert(ph, tds, turbidity, temperature, risk_score):
    sms_ok = send_sms(ph, tds, turbidity, temperature, risk_score)
    email_ok = send_email(ph, tds, turbidity, temperature, risk_score)
    return sms_ok or email_ok
