import pytest
from sqlalchemy.exc import IntegrityError
from app.extensions import db
from app.models import Product, Category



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


def test_create_product_success(create_product):
    product = create_product()
    saved_product = db.session.get(Product, product.id)

    assert saved_product is not None
    assert saved_product.name == "kablolu kulaklık"
    assert saved_product.slug == "kablolu-kulaklık"
    assert saved_product.price == 14000


def test_product_default_values(create_product):
    product = create_product()
    saved_product = db.session.get(Product, product.id)

    assert saved_product.stock == 0
    assert saved_product.is_active is True


def test_product_slug_must_be_unique(create_product):
    create_product(slug="benzersiz-slug-1")
    with pytest.raises(IntegrityError):
        create_product(slug="benzersiz-slug-1", name="farklı isim")
    db.session.rollback()


def test_product_name_cannot_be_null(create_product):
    with pytest.raises(IntegrityError):
        create_product(name=None)
    db.session.rollback()


def test_product_slug_cannot_be_null(create_product):
    with pytest.raises(IntegrityError):
        create_product(slug=None)
    db.session.rollback()


def test_product_price_cannot_be_null(create_product):
    with pytest.raises(IntegrityError):
        create_product(price=None)
    db.session.rollback()


def test_product_category_is_required(create_product):
    with pytest.raises(IntegrityError):
        create_product(category=None)
    db.session.rollback()


def test_product_description_can_be_none(create_product):
    product = create_product(description=None)
    saved_product = db.session.get(Product, product.id)

    assert saved_product.description is None


def test_product_image_url_can_be_none(create_product):
    product = create_product(image_url=None)
    saved_product = db.session.get(Product, product.id)

    assert saved_product.image_url is None


def test_product_belongs_to_category(create_product):
    product = create_product()
    saved_product = db.session.get(Product, product.id)

    assert saved_product.category is not None
        

def test_product_created_at_is_auto_set(create_product):
    product = create_product()
    saved_product = db.session.get(Product, product.id)

    assert saved_product.created_at is not None
