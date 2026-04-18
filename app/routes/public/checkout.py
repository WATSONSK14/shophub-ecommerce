from flask import Blueprint, redirect, url_for, session, render_template, flash
from flask_login import login_required, current_user
from app.forms import CartForm
from app.models import Product, Order, OrderItem
from app.extensions import db


checkout_bp = Blueprint("checkout", __name__, url_prefix='/checkout')


@checkout_bp.route('/', methods=['GET'])
@login_required
def checkout_get():
    form = CartForm()
    cart = session.get("cart", {})

    if not cart:
        return redirect(url_for('cart.cart'))

    products_id = [int(p_id) for p_id in cart.keys()]
    products = db.session.execute(db.select(Product).filter(Product.id.in_(products_id))).scalars().all()

    if len(products) != len(products_id):
        flash("One or more items in your cart are unavailable. Please check your cart.", "danger")
        return redirect(url_for('cart.cart'))

    items = []
    total_price = 0

    for product in products:
        quantity = cart[str(product.id)]

        if quantity > product.stock:
            flash(f'"{product.name}" There is not enough stock available. Please update your cart.', "danger")
            return redirect(url_for('cart.cart'))

        item_total = quantity * product.price
        total_price += item_total

        items.append((product, quantity, item_total))

    return render_template("public/cart/checkout.html", items=items, total_price=total_price, form=form)
    
