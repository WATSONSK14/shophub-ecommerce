import pytest
from sqlalchemy.exc import IntegrityError
from app.extensions import db
from app.models import Order, User
from datetime import datetime


@pytest.fixture()
def create_order(app):
    def _create_order(**kwargs):
        user = User(
            username="test_username",
            password="test_password",
            email="test_password@gmail.com",
        )
        db.session.add(user)
        db.session.commit()

        order = Order(
            user_id=kwargs.get("user_id", user.id),
            total_price=kwargs.get("total_price", 30000),
            order_status=kwargs.get("order_status","pending"),
        )
        db.session.add(order)
        db.session.commit()

        return order
    return _create_order
        

def test_create_order_success(create_order):
    order = create_order()
    saved_order = db.session.get(Order, order.id)

    assert saved_order is not None
    assert saved_order.total_price == 30000
    assert saved_order.order_status == "pending"


def test_order_default_values(create_order):
    order = create_order()
    saved_order = db.session.get(Order, order.id)

    assert saved_order.order_status == "pending"


def test_order_user_id_is_required(create_order):
    with pytest.raises(IntegrityError):
        create_order(user_id=None)
    db.session.rollback()


def test_order_total_price_cannot_be_null(create_order):
    with pytest.raises(IntegrityError):
        create_order(total_price=None)
    db.session.rollback()


def test_order_created_at_is_auto_set(create_order):
    order = create_order()
    saved_order = db.session.get(Order, order.id)

    now = datetime.utcnow()
    delta = abs((now - saved_order.created_at).total_seconds())

    assert saved_order.created_at is not None
    assert isinstance(saved_order.created_at, datetime)
    assert delta < 5

def test_order_belongs_to_user(create_order):
    order = create_order()
    saved_order = db.session.get(Order, order.id)

    assert saved_order.user_id is not None


def test_order_can_have_order_items_relation(create_order):
    order = create_order()
    saved_order = db.session.get(Order, order.id)

    assert saved_order.order_items == []