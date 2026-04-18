import pytest
from app.extensions import db
from app.models import User, Token
from werkzeug.security import generate_password_hash, check_password_hash
from flask import url_for
from unittest.mock import patch
from app.services import PASSWORD_RESET_SALT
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

#ForgotPassword

def test_forgot_password_not_user(client):
    
    data={
        "email":"testuser@gmail.com",
    }

    response = client.post("/forgot-password", data=data, follow_redirects=True)
    
    assert response.status_code == 200
    assert b"No such user exists. Please try again." in response.data


def test_forgot_password_not_verified_user(client, create_user):
    create_user(is_verified=False)

    data={
        "email":"testuser@gmail.com",
    }

    response = client.post("/forgot-password", data=data, follow_redirects=False)

    assert response.status_code == 302
    assert response.headers["Location"].endswith(url_for('auth.resend_verification'))


def test_forgot_password_success(client, create_user):
    create_user()

    data={
        "email":"testuser@gmail.com",
    }

    with patch("app.routes.auth.auth.generate_verification_token") as mock_token, \
         patch("app.routes.auth.auth.verification_url") as mock_url, \
         patch("app.routes.auth.auth.send_mail") as mock_mail:

        mock_token.return_value = "fake-token"
        mock_url.return_value = "fake-url"


        response = client.post("/forgot-password", data=data, follow_redirects=True)


        
        mock_token.assert_called_once_with(data["email"], PASSWORD_RESET_SALT)
        mock_url.assert_called_once_with(token='fake-token', route='auth.reset_password')
        mock_mail.assert_called_once_with(data["email"], subject="Reset Password", body=f"Please click here to reset your password.fake-url")

        assert response.status_code == 200
        assert b"The password reset link has been sent to your email address." in response.data


def test_forgot_password_delay_mail(client, create_user):
    now = datetime.utcnow()
    create_user(last_email_send=now)

    data={
        "email":"testuser@gmail.com",
    }

    with patch("app.routes.auth.auth.generate_verification_token") as mock_token, \
         patch("app.routes.auth.auth.verification_url") as mock_url:

        mock_token.return_value = "fake-token"
        mock_url.return_value = "fake-url"


        response = client.post("/forgot-password", data=data, follow_redirects=True)


        assert response.status_code == 200
        assert b"You can request a new verification code again after" in response.data

def test_forgot_password_redirect(client):
    response = client.get('/forgot-password', follow_redirects=False)
    assert response.status_code == 200

#ResetPassword

def test_reset_password_not_email(client, create_user):
    create_user()

    invalid_token = "sdjfn23ox5123x412xrwe"

    with patch("app.routes.auth.auth.confirm_verification_token") as token_check_mock:

        token_check_mock.return_value = None

        response = client.get(f'/reset-password/{invalid_token}', follow_redirects=True)

        assert response.status_code == 200
        assert b"The reset link is invalid or expired." in response.data


    res = client.get(f'/reset-password/{invalid_token}', follow_redirects=False)

    assert res.status_code == 302
    assert res.headers["Location"].endswith(url_for('main.home'))


def test_reset_password_success(client, create_user, create_token):
    user = create_user()
    saved_user = db.session.get(User, user.id)
    create_token(user)


    invalid_token = "fake-token"

    data={
        "password":"15968653196",
        "two_password":"15968653196",
    }

    with patch("app.routes.auth.auth.confirm_verification_token") as token_check_mock:

        token_check_mock.return_value = "testuser@gmail.com"

        response = client.post(f'/reset-password/{invalid_token}', data=data, follow_redirects=True)

        token_check_mock.assert_called_once_with(invalid_token,PASSWORD_RESET_SALT,expiration=1800)
        
        new_password = check_password_hash(saved_user.password, "15968653196")

        assert response.status_code == 200
        assert b"Password reset successful. Redirecting..." in response.data
        assert new_password == True


def test_reset_password_token_not_is_active(client, create_token, create_user):
    user = create_user()
    create_token(user, is_active=False)

    with patch("app.routes.auth.auth.confirm_verification_token") as mock_mail:
        mock_mail.return_value = "testuser@gmail.com"

        response = client.post("/reset-password/fake-token", follow_redirects=True)

        assert response.status_code == 200
        assert b"Your verification token has expired. Please request a new code and try again." in response.data




def test_reset_password_render_template(client):
    email = "testuser@gmail.com"
    token = generate_verification_token(email, PASSWORD_RESET_SALT)
    response = client.get(f'/reset-password/{token}')

    assert response.status_code == 200

    assert b'<form' in response.data
    assert b'name="password"' in response.data