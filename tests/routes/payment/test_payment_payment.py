import pytest
from app.extensions import db
from app.models import User, Product, Category, Order
from werkzeug.security import generate_password_hash
from types import SimpleNamespace
from unittest.mock import patch, MagicMock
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
def user_data():
    def _user_data():
        data = {
            "username": "testuser",
            "password": "123456",
        }
        return data
    return _user_data


@pytest.fixture
def create_session_cart():
    def _create_session_cart():
        return {
            "1": 2,
            "2": 4,
            "3": 1,
        }
    return _create_session_cart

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
def create_order(app):
    def _create_order(user, **kwargs):

        order = Order(
            user_id=kwargs.get("user_id", user.id),
            total_price=kwargs.get("total_price", 30000),
            order_status=kwargs.get("order_status","pending"),
        )
        db.session.add(order)
        db.session.commit()

        return order
    return _create_order

def test_payment_create_checkout_not_cart(client, create_user, user_data):
    create_user()
    data = user_data()

    client.post("/login", data=data, follow_redirects=False)

    response = client.post("/payment/create-checkout-session", follow_redirects=True)
    
    assert response.status_code == 200
    assert b"Cart not found." in response.data


def test_payment_not_product_equal_session(client, create_user, user_data, create_session_cart):
    create_user()
    data = user_data()

    client.post("/login", data=data, follow_redirects=False)

    with client.session_transaction() as sess:
        sess["cart"] = create_session_cart()

    response = client.post("/payment/create-checkout-session", follow_redirects=True)

    assert response.status_code == 200
    assert b"Some products are no longer available." in response.data



def test_payment_checkout_success(client, create_user, user_data, create_session_cart, create_product):
    create_user()
    data = user_data()

    create_product(select=1, name="apple", slug="apple",)
    create_product(select=2, name="pear", slug="pear")
    create_product(select=3, name="banana", slug="banana")

    client.post("/login", data=data, follow_redirects=False)

    with client.session_transaction() as sess:
        sess["cart"] = create_session_cart()

    fake_checkout = SimpleNamespace(
        url="https://checkout.stripe.com/fake-session"
    )

    with patch("app.routes.payment.payment.stripe.checkout.Session.create") as mock_stripe_create:
        mock_stripe_create.return_value = fake_checkout

        response = client.post("/payment/create-checkout-session", follow_redirects=False)

        assert response.status_code == 303
        assert response.location == "https://checkout.stripe.com/fake-session"
        mock_stripe_create.assert_called_once()


def test_payment_checkout_exception(client, create_user, user_data, create_product):
    create_user()
    data = user_data()

    create_product(select=1, name="apple", slug="apple")
    create_product(select=2, name="pear", slug="pear")
    create_product(select=3, name="banana", slug="banana")
    client.post("/login", data=data, follow_redirects=False)

    with client.session_transaction() as sess:
        sess["cart"] = {"1": "abc"}

    response = client.post("/payment/create-checkout-session", follow_redirects=False)

    assert response.status_code == 302
    assert response.headers["Location"].endswith(url_for('cart.cart'))


def test_payment_checkout_lock_postgrsql(client, create_user, user_data, create_product, create_session_cart):
    create_user()
    data = user_data()

    create_product(select=1, name="apple", slug="apple")
    create_product(select=2, name="pear", slug="pear")
    create_product(select=3, name="banana", slug="banana")
    client.post("/login", data=data, follow_redirects=False)

    with client.session_transaction() as sess:
        sess["cart"] = create_session_cart()

    with patch("app.routes.payment.payment.db.engine.dialect.name", "postgresql"):
        with patch("sqlalchemy.sql.selectable.Select.with_for_update") as mock_lock:

            response = client.post("/payment/create-checkout-session", follow_redirects=False)

            assert mock_lock.called

            assert response.status_code == 302


def test_payment_invalid_form_redirects_to_checkout(client, create_user, user_data, create_session_cart, create_product):
    create_user()
    data = user_data()

    create_product(select=1, name="apple", slug="apple")

    client.post("/login", data=data, follow_redirects=False)

    with client.session_transaction() as sess:
        sess["cart"] = create_session_cart()

    mock_form = MagicMock()
    mock_form.validate_on_submit.return_value = False

    with patch("app.routes.payment.payment.CartForm", return_value=mock_form):
        response = client.post("/payment/create-checkout-session", follow_redirects=False)

    assert response.status_code == 302
    assert response.headers["Location"].endswith(url_for("checkout.checkout_get"))




def test_payment_order_success_not_order(client, create_user, user_data):
    create_user()
    data = user_data()
    client.post("/login", data=data, follow_redirects=False)

    response = client.get("/payment/success/1", follow_redirects=False)

    assert response.status_code == 302
    assert response.headers["Location"].endswith(url_for('main.home'))


def test_payment_order_success_not_session(client, create_user, user_data, create_order):
    user = create_user()
    create_order(user)
    data = user_data()
    client.post("/login", data=data, follow_redirects=False)

    response = client.get("/payment/success/1", follow_redirects=True)

    assert response.status_code == 200
    assert b"Payment session not found." in response.data



def test_payment_order_successfully(client, create_user, user_data, create_order, create_session_cart):
    user = create_user()
    create_order(user)
    data = user_data()
    client.post("/login", data=data, follow_redirects=False)

    with client.session_transaction() as sess:
        sess["cart"] = create_session_cart()


    with patch("app.routes.payment.payment.stripe.checkout.Session.retrieve") as mock_retrieve:
        mock_session = MagicMock()
        mock_session.payment_status = "pending"
        mock_session.id = 3
        mock_retrieve.return_value = mock_session

        response = client.get("/payment/success/1?session_id=1", follow_redirects=False)

    assert response.headers["Location"].endswith(url_for('cart.cart'))


def test_payment_order_payment_status_paid(client, create_user, user_data, create_order, create_session_cart):
    user = create_user()
    order = create_order(user)
    saved_order = db.session.get(Order, order.id)
    data = user_data()
    client.post("/login", data=data, follow_redirects=False)

    with client.session_transaction() as sess:
        sess["cart"] = create_session_cart()


    with patch("app.routes.payment.payment.stripe.checkout.Session.retrieve") as mock_retrieve:
        mock_session = MagicMock()
        mock_session.payment_status = "paid"
        mock_session.id = 1
        mock_retrieve.return_value = mock_session

        response = client.get("/payment/success/1?session_id=1", follow_redirects=True)

        assert response.status_code == 200
        assert saved_order.order_status == "paid"
