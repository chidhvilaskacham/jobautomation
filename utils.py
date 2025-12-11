import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
import os
from dotenv import load_dotenv

load_dotenv()

def send_notification(job_title, company, job_url, resume_path):
    """
    Sends an email notification via Gmail SMTP.
    """
    sender_email = os.getenv("EMAIL_USER", "").strip()
    sender_password = os.getenv("EMAIL_PASS", "").strip()
    
    if not sender_email or not sender_password:
        print("⚠️ Email credentials missing (EMAIL_USER or EMAIL_PASS in .env). Notification skipped.")
        return

    recipient_email = sender_email 

    subject = f"Applied: {job_title} at {company}"
    body = f"""
    <h2>✅ Applied Successfully!</h2>
    <p><b>Role:</b> {job_title}</p>
    <p><b>Company:</b> {company}</p>
    <p><b>Link:</b> <a href="{job_url}">{job_url}</a></p>
    <p><b>Resume Used:</b> {os.path.basename(resume_path)}</p>
    """

    msg = MIMEMultipart()
    msg['From'] = sender_email
    msg['To'] = recipient_email
    msg['Subject'] = subject
    msg.attach(MIMEText(body, 'html'))

    try:
        print(f"📧 Sending email for {company}...")
        # Plain SMTPLib with SSL as requested
        with smtplib.SMTP_SSL('smtp.gmail.com', 465) as server:
            server.login(sender_email, sender_password)
            server.send_message(msg)
        print("✅ Email sent.")
    except smtplib.SMTPAuthenticationError:
        print("❌ Email Authentication Failed.")
        print("   - Ensure EMAIL_USER is correct.")
        print("   - Ensure EMAIL_PASS is a 16-character Google App Password (NOT your login password).")
        print("   - Check for leading/trailing spaces in .env")
    except Exception as e:
        print(f"❌ Failed to send email: {e}")
