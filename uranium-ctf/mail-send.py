import smtplib
from email.message import EmailMessage

SMTP_SERVER = "10.48.183.87"
SMTP_PORT = 25

msg = EmailMessage()
msg["From"] = "mayomacam@test.local"
msg["To"] = "hakanbey@uranium.thm"
msg["Subject"] = "CTF Test"

msg.set_content("""
Hello,

Please find my application attached.

Regards,
Hakan
""")

# Attach the application file
with open("application", "rb") as f:
    data = f.read()

msg.add_attachment(
    data,
    maintype="application",
    subtype="octet-stream",
    filename="application"
)

with smtplib.SMTP(SMTP_SERVER, SMTP_PORT, timeout=10) as smtp:
    smtp.set_debuglevel(1)
    smtp.send_message(msg)

print("[+] Application email sent")
