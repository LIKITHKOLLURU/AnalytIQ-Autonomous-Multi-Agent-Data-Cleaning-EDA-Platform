
import os
import smtplib
import mimetypes

from dotenv import load_dotenv
from email.message import EmailMessage


# Load environment variables
load_dotenv()


# -----------------------------------------
# 1. GET SMTP CONFIGURATION
# -----------------------------------------

def get_smtp_configuration():

    smtp_server = os.getenv("SMTP_SERVER")
    smtp_port = os.getenv("SMTP_PORT")
    sender_email = os.getenv("SENDER_EMAIL")
    app_password = os.getenv("SENDER_APP_PASSWORD")

    if not all([
        smtp_server,
        smtp_port,
        sender_email,
        app_password
    ]):
        raise ValueError(
            "SMTP configuration is incomplete. "
            "Check your .env file."
        )

    return {
        "server": smtp_server,
        "port": int(smtp_port),
        "sender": sender_email,
        "password": app_password.replace(" ", "")
    }


# -----------------------------------------
# 2. CREATE EMAIL MESSAGE
# -----------------------------------------

def create_email_message(
    recipient,
    subject,
    body
):

    config = get_smtp_configuration()

    message = EmailMessage()

    message["From"] = config["sender"]
    message["To"] = recipient
    message["Subject"] = subject

    message.set_content(body)

    return message


# -----------------------------------------
# 3. ATTACH FILES TO EMAIL
# -----------------------------------------

def attach_files(message, attachment_paths):

    attached_files = []

    for file_path in attachment_paths:

        if not os.path.isfile(file_path):
            raise FileNotFoundError(
                f"Attachment not found: {file_path}"
            )

        file_name = os.path.basename(file_path)

        mime_type, encoding = mimetypes.guess_type(
            file_path
        )

        if mime_type is None or encoding is not None:
            mime_type = "application/octet-stream"

        main_type, sub_type = mime_type.split("/", 1)

        with open(file_path, "rb") as file:

            file_data = file.read()

        message.add_attachment(
            file_data,
            maintype=main_type,
            subtype=sub_type,
            filename=file_name
        )

        attached_files.append(file_path)

    return attached_files


# -----------------------------------------
# 4. SEND EMAIL USING GMAIL SMTP
# -----------------------------------------

def send_email(
    recipient,
    subject,
    body,
    attachment_paths=None
):

    try:

        if not recipient or "@" not in recipient:
            raise ValueError("Invalid recipient email address.")

        if not subject or not body:
            raise ValueError(
                "Email subject and body are required."
            )

        if attachment_paths is None:
            attachment_paths = []

        config = get_smtp_configuration()

        # Create email
        message = create_email_message(
            recipient,
            subject,
            body
        )

        # Attach files
        attached_files = attach_files(
            message,
            attachment_paths
        )

        # Connect to Gmail SMTP server
        with smtplib.SMTP(
            config["server"],
            config["port"],
            timeout=30
        ) as server:

            server.ehlo()

            # Enable TLS encryption
            server.starttls()

            server.ehlo()

            # Authenticate with Gmail
            server.login(
                config["sender"],
                config["password"]
            )

            # Send email
            server.send_message(message)

        return {
            "status": "sent",
            "recipient": recipient,
            "subject": subject,
            "attachments": attached_files,
            "error": ""
        }

    except Exception as e:

        return {
            "status": "failed",
            "recipient": recipient,
            "subject": subject,
            "attachments": [],
            "error": str(e)
        }
