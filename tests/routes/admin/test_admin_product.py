import pytest
from app.extensions import db
from app.models import User, Category, Product
from werkzeug.security import generate_password_hash
from flask import url_for
from unittest.mock import patch
import io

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
def product_data(app):
    def _product_data():
        return {
            "name":"iphone",
            "description":"I phone234234234234",
            "price":30000,
            "stock":150,
            "image":(io.BytesIO(b'my fake image contents'), 'test.jpg'),
            "category_id":1
        }
    return _product_data

def test_admin_product_redirect(client, create_user, user_data):
    create_user()
    user = user_data()
    client.post("/login", data=user, follow_redirects=True)

    response = client.get("/admin/product/", follow_redirects=True)

    assert response.status_code == 200
    assert b"Admin Panel" in response.data


def test_admin_add_product_already_exists(client, create_user, user_data, create_product, product_data, create_category):
    create_user()
    create_product(name="iphone")
    data = product_data()
    create_category(name="new category", slug="new-category")
    user = user_data()
    client.post("/login", data=user, follow_redirects=True)


    response = client.post("/admin/product/add", data=data, content_type='multipart/form-data', follow_redirects=True)

    assert response.status_code == 200
    assert b"This product is already available" in response.data
    

def test_admin_add_product_success(client, create_user, user_data, create_product, product_data, create_category):
    create_user()
    create_product()
    data = product_data()
    create_category(name="new category", slug="new-category")
    user = user_data()
    client.post("/login", data=user, follow_redirects=True)


    response = client.post("/admin/product/add", data=data, content_type='multipart/form-data', follow_redirects=True)

    assert response.status_code == 200
    assert b"Product added successfully." in response.data


def test_admin_product_add_redirect(client, create_user, user_data):
    create_user()
    user = user_data()
    client.post("/login", data=user, follow_redirects=True)

    response = client.get("/admin/product/add", follow_redirects=True)

    assert response.status_code == 200
    assert b"ShopHub Admin Center" in response.data


def test_admin_product_update_not_product(client, create_user, user_data):
    create_user()
    user = user_data()
    client.post("/login", data=user, follow_redirects=True)

    response = client.get("/admin/product/update/3", follow_redirects=True)

    assert response.status_code == 200
    assert b"This product is not registered." in response.data


def test_admin_product_update_success(client, create_user, user_data, create_product, product_data, create_category):
    product = create_product()
    saved_product = db.session.get(Product, product.id)

    create_user()
    data = product_data()
    create_category(name="new category", slug="new-category")
    user = user_data()
    client.post("/login", data=user, follow_redirects=True)

    response = client.post("/admin/product/update/1", data=data, content_type="multipart/form-data", follow_redirects=True)

    assert response.status_code == 200
    assert b"Product updated successfully." in response.data
    assert saved_product.name == data["name"]



def test_admin_product_update_redirect(client, create_user, user_data, create_product, product_data):
    create_user()
    create_product()
    user = user_data()
    data=product_data()
    client.post("/login", data=user, follow_redirects=True)

    response = client.get("/admin/product/update/1", data=data, content_type="multipart/form-data", follow_redirects=True)

    assert response.status_code == 200
    assert b"Admin Panel" in response.data


def test_admin_product_delete_not_product(client, create_user, user_data):
    create_user()
    user = user_data()
    client.post("/login", data=user, follow_redirects=True)

    response = client.post("/admin/product/delete/3", follow_redirects=True)

    assert response.status_code == 200
    assert b"No such product found..." in response.data


def test_admin_product_delete_success(client, create_user, user_data, create_product):
    create_user()
    create_product()
    create_product(name="product2", slug="product-2")
    user = user_data()
    client.post("/login", data=user, follow_redirects=True)

    with patch("app.routes.admin.product.delete_image") as delete_img_mock:
        delete_img_mock.return_value = "test.jpg"

        response = client.post("/admin/product/delete/1",content_type="multipart/form-data", follow_redirects=True)
        delete_img_mock.assert_called_once()

        assert response.status_code == 200
        assert b"Product deleted successfully." in response.data

    res = client.post("/admin/product/delete/2", content_type="multipart/form-data", follow_redirects=False)
    assert res.status_code == 302
    assert res.headers["Location"].endswith(url_for('admin_product.products'))


def test_product_detail_not_product(client, create_user, user_data):
    create_user()
    user = user_data()
    client.post("/login", data=user, follow_redirects=True)

    response = client.get("/admin/product/detail/3", follow_redirects=True)

    assert response.status_code == 200
    assert b"No such product found..." in response.data

def test_product_detail_success(client, create_user, create_product, user_data):
    create_user()
    create_product()
    user = user_data()
    client.post("/login", data=user, follow_redirects=True)

    response = client.get("/admin/product/detail/1", follow_redirects=True)

    assert response.status_code == 200
    assert b"Admin Panel" in response.data


def test_product_is_active_toggle_not_product(client, create_user, user_data):
    create_user()
    user = user_data()
    client.post("/login", data=user, follow_redirects=True)

    response = client.post("/admin/product/toggle/1", follow_redirects=True)

    assert response.status_code == 200
    assert b"No such product found..." in response.data


def test_product_is_active_toggle(client, create_user, create_product, user_data):
    product = create_product()
    saved_product = db.session.get(Product, product.id)

    create_product(name="product2", slug="product-2")
    create_user()
    user = user_data()
    client.post("/login", data=user, follow_redirects=True)

    response = client.post("/admin/product/toggle/1", follow_redirects=True)
    res = client.post("/admin/product/toggle/2", follow_redirects=False)

    assert response.status_code == 200
    assert b"The product is now inactive" in response.data
    assert saved_product.is_active == False

    assert res.status_code == 302
    assert res.headers["Location"].endswith(url_for('admin_product.products'))
