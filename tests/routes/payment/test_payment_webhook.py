import pytest
import stripe
from unittest.mock import patch
from app.extensions import db
from app.models import User, Order, OrderItem, Product, Category
from werkzeug.security import generate_password_hash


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


def test_payment_webhook_invalid_payload(client):
    headers = {"Stripe-Signature": "test-signature"}

    with patch("app.routes.payment.webhook.stripe.Webhook.construct_event") as mock_construct:
        mock_construct.side_effect = ValueError("Invalid payload")

        response = client.post("/webhook/stripe",data=b"",headers=headers,content_type="application/json")

    assert response.status_code == 400
    assert response.data.decode() == "Invalid payload"


def test_payment_webhook_invalid_signature(client):
    headers = {"Stripe-Signature": "bad-signature"}

    with patch("app.routes.payment.webhook.stripe.Webhook.construct_event") as mock_construct:
        mock_construct.side_effect = stripe.error.SignatureVerificationError(
            "Invalid signature",
            sig_header="bad-signature"
        )

        response = client.post("/webhook/stripe",data=b'{"id":"evt_test"}', headers=headers, content_type="application/json")

    assert response.status_code == 400
    assert response.data.decode() == "Invalid signature"


def test_payment_webhook_not_order(client):
    headers = {"Stripe-Signature": "dummy-signature"}
    payload = b'{}'

    with patch("app.routes.payment.webhook.stripe.Webhook.construct_event") as mock_construct:
        mock_construct.return_value = {
            "id": "evt_test_id",
            "type": "checkout.session.completed",
            "data": {
                "object": {
                    "id": "cs_test_id",
                    "metadata": {}
                }
            }
        }
        
        response = client.post("/webhook/stripe", data=payload, headers=headers, content_type="application/json")

        mock_construct.assert_called_once()
        assert response.status_code == 200
        assert response.get_data(as_text=True).strip() == ""


def test_payment_webhook_event_type_completed(client, create_order_item):
    order_item = create_order_item()
    headers = {"Stripe-Signature": "dummy-signature"}
    payload = b'{}'

    with patch("app.routes.payment.webhook.stripe.Webhook.construct_event") as mock_construct:
        mock_construct.return_value = {
            "id": "evt_test_id",
            "type": "checkout.session.completed",
            "data": {
                "object": {
                    "id": "cs_test_id",
                    "metadata": {"order_id": "1"}
                }
            }
        }
        
        response = client.post("/webhook/stripe", data=payload, headers=headers, content_type="application/json")
        mock_construct.assert_called_once()

        saved_order_item = db.session.get(OrderItem, order_item.id)

        assert response.status_code == 200
        assert saved_order_item.order.order_status == "paid"



def test_payment_webhook_event_type_expired(client, create_order_item):
    order_item = create_order_item()
    headers = {"Stripe-Signature": "dummy-signature"}
    payload = b'{}'

    with patch("app.routes.payment.webhook.stripe.Webhook.construct_event") as mock_construct:
        mock_construct.return_value = {
            "id": "evt_test_id",
            "type": "checkout.session.expired",
            "data": {
                "object": {
                    "id": "cs_test_id",
                    "metadata": {"order_id": "1"}
                }
            }
        }
        
        response = client.post("/webhook/stripe", data=payload, headers=headers, content_type="application/json")
        mock_construct.assert_called_once()

        saved_order_item = db.session.get(OrderItem, order_item.id)

        assert response.status_code == 200
        assert saved_order_item.order.order_status == "failed"