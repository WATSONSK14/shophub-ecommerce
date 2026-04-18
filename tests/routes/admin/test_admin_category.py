import pytest
from app.extensions import db
from app.models import User, Category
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


@pytest.fixture
def create_category_data(app):
    def _create_category_data():
        return {
            "name":"elektronik ürün",
            "description":"elektrik elektronik",
            'image': (io.BytesIO(b'my fake image content'), 'test.jpg'),
        }
    return _create_category_data

@pytest.fixture()
def user_data():
    def _user_data():
        data = {
            "username": "testuser",
            "password": "123456",
        }
        return data
    return _user_data

def test_admin_categories_redirect(client, create_user, user_data):
    create_user()
    user = user_data()
    client.post("/login", data=user, follow_redirects=True)

    response = client.get("/admin/category/", follow_redirects=True)

    assert response.status_code == 200
    assert b"Admin Panel" in response.data


def test_admin_add_category_already_exists_category(client, create_category_data, create_category, create_user, user_data):
    create_user()
    create_category()
    data = create_category_data()
    user = user_data()
    client.post("/login", data=user, follow_redirects=True)

    response = client.post("/admin/category/add", data=data, follow_redirects=True)

    assert response.status_code == 200
    assert b"This category already exists!" in response.data

def test_admin_add_category_success(client, create_category_data, create_category, create_user, user_data):
    create_user()
    create_category(name="Game Equipment")
    data = create_category_data()
    user = user_data()
    client.post("/login", data=user, follow_redirects=True)

    response = client.post("/admin/category/add", data=data, follow_redirects=False)
    
    assert response.status_code == 302
    assert response.headers["Location"].endswith(url_for('admin_category.categories'))


def test_admin_add_category_redirect(client, create_user, user_data):
    create_user()
    user = user_data()
    client.post("/login", data=user, follow_redirects=True)

    response = client.get("/admin/category/add", follow_redirects=True)

    assert response.status_code == 200
    assert b"Add New Category" in response.data


def test_admin_delete_category_not_category(client, create_user, user_data):
    create_user()
    user = user_data()
    client.post("/login", data=user, follow_redirects=True)

    response = client.post("/admin/category/delete/3", follow_redirects=True)

    assert response.status_code == 200
    assert b"Such a category does not exist." in response.data


def test_admin_delete_category_success(client, create_category, create_user, user_data):
    create_user()
    create_category()
    user = user_data()
    client.post("/login", data=user, follow_redirects=True)

    response = client.post("/admin/category/delete/1", follow_redirects=True)
    res = client.post("/admin/category/delete/1", follow_redirects=False)

    assert response.status_code == 200
    assert b"Category Successfully Deleted" in response.data
    assert res.status_code == 302
    assert res.headers["Location"].endswith(url_for('admin_category.categories'))


def test_admin_update_category_not_category(client, create_user, user_data):
    create_user()
    user = user_data()
    client.post("/login", data=user, follow_redirects=True)

    response = client.post("/admin/category/update/3", follow_redirects=True)

    assert response.status_code == 200
    assert b"Such a category does not exist." in response.data


def test_admin_update_category_success(client, create_category_data, create_category, create_user, user_data):
    create_user()
    user = user_data()
    create_category()
    data = create_category_data()
    client.post("/login", data=user, follow_redirects=True)

    with patch("app.routes.admin.category.save_image") as save_img_mock:
        save_img_mock.return_value = "fake_image.jpg"

        response = client.post("/admin/category/update/1", data=data, content_type='multipart/form-data', follow_redirects=True)

        save_img_mock.assert_called_once()

        assert response.status_code == 200
        assert b"Category Updated" in response.data


def test_admin_update_category_redirect(client, create_user, user_data, create_category_data, create_category):
    create_user()
    user = user_data()
    create_category()
    data = create_category_data()
    client.post("/login", data=user, follow_redirects=True)

    response = client.get("/admin/category/update/1", data=data, follow_redirects=True)

    assert response.status_code == 200
    assert b"elektronik" in response.data


def test_admin_category_detail_not_category (client, create_user, user_data):
    create_user()
    user = user_data()
    client.post("/login", data=user, follow_redirects=True)

    response = client.get("/admin/category/3", follow_redirects=True)

    assert response.status_code == 200
    assert b"Such a category does not exist." in response.data


def test_admin_category_detail_success(client, create_user, user_data, create_category):
    create_user()
    create_category()
    user = user_data()
    client.post("/login", data=user, follow_redirects=True)

    response = client.get("/admin/category/1", follow_redirects=True)

    assert response.status_code == 200
    assert b"elektronik" in response.data