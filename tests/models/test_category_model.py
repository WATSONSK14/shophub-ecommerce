import pytest
from app.extensions import db
from app.models import Category
from sqlalchemy.exc import IntegrityError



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




def test_create_category_success(create_category):
    category = create_category()
    saved_category = db.session.get(Category, category.id)

    assert saved_category is not None
    assert saved_category.name == "elektronik ürün"
    assert saved_category.slug == "elektronik-ürün"
    assert saved_category.description == "elektronik ürün"
    assert saved_category.image_url == "https://denemeimage.com"


def test_category_name_cannot_be_null(create_category):
    with pytest.raises(IntegrityError):
            create_category(name=None)
    db.session.rollback()


def test_category_name_must_be_unique(create_category):
    create_category(name="apple3")

    with pytest.raises(IntegrityError):
        create_category(name="apple3")
    db.session.rollback()


def test_category_slug_cannot_be_null(create_category):
    with pytest.raises(IntegrityError):
            create_category(slug=None)
    db.session.rollback()


def test_category_slug_must_be_unique(create_category):
    create_category(slug="apple-3")

    with pytest.raises(IntegrityError):
        create_category(slug="apple-3")
    db.session.rollback()


def test_category_has_related_products(create_category):
    category = create_category()
    saved_category = db.session.get(Category, category.id)

    assert saved_category.products == []


def test_category_description_can_be_none(create_category):
    category = create_category(description=None)
    saved_category = db.session.get(Category, category.id)

    assert saved_category.description == None


def test_category_image_url_can_be_none(create_category):
    category = create_category(image_url=None)
    saved_category = db.session.get(Category, category.id)

    assert saved_category.image_url == None