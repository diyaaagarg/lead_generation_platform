from app.services.smtp_service import SMTPService

smtp = SMTPService()

smtp.send_email(
    "YOUR_EMAIL@gmail.com",
    "SMTP Test",
    "Congratulations! SMTP is working."
)