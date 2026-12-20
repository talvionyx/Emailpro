# import smtplib
# from email.message import EmailMessage

# def send_email(config, to_email, to_name, subject, body, from_name):
#     if not config["GMAIL_ADDRESS"] or not config["GMAIL_APP_PASSWORD"]:
#         raise RuntimeError("Gmail SMTP is not configured")
#     msg = EmailMessage()
#     msg["Subject"] = subject
#     msg["From"] = f'{from_name} <{config["GMAIL_ADDRESS"]}>'
#     msg["To"] = to_email
#     msg.set_content(body)
#     with smtplib.SMTP_SSL("smtp.gmail.com", 465, timeout=30) as smtp:
#         smtp.login(config["GMAIL_ADDRESS"], config["GMAIL_APP_PASSWORD"])
#         smtp.send_message(msg)

import smtplib
from email.message import EmailMessage
from email.utils import formataddr


def send_email(config, to_email, to_name, subject, body, from_name):
    if not config["GMAIL_ADDRESS"] or not config["GMAIL_APP_PASSWORD"]:
        raise RuntimeError("Gmail SMTP is not configured")

    msg = EmailMessage()
    msg["Subject"] = subject
    msg["From"] = formataddr((from_name, config["GMAIL_ADDRESS"]))
    msg["To"] = formataddr((to_name, to_email))

    msg.set_content(body)

    with smtplib.SMTP_SSL(
        "smtp.gmail.com",
        465,
        timeout=30
    ) as smtp:
        smtp.login(
            config["GMAIL_ADDRESS"],
            config["GMAIL_APP_PASSWORD"].replace(" ", "")
        )
        smtp.send_message(msg)

    return True
