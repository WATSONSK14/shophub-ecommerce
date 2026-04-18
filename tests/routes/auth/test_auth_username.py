import pytest
from app.extensions import db
from app.models import User, Token
from werkzeug.security import generate_password_hash
from flask import url_for
from unittest.mock import patch
from app.services import USERNAME_SEND_SALT
from app.services.token_service import generate_verification_token
from datetime import datetime


@pytest.fixture()
def create_user(app):
    def _create_user(**kwagrs):
        user = User(
            username=kwagrs.get("username","testuser"),
            email=kwagrs.get("email", "testuser@gmail.com"),
            password=generate_password_hash(kwagrs.get("password", "123456")),
            is_verified=kwagrs.get("is_verified", True),
            last_email_send=kwagrs.get("last_email_send", None)
        )
        db.session.add(user)
        db.session.commit()

        return user
    return _create_user

@pytest.fixture()
def create_token():
    def _create_token(user,**kwargs):
        token = Token(
            token=kwargs.get("token", "fake-token"),
            user_id=user.id,
            is_active=kwargs.get("is_active", True),
            reason=kwargs.get("reason", "register"),
        )
        db.session.add(token)
        db.session.commit()

        return token
    return _create_token



def test_forgot_username_not_user(client):
    data = {
        "email":"test@gmail.com",
        "password":"12345567"
    }

    response = client.post('/forgot-username', data=data, follow_redirects=True)

    assert response.status_code == 200
    assert b"No such user exists. Please try again." in response.data


def test_forgot_username_invalid_password(client, create_user):
    create_user()

    data = {
        "email":"testuser@gmail.com",
        "password":"12345567",
    }

    response = client.post('/forgot-username', data=data, follow_redirects=True)

    assert response.status_code == 200
    assert b"Invalid username or password. Please check your credentials and try again!" in response.data


def test_forgot_username_not_verified_user(client, create_user):
    create_user(is_verified=False)

    data = {
        "email":"testuser@gmail.com",
        "password":"123456",
    }

    response = client.post('/forgot-username', data=data, follow_redirects=True)
    res= client.post('/forgot-username', data=data, follow_redirects=False)

    assert response.status_code == 200
    assert res.status_code == 302
    assert b"The user has not been verified. Please complete verification to proceed." in response.data
    assert res.headers["Location"].endswith(url_for('auth.resend_verification'))


def test_forgot_username_success(client, create_user):
    create_user()

    data = {
        "email":"testuser@gmail.com",
        "password":"123456",
    }

    with patch("app.routes.auth.auth.generate_verification_token") as token_mock, \
         patch("app.routes.auth.auth.verification_url") as url_mock, \
         patch("app.routes.auth.auth.send_mail") as mail_mock:
        
        token_mock.return_value = "fake-token"
        url_mock.return_value = "fake-url"

        response = client.post('/forgot-username', data=data, follow_redirects=True)

        token_mock.assert_called_once_with(email=data["email"], salt=USERNAME_SEND_SALT)
        url_mock.assert_called_once_with(token="fake-token", route="auth.send_username")
        mail_mock.assert_called_once_with(data["email"], subject="Send Username", body=f"Click the verification link to learn your username. fake-url")

        assert response.status_code == 200
        assert b"Your Username Has Been Sent to Your Email Address." in response.data


def test_forgot_username_delay_mail(client, create_user):
    now = datetime.utcnow()
    create_user(last_email_send=now)

    data = {
        "email":"testuser@gmail.com",
        "password":"123456",
    }

    with patch("app.routes.auth.auth.generate_verification_token") as token_mock, \
         patch("app.routes.auth.auth.verification_url") as url_mock:
        
        token_mock.return_value = "fake-token"
        url_mock.return_value = "fake-url"

        response = client.post('/forgot-username', data=data, follow_redirects=True)

        assert response.status_code == 200
        assert b"You can request a new verification code again after" in response.data



def test_forgot_username_redirect(client):
    response = client.get('/forgot-username', follow_redirects=True)
    
    assert response.status_code == 200
    assert b"Forgot Username?" in response.data

#SendUsername

def test_send_username_invalid_email(client, create_user):
    create_user()
    
    invalid_token = "awedtxawetawextwaetx123123"

    with patch("app.routes.auth.auth.confirm_verification_token") as token_mock:
        
        token_mock.return_value = None
        
        response = client.get(f'/send-username/{invalid_token}', follow_redirects=True)


        assert response.status_code == 200
        assert b"The reset link is invalid or expired." in response.data


def test_send_username_success(client, create_user, create_token):
    user = create_user()
    create_token(user)

    token = "fake-token"

    with patch("app.routes.auth.auth.confirm_verification_token") as token_mock, \
         patch("app.routes.auth.auth.send_mail") as mail_mock:
        
        token_mock.return_value = "testuser@gmail.com"
        response = client.get(f'/send-username/{token}', follow_redirects=True)

        token_mock.assert_called_once_with(token=token, salt=USERNAME_SEND_SALT, expiration=1800)
        mail_mock.assert_called_once_with("testuser@gmail.com", subject="Username", body=f"Your Username testuser" )

        assert response.status_code == 200
        assert b"Your Username Has Been Sent to Your Email Address." in response.data



def test_send_username_token_not_active(client, create_user, create_token):
    user = create_user()
    create_token(user, is_active=False)

    with patch("app.routes.auth.auth.confirm_verification_token") as email_mock:
        email_mock.return_value = "testuser@gmail.com"

        response = client.post("/send-username/fake-token", follow_redirects=True)

        assert response.status_code == 200
        assert b"Your verification token has expired. Please request a new code and try again." in response.data


def test_send_username_redirect(client):

    token = generate_verification_token(email="testuser@gmail.com", salt=USERNAME_SEND_SALT)

    response = client.get(f'/send-username/{token}')

    assert response.status_code == 200
    assert b"wait" in response.data
