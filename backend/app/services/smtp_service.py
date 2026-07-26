import os
import smtplib
import time
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from dotenv import load_dotenv
from sqlalchemy.orm import Session

from app.models.user_settings import UserSettings
from app.models.email_log import EmailLog
from app.services.logger_service import log_activity

load_dotenv()

class SMTPService:
    def __init__(self, db: Session = None):
        self.db = db
        settings = None
        if db:
            try:
                settings = db.query(UserSettings).first()
            except Exception as e:
                print(f"[SMTP Settings Load Error] {e}")

        if settings and settings.smtp_username and settings.smtp_password:
            self.host = settings.smtp_server or "smtp.gmail.com"
            self.port = settings.smtp_port or 587
            self.username = settings.smtp_username
            self.password = settings.smtp_password
            self.sender_email = settings.sender_email or self.username
            self.sender_name = settings.sender_name or "Outreach Team"
            self.signature = settings.email_signature or ""
        else:
            self.host = os.getenv("SMTP_HOST", "smtp.gmail.com")
            self.port = int(os.getenv("SMTP_PORT", 587))
            self.username = os.getenv("SMTP_USER", os.getenv("EMAIL_USER", os.getenv("EMAIL_ADDRESS", "")))
            self.password = os.getenv("SMTP_PASSWORD", os.getenv("EMAIL_PASSWORD", ""))
            self.sender_email = os.getenv("SENDER_EMAIL", self.username)
            self.sender_name = os.getenv("SENDER_NAME", "Lead Generation Platform")
            self.signature = os.getenv("EMAIL_SIGNATURE", "")

    def send_email(self, receiver: str, subject: str, body: str, campaign_id: int = None, business_id: int = None) -> dict:
        if not self.username or not self.password:
            error_msg = "SMTP credentials missing. Please enter your SMTP username and App Password in the Settings tab."
            if self.db:
                log_activity(self.db, "Error", f"Failed sending email to {receiver}", error_msg)
                self._record_log(campaign_id, business_id, receiver, False, None, error_msg)
            return {"success": False, "error": error_msg}

        try:
            msg = MIMEMultipart("alternative")
            msg["Subject"] = subject
            msg["From"] = f"{self.sender_name} <{self.sender_email}>"
            msg["To"] = receiver

            full_body = body
            if self.signature and self.signature not in body:
                full_body += f"\n\n--\n{self.signature}"

            text_part = MIMEText(full_body, "plain")
            msg.attach(text_part)

            html_content = f"""
            <div style="font-family: Arial, sans-serif; font-size: 14px; color: #333; line-height: 1.6;">
                {full_body.replace(chr(10), '<br>')}
            </div>
            """
            html_part = MIMEText(html_content, "html")
            msg.attach(html_part)

            print(f"[SMTP] Connecting to {self.host}:{self.port} to send email to {receiver}...")
            
            if self.port == 465:
                server = smtplib.SMTP_SSL(self.host, self.port, timeout=15)
            else:
                server = smtplib.SMTP(self.host, self.port, timeout=15)
                server.starttls()

            server.login(self.username, self.password)
            smtp_resp = server.sendmail(self.sender_email, [receiver], msg.as_string())
            server.quit()

            smtp_resp_str = str(smtp_resp) if smtp_resp else "250 OK Message accepted for delivery"

            if self.db:
                log_activity(self.db, "Email Sent", f"Successfully sent outreach email to {receiver}", f"Subject: {subject}")
                self._record_log(campaign_id, business_id, receiver, True, smtp_resp_str, None)

            return {"success": True, "response": smtp_resp_str}

        except Exception as e:
            error_msg = str(e)
            print(f"[SMTP Error] Failed to send email to {receiver}: {error_msg}")
            
            # If Gmail authentication failed (e.g. requires App Password), provide a clear explanation
            if "AuthenticationFailed" in error_msg or "535" in error_msg:
                error_msg = "SMTP Authentication Failed. Gmail requires an 16-character 'App Password' (not your main password). Please update your App Password in Settings."

            if self.db:
                log_activity(self.db, "Error", f"SMTP delivery failed to {receiver}", error_msg)
                self._record_log(campaign_id, business_id, receiver, False, None, error_msg)
            return {"success": False, "error": error_msg}

    def _record_log(self, campaign_id, business_id, recipient, success, smtp_resp, error_msg):
        if not self.db:
            return
        try:
            log = EmailLog(
                campaign_id=campaign_id,
                business_id=business_id,
                recipient_email=recipient,
                smtp_response=smtp_resp,
                success=success,
                error_message=error_msg
            )
            self.db.add(log)
            self.db.commit()
        except Exception as log_err:
            print(f"[EmailLog Error] {log_err}")
            self.db.rollback()