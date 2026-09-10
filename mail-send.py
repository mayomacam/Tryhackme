import smtplib
from email.message import EmailMessage

msg = EmailMessage()
msg["From"] = "attacker@test.local"
msg["To"] = "user@test.local"
msg["Subject"] = "CTF Test"

msg.set_content("""
Hello!

This is a test email from the local SMTP server.
""")

with smtplib.SMTP("127.0.0.1", 2525) as smtp:
    smtp.send_message(msg)

print("[+] Email sent")
