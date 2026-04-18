import pytest
from app.models import User
from app.extensions import db
from werkzeug.security import generate_password_hash
from flask import url_for


@pytest.fixture()
def create_user(app):
    def _create_user(**kwagrs):
        user = User(
            username=kwagrs.get("username","testuser"),
            email=kwagrs.get("email", "testuser@gmail.com"),
            password=generate_password_hash(kwagrs.get("password", "123456")),
            is_verified=kwagrs.get("is_verified", True),
        )
        db.session.add(user)
        db.session.commit()

        return user
    return _create_user



@pytest.fixture()
def user_data():
    def _user_data():
        data = {
            "username": "testuser",
            "password": "123456",
        }
        return data
    return _user_data



def test_login_redirects_if_user_already_authenticated(client,create_user, user_data):
    create_user()

    data = user_data()

    client.post("/login", data=data, follow_redirects=False)

    response = client.get("/login", follow_redirects=True)

    assert response.status_code == 200
    assert b"You are already logged in!" in response.data


def test_login_shows_error_if_user_not_found(client, user_data):
    data = user_data()

    response = client.post("/login", data=data, follow_redirects=False)

    assert response.status_code == 200
    assert b"No such user found. Please check your credentials." in response.data


def test_login_fails_with_wrong_password(client, user_data, create_user):
    create_user(password="15615616234")
    data = user_data()

    response = client.post("/login", data=data, follow_redirects=False)

    assert response.status_code == 200
    assert b"Invalid username or password. Please check your credentials and try again!" in response.data


def test_login_not_verified_user(client, create_user, user_data):
    create_user(is_verified=False)
    data = user_data()

    response = client.post("/login", data=data, follow_redirects=False)

    assert response.status_code == 302
    assert response.headers["Location"].endswith(url_for("auth.login"))


def test_login_page_load(client):
    response = client.get("/login", follow_redirects=False)

    assert response.status_code == 200
    assert b"login" in response.data.lower()


def test_logout_success(client, create_user, user_data):
    create_user()
    data = user_data()
    client.post("/login", data=data, follow_redirects=False)

    response = client.post("/logout", follow_redirects=True)

    assert response.status_code == 200
    assert b"Logout Successful!" in response.data

def test_logout_failed(client):
    response = client.post("/logout", follow_redirects=False)

    assert response.status_code == 302
    assert response.headers["Location"].endswith(url_for('main.home'))