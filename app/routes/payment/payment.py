from flask import Blueprint, redirect, url_for, session, flash, render_template, request, current_app
from flask_login import login_required, current_user
from app.models import Product, Order, OrderItem
from app.extensions import db
from app.forms import CartForm
import stripe

payment_bp = Blueprint("payment", __name__, url_prefix='/payment')


@payment_bp.route('/create-checkout-session', methods=['POST'])
@login_required
def create_checkout_session():
    form = CartForm()
    cart = session.get("cart", {})

    if not cart:
        flash("Cart not found.", "danger")
        return redirect(url_for('cart.cart'))

    product_ids = [int(p_id) for p_id in cart.keys()]

    if not form.validate_on_submit():
        return redirect(url_for('checkout.checkout_get'))

    try:
        use_lock = db.engine.dialect.name == "postgresql"
        stmt = db.select(Product).filter(Product.id.in_(product_ids))
        if use_lock:
            stmt = stmt.with_for_update()

        locked_products = db.session.execute(stmt).scalars().all()

        if len(locked_products) != len(product_ids):
            flash("Some products are no longer available.", "danger")
            return redirect(url_for("cart.cart"))

        items = []
        total_price = 0

        for product in locked_products:
            quantity = cart[str(product.id)]
            item_total = product.price * quantity
            total_price += item_total
            items.append((product, quantity, item_total))

        order = Order(
            user_id=current_user.id,
            total_price=total_price,
        )
        db.session.add(order)
        db.session.flush()

        for product, quantity, item_total in items:
            order_item = OrderItem(
                order_id=order.id,
                product_id=product.id,
                product_name=product.name,
                product_quantity=quantity,
                product_price=product.price,
                total_price=item_total,
            )
            db.session.add(order_item)

        db.session.commit()
        current_app.logger.info(f"Order created: {order.id} for user {current_user.username}")
        # session.pop("cart", None) # Buradan kaldırdık, başarı sayfasında silecek
    except Exception as e:
        db.session.rollback()
        current_app.logger.error(f"Order creation failed for user {current_user.username}: {str(e)}")
        flash(f"Something went wrong: {str(e)}", "danger")
        return redirect(url_for('cart.cart'))


    line_items = []

    for product, quantity, item_total in items:
        line_items.append({
            'price_data': {
                'currency': 'try',
                'product_data': {'name': product.name},
                'unit_amount': int(product.price * 100),
            },
            'quantity': quantity,
        })

    checkout_session = stripe.checkout.Session.create(
        payment_method_types=["card"],
        line_items=line_items,
        mode='payment',
        success_url=url_for('payment.order_success', order_id=order.id, _external=True) + "?session_id={CHECKOUT_SESSION_ID}",
        cancel_url=url_for('cart.cart', _external=True),
        metadata={"order_id": order.id},
    )

    return redirect(checkout_session.url, code=303)


@payment_bp.route('/success/<int:order_id>', methods=['GET'])
@login_required
def order_success(order_id):
    order = db.session.get(Order, order_id)
    if not order or order.user_id != current_user.id:
        return redirect(url_for('main.home'))

    session_id = request.args.get('session_id')
    if not session_id:
        flash("Payment session not found.", "danger")
        return redirect(url_for('cart.cart'))

    stripe_session = stripe.checkout.Session.retrieve(session_id)
    if stripe_session.payment_status == "paid":
        if order.order_status != "paid":
            for item in order.order_items:
                product = db.session.get(Product, item.product_id)
                if product:
                    product.stock -= item.product_quantity
            
            order.order_status = "paid"
            db.session.commit()
            current_app.logger.info(f"Stock reduced and order marked paid via Success page: Order {order.id}")
            
            # Ödeme başarılıysa artık sepeti temizleyebiliriz
            session.pop("cart", None)
            
        return render_template('public/cart/order_success.html', order=order)

    current_app.logger.warning(f"Order success page reached but payment status is {stripe_session.payment_status}: Order {order.id}")
    return redirect(url_for('cart.cart'))
