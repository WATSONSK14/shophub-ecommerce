from flask import Blueprint, request, current_app
from app.models import Order, Product
from app.extensions import db
import stripe
import os

webhook_bp = Blueprint("webhook", __name__, url_prefix="/webhook")

@webhook_bp.route("/stripe", methods=["POST"])
def stripe_webhook():
    endpoint_secret = os.getenv("STRIPE_WEBHOOK_SECRET")
    
    if not endpoint_secret:
        current_app.logger.error("Stripe Webhook: STRIPE_WEBHOOK_SECRET environment variable is MISSING!")
        return "Webhook secret missing", 500

    payload = request.data
    sig_header = request.headers.get("Stripe-Signature")

    try:
        event = stripe.Webhook.construct_event(payload, sig_header, endpoint_secret)
    except ValueError:
        current_app.logger.error("Stripe Webhook: Invalid payload")
        return "Invalid payload", 400
    except stripe.error.SignatureVerificationError as e:
        current_app.logger.error(f"Stripe Webhook: Invalid signature - {str(e)}")
        return "Invalid signature", 400

    session_obj = event["data"]["object"]

    order_id = session_obj["metadata"].get("order_id")
    if not order_id:
        return "", 200

    order = db.session.get(Order, int(order_id))

    if event["type"] == "checkout.session.completed":
        if order and order.order_status != "paid":
            order.order_status = "paid"
            for item in order.order_items:
                product = db.session.get(Product, item.product_id)
                if product:
                    product.stock -= item.product_quantity
            db.session.commit()
            current_app.logger.info(f"Stripe Webhook: Stock reduced and order marked paid: Order {order.id}")

    elif event["type"] in ["checkout.session.expired", "payment_intent.payment_failed"]:
        if order and order.order_status != "paid":
            order.order_status = "failed"
            db.session.commit()
            current_app.logger.warning(f"Stripe Webhook: Order marked as failed: Order {order.id} (Event: {event['type']})")

    return "", 200