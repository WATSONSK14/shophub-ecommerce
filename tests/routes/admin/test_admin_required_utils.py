import pytest
from app.extensions import db
from app.models import User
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



def test_admin_request_not_authenticated(client):
    response = client.get("/admin/", follow_redirects=False)

    assert response.status_code == 302
    assert response.headers["Location"].endswith(url_for('main.home'))



def test_admin_request_not_admin(client, create_user, user_data):
    create_user()
    user = user_data()
    client.post("/login", data=user, follow_redirects=False)

    response = client.get("/admin/", follow_redirects=True)
    res = client.get("/admin/", follow_redirects=False)

    assert response.status_code == 200
    assert b"Unauthorized Access!" in response.data
    assert res.headers["Location"].endswith(url_for('main.home'))