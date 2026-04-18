import pytest
from flask import url_for
from app.extensions import db
from app.models import Category, Product, User
from werkzeug.security import generate_password_hash


@pytest.fixture
def create_session_cart():
    def _create_session_cart():
        return {
            "1": 2,
            "2": 4,
        }
    return _create_session_cart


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
def create_product(app):
    def _create_product(select, **kwargs):
        category = Category(
            name=f"elektronik {select}",
            slug=f"elektronik-{select}"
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
            category=kwargs.get("category", category)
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


def test_public_checkout_not_cart(client, create_user, user_data):
    create_user()
    data = user_data()
    client.post("/login", data=data, follow_redirects=False)

    response = client.get("/checkout/", follow_redirects=False)

    assert response.status_code == 302
    assert response.headers["Location"].endswith(url_for('cart.cart'))


def test_public_checkout_quantity_not_equal_stock(client, create_user, user_data, create_session_cart, create_product):
    create_product(select=1, name="apple", slug="apple", stock=1)
    create_product(select=2, name="pear", slug="pear", stock=300)

    create_user()
    data = user_data()
    client.post("/login", data=data, follow_redirects=False)

    with client.session_transaction() as sess:
        sess["cart"] = create_session_cart()


    response = client.get("/checkout/", follow_redirects=False)

    assert response.status_code == 302
    assert response.headers["Location"].endswith(url_for('cart.cart'))


def test_public_checkout_cart_not_equal_db(client, create_user, user_data, create_session_cart, create_product):
    create_product(select=1, name="apple", slug="apple", stock=1)
    create_user()
    data = user_data()
    client.post("/login", data=data, follow_redirects=False)

    with client.session_transaction() as sess:
        sess["cart"] = create_session_cart()


    response = client.get("/checkout/", follow_redirects=True)
    res = client.get("/checkout/", follow_redirects=False)

    assert response.status_code == 200
    assert b"One or more items in your cart are unavailable. Please check your cart." in response.data
    assert res.status_code == 302
    assert res.headers["Location"].endswith(url_for('cart.cart'))


def test_public_checkout_cart_success(client, create_user, user_data, create_session_cart, create_product):
    create_product(select=1, name="apple", slug="apple", stock=100)
    create_product(select=2, name="pear", slug="pear", stock=300)

    create_user()
    data = user_data()
    client.post("/login", data=data, follow_redirects=False)

    with client.session_transaction() as sess:
        sess["cart"] = create_session_cart()


    response = client.get("/checkout/", follow_redirects=True)



    assert response.status_code == 200
    assert b"apple" in response.data
