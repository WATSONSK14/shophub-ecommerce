import pytest
from app.extensions import db
from app.models import Product, Category
from flask import url_for

@pytest.fixture()
def create_product(app):
    def _create_product(**kwargs):

        category = Category(
            name="elektronik",
            slug="elektronik"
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



def test_public_products_redirect(client):
    response = client.get("/product/", follow_redirects=True)

    assert response.status_code == 200


def test_public_products_product_detail_success(client, create_product):
    create_product()

    response = client.get("/product/kablolu kulaklık/kablolu-kulaklık", follow_redirects=True)

    assert response.status_code == 200
    assert b"kablolu" in response.data


def test_public_products_not_product(client):
    response = client.get("/product/kablolu kulaklık/kablolu-kulaklık", follow_redirects=False)

    assert response.status_code == 302
    assert response.headers["Location"].endswith(url_for('user_product.products'))