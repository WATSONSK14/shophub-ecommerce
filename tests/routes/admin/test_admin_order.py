import pytest
from app.extensions import db
from app.models import User, Category, Product, Order
from werkzeug.security import generate_password_hash
from flask import url_for


@pytest.fixture
def create_user(app):
    def _create_user(**kwargs):
        user = User(
            username=kwargs.get("username", "testuser"),
            email=kwargs.get("email", "testuser@gmail.com"),
            password=generate_password_hash(kwargs.get("password", "123456")),
            is_verified=kwargs.get("is_verified", True),
            is_admin=kwargs.get("is_admin", True),
        )
        db.session.add(user)
        db.session.commit()
        return user

    return _create_user


@pytest.fixture()
def create_product(app):
    def _create_product(**kwargs):

        category = Category(
            name=kwargs.get("name","elektronik ürün"),
            slug=kwargs.get("slug","elektronik-ürün"),
            description=kwargs.get("description","elektronik ürün"),
            image_url=kwargs.get("image_url", "https://denemeimage.com")
        )
        db.session.add(category)
        db.session.commit()

        product = Product(
            name=kwargs.get("name", "kablolu kulaklık"),
            slug=kwargs.get("slug", "kablolu-kulaklık"),
            description=kwargs.get("description", "Galaxy Note 10 Pro Kablolu Kulaklık"),
            price=kwargs.get("price", 14000),
            stock=kwargs.get("stock", 0),
            image_url=kwargs.get("image_url", "https://deneblabalbablalb.com"),
            is_active=kwargs.get("is_active", True),
            category=category
        )

        db.session.add(product)
        db.session.commit()
        return product
    return _create_product


@pytest.fixture()
def user_data():
    def _user_data():
        data = {
            "username": "testuser",
            "password": "123456",
        }
        return data
    return _user_data

@pytest.fixture()
def create_order(app):
    def _create_order(**kwargs):
        user = User(
            username="test_username",
            password="test_password",
            email="test_password@gmail.com",
        )
        db.session.add(user)
        db.session.commit()

        order = Order(
            user_id=kwargs.get("user_id", user.id),
            total_price=kwargs.get("total_price", 30000),
            order_status=kwargs.get("order_status","pending"),
        )
        db.session.add(order)
        db.session.commit()

        return order
    return _create_order


def test_admin_order_redirect(client, create_user, user_data):
    create_user()
    user = user_data()
    client.post("/login", data=user, follow_redirects=False)

    response = client.get('/admin/order/', follow_redirects=True)

    assert response.status_code == 200
    assert b"order" in response.data


def test_admin_order_detail_not_order(client, create_user, user_data):
    create_user()
    user = user_data()
    client.post("/login", data=user, follow_redirects=False)

    response = client.get("/admin/order/3", follow_redirects=True)

    assert response.status_code == 200
    assert b"Order not found." in response.data


def test_admin_order_detail_success(client, create_user, user_data, create_order):
    create_user()
    create_order()
    user = user_data()
    client.post("/login", data=user, follow_redirects=False)

    response = client.get("/admin/order/1", follow_redirects=True)

    assert response.status_code == 200
    assert b"pending" in response.data


def test_admin_order_update_not_order(client, create_user, user_data):
    create_user()
    user = user_data()
    client.post("/login", data=user, follow_redirects=False)

    response = client.post("/admin/order/order-status/2", data={"action":"paid"}, follow_redirects=True)

    assert response.status_code == 200
    assert b"Order not found" in response.data


def test_admin_order_update_success(client, create_user, user_data, create_order):
    create_user()
    create_order()
    user = user_data()
    client.post("/login", data=user, follow_redirects=False)

    response = client.post("/admin/order/order-status/1", data={"action":"shipped"}, follow_redirects=True)
    res = client.post("/admin/order/order-status/1", data={"action":"23x2"}, follow_redirects=True)

    assert response.status_code == 200
    assert b"Order status updated." in response.data
    assert res.status_code == 200
    assert b"Invalid status value." in res.data

