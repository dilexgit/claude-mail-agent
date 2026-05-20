import smtplib
from email.mime.text import MIMEText

def send_email(to_email, subject, body):
    sender_email = "dilekozcan91@gmail.com"
    app_password = "wjwtxsvbevqzbuiz"

    msg = MIMEText(body)
    msg["Subject"] = subject
    msg["From"] = sender_email
    msg["To"] = to_email

    with smtplib.SMTP_SSL("smtp.gmail.com", 465) as server:
        server.login(sender_email, app_password)
        server.send_message(msg)

    print(f"✔ Gönderildi → {to_email}")