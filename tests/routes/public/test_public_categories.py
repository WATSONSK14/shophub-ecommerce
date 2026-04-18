import pytest
from app.extensions import db
from app.models import Category
from flask import url_for


@pytest.fixture()
def create_category(app):
    def _create_category(**kwargs):
        category = Category(
            name=kwargs.get("name","elektronik ürün"),
            slug=kwargs.get("slug","elektronik-ürün"),
            description=kwargs.get("description","elektronik ürün"),
            image_url=kwargs.get("image_url", "https://denemeimage.com")
        )
        db.session.add(category)
        db.session.commit()

        return category
    return _create_category


def test_public_categories_redirect(client):
    response = client.get('/category/', follow_redirects=True)

    assert response.status_code == 200
    assert b"Category available" in response.data


def test_categories_category_detail_success(client, create_category):
    create_category()

    response = client.get('/category/elektronik ürün/elektronik-ürün', follow_redirects=True)

    assert response.status_code == 200
    assert b"elektronik" in response.data


def test_categories_not_category(client):

    response = client.get('/category/elektronik ürün/elektronik-ürün', follow_redirects=True)
    res = client.get('/category/elektronik ürün/elektronik-ürün', follow_redirects=False)

    assert response.status_code == 200
    assert b"Such a category does not exist." in response.data
    assert res.status_code == 302
    assert res.headers["Location"].endswith(url_for('user_category.categories'))