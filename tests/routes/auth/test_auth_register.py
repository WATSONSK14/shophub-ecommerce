import pytest
from app.models import User
from app.extensions import db
from werkzeug.security import generate_password_hash, check_password_hash
from flask import url_for
from unittest.mock import patch
from app.services.token_service import EMAIL_VERIFICATION_SALT


@pytest.fixture()
def create_user(app):
    def _create_user(**kwagrs):
        user = User(
            username=kwagrs.get("username","testuser"),
            email=kwagrs.get("email", "testuser@gmail.com"),
            password=generate_password_hash(kwagrs.get("password", "123456")),
            is_verified=True,
        )
        db.session.add(user)
        db.session.commit()

        return user
    return _create_user


def test_register_redirect_if_logged_in(client, create_user):
    create_user(password="123456")
    data = {
        "username": "testuser",
        "password": "123456",
    }

    client.post("/login", data=data, follow_redirects=False)

    response = client.get("/register", follow_redirects=False)

    assert response.status_code == 302
    assert response.headers["Location"].endswith(url_for("main.home"))


def test_register_username_check(client, create_user):
    create_user(username="testuser")
    data = {
        "username":"testuser",
        "email":"testuser@gmail.com",
        "password":"15968545662",
        "two_password":"15968545662",
    }

    response = client.post("/register",data=data, follow_redirects=True)

    assert response.status_code == 200
    assert b"Username already registered" in response.data


def test_register_email_check(client, create_user):
    create_user()
    data = {
        "username":"testuser2",
        "email":"testuser@gmail.com",
        "password":"123456789",
        "two_password":"123456789",
    }

    response = client.post("/register", data=data, follow_redirects=True)

    assert response.status_code == 200
    assert b"Email already registered" in response.data


def test_register_page_loads(client):
    response = client.get("/register")

    assert response.status_code == 200
    assert b"register" in response.data.lower()


def test_register_success(client):

    data = {
        "username":"testuser",
        "email":"testuser@gmail.com",
        "password":"123456",
        "two_password":"123456",
    }

    with patch("app.routes.auth.auth.generate_verification_token") as token, \
         patch("app.routes.auth.auth.verification_url") as vf_url, \
         patch("app.routes.auth.auth.send_mail") as send_mail:
         
        token.return_value = "fake-token"
        vf_url.return_value = "fake-url"

        response = client.post("/register", data=data, follow_redirects=True)
    
        token.assert_called_once_with(data["email"], EMAIL_VERIFICATION_SALT)
        assert token.return_value == "fake-token"

        vf_url.assert_called_once_with(token="fake-token", route="auth.verify_email")
        assert vf_url.return_value == "fake-url"


        send_mail.assert_called_once()
        send_mail_body = send_mail.call_args.kwargs.get('body')
        assert "Please click here to verify your email address" in send_mail_body


    assert response.status_code == 200
    user = db.session.execute(db.select(User).filter_by(email="testuser@gmail.com")).scalar_one_or_none()
    assert user is not None
    assert user.username == "testuser"
    assert user.password != "123456"
    assert check_password_hash(user.password, "123456")



def test_register_db_exception(client):
    data = {
        "username":"testuser",
        "email":"testuser@gmail.com",
        "password":"123456",
        "two_password":"123456",
    }

    with patch("app.routes.auth.auth.db.session.commit") as mock:
        mock.side_effect = Exception("DB error")

        response = client.post("/register", data=data, follow_redirects=True)

        assert response.status_code == 200
        assert b"Something went wrong. Please try again." in response.data