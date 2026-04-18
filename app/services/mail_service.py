from flask import current_app, url_for
from flask_mail import Message
from app.extensions import mail
from email.utils import formataddr



def verification_url(token, route):
    url = url_for(
        route,
        token=token,
        _external=True
    )
    return url


def send_mail(user_email, subject, body):
    msg = Message(
        subject=subject,
        sender=formataddr(("ShopHub", current_app.config["MAIL_DEFAULT_SENDER"])),
        recipients=[user_email],
        body=body,
    )
    mail.send(msg)
    return "Mail-Sent"



