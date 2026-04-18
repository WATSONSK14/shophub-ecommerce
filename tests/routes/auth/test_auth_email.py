import pytest
from app.models import User, Token
from app.extensions import db
from werkzeug.security import generate_password_hash
from flask import url_for
from unittest.mock import patch, MagicMock
from app.services.token_service import EMAIL_VERIFICATION_SALT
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

#Verify Email



def test_invalid_token(client):
    invalid_token = "randomcode1231241x414614"

    response = client.get(f"/verify/{invalid_token}", follow_redirects = True)

    assert response.status_code == 200
    assert b"The verification link is invalid or expired." in response.data
    
    
    res = client.get(f"/verify/{invalid_token}", follow_redirects = False)
    assert res.status_code == 302
    assert res.headers["Location"].endswith(url_for("auth.login"))


def test_already_verified_user(client, create_user, create_token):
    user = create_user()
    create_token(user)

    data = {
        "username":"testuser",
        "email":"testuser@gmail.com",
        "password":"123456",
        "two_password":"123456",
    }

    with patch("app.routes.auth.auth.generate_verification_token") as token:
        client.post("/register", data=data, follow_redirects=True)
        token.return_value = "fake-token"

    
    with patch("app.routes.auth.auth.confirm_verification_token") as email:

        email.return_value = "testuser@gmail.com"
        response = client.get(f"/verify/fake-token", follow_redirects=True)

        email.assert_called_once_with('fake-token', EMAIL_VERIFICATION_SALT, expiration=3600)

        assert response.status_code == 200
        assert b"This account has already been verified." in response.data


def test_not_verified_user(client, create_user, create_token):
    user = create_user(is_verified=False)
    saved_user = db.session.get(User, user.id)
    token = create_token(user)
    saved_token = db.session.get(Token, token.id)

    with patch("app.routes.auth.auth.generate_verification_token") as mock_token:
        mock_token.return_value = "fake-token"


    with patch("app.routes.auth.auth.confirm_verification_token") as email:
        email.return_value = "testuser@gmail.com"
        response = client.get(f"/verify/fake-token", follow_redirects=True)

        email.assert_called_once_with('fake-token', EMAIL_VERIFICATION_SALT, expiration=3600)
        assert response.status_code == 200
        assert b"verified" in response.data
        assert saved_user.is_active == True
        assert saved_token.is_active == False


def test_not_token_db(client, create_user, create_token):
    user = create_user(is_verified=False)
    create_token(user, is_active=False)

    with patch("app.routes.auth.auth.generate_verification_token") as mock_token:
        mock_token.return_value = "fake-token"


    with patch("app.routes.auth.auth.confirm_verification_token") as email:
        email.return_value = "testuser@gmail.com"
        response = client.get(f"/verify/fake-token", follow_redirects=True)

        email.assert_called_once_with('fake-token', EMAIL_VERIFICATION_SALT, expiration=3600)

        assert response.status_code == 200
        assert b"Your verification token has expired. Please request a new code and try again." in response.data

#Resend Verification

def test_resend_verification_not_user(client):
    data = {
        "email":"testmail@gmail.com",
    }
    
    response = client.post("/resend-verification", data=data, follow_redirects=True)

    assert response.status_code == 200
    assert b"User not found." in response.data

def test_resend_verification_already_verified_user(client, create_user):
    create_user()

    data = {
        "email":"testuser@gmail.com",
    }

    response = client.post("/resend-verification", data=data, follow_redirects=True)

    assert response.status_code == 200
    assert b"This account has already been verified. You may now log in." in response.data

    res = client.post("/resend-verification", data=data, follow_redirects=False)

    assert res.status_code == 302
    assert res.headers["Location"].endswith(url_for('auth.login'))


def test_resend_verification_success(client, create_user):
    user = create_user(is_verified=False)
    saved_user = db.session.get(User, user.id)

    data = {
        "email":"testuser@gmail.com"
    }


    with patch("app.routes.auth.auth.generate_verification_token") as token, \
         patch("app.routes.auth.auth.verification_url") as vf_url, \
         patch("app.routes.auth.auth.send_mail") as send_mail:
        
        token.return_value = "fake-token"
        vf_url.return_value = "fake-url"
        
        response = client.post("/resend-verification", data=data, follow_redirects=True)

        token.assert_called_once_with(data["email"], EMAIL_VERIFICATION_SALT)
        vf_url.assert_called_once_with(token="fake-token", route="auth.verify_email")
        send_mail.assert_called_once_with(user_email=saved_user.email, subject="Email Verification"
                                          ,body=f"Please click here to verify your email address. fake-url")
        
        
        assert response.status_code == 200
        assert b"We have resent your verification code. Please check your email inbox." in response.data
        assert saved_user.last_email_send is not None


def test_resend_verification_failed(client, create_user):
    create_user(last_email_send= datetime(2027, 4, 2, 12, 45, 30, 123456), is_verified=False)

    data = {
        "email":"testuser@gmail.com"
    }


    response = client.post("/resend-verification", data=data, follow_redirects=True)

        
    assert response.status_code == 200
    assert b"You can request a new verification code again after" in response.data


def test_resend_verification_redirect(client):

    response = client.get("/resend-verification")
    assert response.status_code == 200

