import pytest
from flask import url_for
from app.extensions import db
from app.models import Category, Product


@pytest.fixture
def create_session_cart():
    def _create_session_cart():
        return {
            "1": 2,
            "2": 4,
            "3": 0,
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



def test_public_not_cart(client):
    response = client.get("/cart/", follow_redirects=True)

    assert response.status_code == 200
    assert b"Your cart is empty" in response.data

def test_public_cart_success(client, create_session_cart, create_product):
    create_product(select=1, name="apple", slug="apple")
    create_product(select=2, name="pear", slug="pear")

    with client.session_transaction() as sess:
        sess["cart"] = create_session_cart()

    response = client.get("/cart/", follow_redirects=True)
    
    assert response.status_code == 200
    assert b"apple" in response.data
    assert b"pear" in response.data



def test_public_cart_add_not_product(client):
    response = client.post("/cart/add/1", follow_redirects=True)
    res = client.post("/cart/add/1", follow_redirects=False)

    assert b"Such a product does not exist." in response.data
    assert response.status_code == 200
    assert res.status_code == 302
    assert res.headers["Location"].endswith(url_for('user_product.products'))


def test_public_cart_add_out_of_stock(client, create_product):
    create_product(select=1)
    response = client.post("/cart/add/1", follow_redirects=True)
    res = client.post("/cart/add/1", follow_redirects=False)

    assert response.status_code == 200
    assert b"Out of Stock" in response.data
    assert res.status_code == 302
    assert res.headers["Location"].endswith(url_for('user_product.products'))


def test_public_cart_add_insufficient_stock(client, create_product, create_session_cart):
    create_product(select=1, stock=2)

    with client.session_transaction() as sess:
        sess["cart"] = create_session_cart()

    response = client.post("/cart/add/1", follow_redirects=True)
    assert response.status_code == 200
    assert b"Only 2 units available." in response.data




def test_public_cart_add_success(client, create_product):
    create_product(select=1, stock=300)

    response = client.post("/cart/add/1", follow_redirects=True)
    res = client.post("/cart/add/1", follow_redirects=False)

    assert response.status_code == 200
    assert res.status_code == 302
    assert b"Product added to cart." in response.data


def test_public_cart_remove_not_product_id(client):
    response = client.post("/cart/remove/1", follow_redirects=True)

    assert response.status_code == 200
    assert b"Product not found in cart." in response.data


def test_public_cart_remove_success(client, create_session_cart):
    
    with client.session_transaction() as sess:
        sess["cart"] = create_session_cart()

    response = client.post("/cart/remove/1", follow_redirects=True)

    assert response.status_code == 200


def test_public_cart_update_not_product(client):
    response = client.post("/cart/update/1", follow_redirects=True)

    assert response.status_code == 200
    assert b"Such a product does not exist." in response.data


def test_public_cart_update_not_product_id_in_cart(client, create_product):
    create_product(select=1, name="apple", slug="apple")
    create_product(select=2, name="pear", slug="pear")
    create_product(select=3, name="banana", slug="banana")

    response = client.post("/cart/update/3", follow_redirects=True)

    assert response.status_code == 200
    assert b"Product not found in cart." in response.data


def test_public_cart_update_increase(client, create_product, create_session_cart):
    create_product(select=1, name="apple", slug="apple", stock=2)
    create_product(select=2, name="pear", slug="pear", stock=22)

    data = {
        "action":"increase"
    }

    with client.session_transaction() as sess:
        sess["cart"] = create_session_cart()

    response = client.post("/cart/update/1", data=data, follow_redirects=True)
    res = client.post("/cart/update/2", data=data, follow_redirects=True)

    assert response.status_code == 200
    assert b"Only 2 units available." in response.data

    assert res.status_code == 200


def test_public_cart_update_decrease(client, create_product, create_session_cart):
    create_product(select=1, name="apple", slug="apple", stock=2)
    create_product(select=2, name="pear", slug="pear", stock=22)
    create_product(select=3, name="banana", slug="banana", stock=222)

    data = {
        "action":"decrease"
    }

    with client.session_transaction() as sess:
        sess["cart"] = create_session_cart()

    response = client.post("/cart/update/3", data=data, follow_redirects=True)
    res = client.post("/cart/update/2", data=data, follow_redirects=True)

    assert response.status_code == 200
    assert b"The number of products cannot be reduced any further." in response.data

    assert res.status_code == 200


def test_public_cart_clear_redirect_true(client, create_session_cart):
    with client.session_transaction() as sess:
        sess["cart"] = create_session_cart()

    response = client.post("/cart/clear", follow_redirects=True)

    assert response.status_code == 200
    assert b"Cart Successfully Emptied" in response.data


    with client.session_transaction() as sess:
        assert sess["cart"] == {}


def test_public_cart_clear_redirect_false(client, create_session_cart):
    with client.session_transaction() as sess:
        sess["cart"] = create_session_cart()

    response = client.post("/cart/clear", follow_redirects=False)

    assert response.status_code == 302


    with client.session_transaction() as sess:
        assert "cart" not in sess

