import pytest
from app.extensions import db
from app.models import User, Order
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
            last_email_send=kwagrs.get("last_email_send", None)
        )
        db.session.add(user)
        db.session.commit()

        return user
    return _create_user

@pytest.fixture()
def create_order(app):
    def _create_order(user, **kwargs):
        order = Order(
            user_id=user.id,
            total_price=kwargs.get("total_price", 30000),
            order_status=kwargs.get("order_status", "pending"),
        )
        db.session.add(order)
        db.session.commit()

        return order
    return _create_order


@pytest.fixture()
def user_data():
    def _user_data():
        data = {
            "username": "testuser",
            "password": "123456",
        }
        return data
    return _user_data



def test_profile_redirect_profile(client, create_user, user_data):
    create_user()
    data = user_data()

    client.post("/login", data=data, follow_redirects=False)


    response = client.get("/profile/")
    
    assert response.status_code == 200


def test_profile_redirect_orders(client, create_user, user_data):
    create_user()
    data = user_data()

    client.post("/login", data=data, follow_redirects=False)


    response = client.get("/profile/orders")
    
    assert response.status_code == 200


def test_profile_order_detail_success(client,user_data, create_order, create_user):
    user = create_user()
    data = user_data()
    order = create_order(user=user)
    saved_order = db.session.get(Order, order.id)

    client.post("/login", data=data, follow_redirects=False)

    response = client.get(f"/profile/orders/{saved_order.id}", follow_redirects=True)

    assert response.status_code == 200
    assert saved_order is not None
    assert saved_order.total_price == 30000
    



def test_profile_order_detail_not_order(client, create_user, user_data):
    create_user()
    data = user_data()

    client.post("/login", data=data, follow_redirects=False)

    response = client.get(f"/profile/orders/{3}", follow_redirects=True)
    res = client.get(f"/profile/orders/{3}", follow_redirects=False)

    assert response.status_code == 200
    assert b"Order not found." in response.data
    assert res.status_code == 302
    assert res.headers["Location"].endswith(url_for('user_profile.orders'))
