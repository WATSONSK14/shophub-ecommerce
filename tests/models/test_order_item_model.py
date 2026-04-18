import pytest
from sqlalchemy.exc import IntegrityError
from app.extensions import db
from app.models import OrderItem, Order, User, Product, Category


@pytest.fixture()
def create_order_item(app):
    def _create_order_item(**kwargs):
        user = User(
            username="username",
            password="password",
            email="email@gmail.com",
        )
        db.session.add(user)
        db.session.commit()

        order = Order(
            user_id=user.id,
            total_price=30000,
            order_status="pending"
        )
        db.session.add(order)
        db.session.commit()

        category = Category(
            name="test product",
            slug="test-product",
        )
        db.session.add(category)
        db.session.commit()

        product = Product(
            name="test product",
            slug="test-product",
            price=14000,
            category=category,
        )
        db.session.add(product)
        db.session.commit()

        order_item = OrderItem(
            order=kwargs.get("order", order),
            product_id=kwargs.get("product_id", product.id),
            product_name=kwargs.get("product_name", product.name),
            product_quantity=kwargs.get("product_quantity", 10),
            product_price=kwargs.get("product_price", product.price),
            total_price=kwargs.get("total_price", 30000)
        )
        db.session.add(order_item)
        db.session.commit()
        
        return order_item
    return _create_order_item



def test_create_order_item_success(create_order_item):
    order_item = create_order_item()
    saved_order_item = db.session.get(OrderItem, order_item.id)

    assert saved_order_item is not None
    assert saved_order_item.total_price == 30000
    assert saved_order_item.product_price == 14000
    assert saved_order_item.product_name == "test product"
    assert saved_order_item.product_quantity == 10


def test_order_item_order_id_is_required(create_order_item):
    with pytest.raises(IntegrityError):
        create_order_item(order=None)
    db.session.rollback()


def test_order_item_product_id_is_required(create_order_item):
    with pytest.raises(IntegrityError):
        create_order_item(product_id=None)
    db.session.rollback()


def test_order_item_product_name_cannot_be_null(create_order_item):
    with pytest.raises(IntegrityError):
        create_order_item(product_name=None)
    db.session.rollback()


def test_order_item_product_quantity_cannot_be_null(create_order_item):
    with pytest.raises(IntegrityError):
        create_order_item(product_quantity=None)
    db.session.rollback()


def test_order_item_product_price_cannot_be_null(create_order_item):
    with pytest.raises(IntegrityError):
        create_order_item(product_price=None)
    db.session.rollback()



def test_order_item_total_price_cannot_be_null(create_order_item):
    with pytest.raises(IntegrityError):
        create_order_item(total_price=None)
    db.session.rollback()


def test_order_item_belongs_to_order(create_order_item):
    order_item = create_order_item()
    saved_order_item = db.session.get(OrderItem, order_item.id)

    assert saved_order_item.order is not None


