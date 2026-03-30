import smtplib
from email.mime.text import MIMEText
import requests

class SlackAlerter:
    def __init__(self, webhook_url=None):
        self.webhook_url = webhook_url
    def send(self, title, text):
        if not self.webhook_url: return
        payload = {"text": f"*{title}*\n{text}"}
        try:
            requests.post(self.webhook_url, json=payload, timeout=10)
        except Exception:
            pass

class EmailAlerter:
    def __init__(self, smtp_host=None, smtp_port=587, username=None, password=None, from_addr=None, to_addrs=None):
        self.smtp_host = smtp_host; self.smtp_port = smtp_port
        self.username = username; self.password = password
        self.from_addr = from_addr; self.to_addrs = to_addrs or []
    def send(self, subject, text):
        if not (self.smtp_host and self.username and self.password and self.from_addr and self.to_addrs):
            return
        msg = MIMEText(text)
        msg["Subject"] = subject
        msg["From"] = self.from_addr
        msg["To"] = ", ".join(self.to_addrs)
        try:
            with smtplib.SMTP(self.smtp_host, self.smtp_port, timeout=20) as s:
                s.starttls()
                s.login(self.username, self.password)
                s.sendmail(self.from_addr, self.to_addrs, msg.as_string())
        except Exception:
            pass