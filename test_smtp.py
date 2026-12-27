
from services.email_service import (
    get_smtp_configuration,
    send_email
)


# -----------------------------------------
# 1. CHECK SMTP CONFIGURATION
# -----------------------------------------

try:

    config = get_smtp_configuration()

    print("SMTP CONFIGURATION LOADED!")
    print("SMTP Server:", config["server"])
    print("SMTP Port:", config["port"])
    print("Sender Email:", config["sender"])

except Exception as e:

    print("CONFIGURATION ERROR:", e)
    raise SystemExit


# -----------------------------------------
# 2. PREPARE TEST EMAIL
# -----------------------------------------

recipient = "your_test_recipient@gmail.com"

subject = "AutoData AI - SMTP Integration Test"

body = """
Hello,

This is a test email from AutoData AI.

The Gmail SMTP integration is being tested.

Regards,
AutoData AI
"""


# -----------------------------------------
# 3. SEND TEST EMAIL
# -----------------------------------------

result = send_email(
    recipient=recipient,
    subject=subject,
    body=body,
    attachment_paths=[]
)


# -----------------------------------------
# 4. DISPLAY RESULT
# -----------------------------------------

print("\nEMAIL STATUS:")
print(result["status"])

if result["status"] == "sent":

    print("Email successfully delivered to Gmail SMTP server.")

else:

    print("Email sending failed.")
    print("Error:", result["error"])
