import smtplib
import os
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from datetime import datetime
from dotenv import load_dotenv

load_dotenv()


def send_newsletter(html_content: str) -> None:
    """
    Gmail SMTP로 HTML 뉴스레터를 발송.
    .env에서 GMAIL_USER, GMAIL_APP_PASSWORD, RECIPIENTS 로드.
    """
    gmail_user = os.getenv("GMAIL_USER")
    gmail_password = os.getenv("GMAIL_APP_PASSWORD")
    recipients_raw = os.getenv("RECIPIENTS", "")

    if not gmail_user or not gmail_password:
        raise ValueError(".env에 GMAIL_USER, GMAIL_APP_PASSWORD를 설정하세요.")
    if not recipients_raw:
        raise ValueError(".env에 RECIPIENTS를 설정하세요.")

    recipients = [r.strip() for r in recipients_raw.split(",") if r.strip()]
    subject = f"[건설안전 뉴스레터] {datetime.now().strftime('%Y년 %m월 %d일')} 주간 뉴스"

    msg = MIMEMultipart("alternative")
    msg["Subject"] = subject
    msg["From"] = gmail_user
    msg["To"] = ", ".join(recipients)

    msg.attach(MIMEText(html_content, "html", "utf-8"))

    with smtplib.SMTP("smtp.gmail.com", 587) as server:
        server.ehlo()
        server.starttls()
        server.login(gmail_user, gmail_password)
        server.sendmail(gmail_user, recipients, msg.as_string())

    print(f"발송 완료: {len(recipients)}명 → {', '.join(recipients)}")
