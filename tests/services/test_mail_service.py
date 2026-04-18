import pytest
from unittest.mock import patch, MagicMock
from app.services.mail_service import verification_url, send_mail
from email.utils import formataddr 

def test_verfication_url():
    with patch("app.services.mail_service.url_for") as mock_url_for:
        mock_url_for.return_value = "https://localhost:5000/verify?token=123"

        result = verification_url(token="123", route="verify")

        mock_url_for.assert_called_once_with("verify", token="123", _external=True)

        assert result == "https://localhost:5000/verify?token=123"


def test_send_mail(app):
    
    with patch("app.services.mail_service.Message") as mock_message, \
         patch("app.services.mail_service.mail") as mock_mail:

        
        app.config["MAIL_DEFAULT_SENDER"] = "test@shophub.com"

        mock_msg_instance = MagicMock()
        mock_message.return_value = mock_msg_instance

        result = send_mail(
            "test_user@gmail.com",
            "test_subject",
            "test_body"
        )
        assert result == "Mail-Sent"

        mock_message.assert_called_once_with(
            subject="test_subject",
            sender=formataddr(("ShopHub", app.config["MAIL_DEFAULT_SENDER"])), 
            recipients=["test_user@gmail.com"],
            body="test_body",
        )

        mock_mail.send.assert_called_once_with(mock_msg_instance)