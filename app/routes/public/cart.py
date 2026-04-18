from flask import Blueprint, session, redirect, url_for, flash, request, render_template
from app.forms import CartForm
from app.extensions import db
from app.models import Product


cart_bp = Blueprint("cart", __name__, url_prefix="/cart")



@cart_bp.route('/')
def cart():
    form = CartForm()

    cart = session.setdefault("cart", {})
    if not cart:
        return render_template("public/cart/cart.html", items=[])
    
    product_ids = cart.keys()

    products = db.session.execute(db.select(Product).filter(Product.id.in_(product_ids))).scalars().all()

    items = []
    total_price = 0

    for product in products:
        quantity = cart[str(product.id)]
        item_total = product.price * quantity
        total_price += item_total

        items.append({
            "product":product,
            "quantity":quantity,
            "item_total":item_total
        })

    return render_template("public/cart/cart.html", items=items, total_price=total_price, form=form)


@cart_bp.route('/add/<int:id>', methods=["POST"])
def add_to_cart(id):

    form = CartForm()
    if form.validate_on_submit():
        product = db.session.execute(db.select(Product).filter_by(id=id)).scalar_one_or_none()

        if not product:
            flash("Such a product does not exist.")
            return redirect(url_for("user_product.products"))
        
        product_id = str(product.id)

        cart = session.setdefault("cart", {})

        if product.stock < 1:
            flash("Out of Stock", "danger")
            return redirect(url_for('user_product.products'))
        
        current_qty = cart.get(product_id, 0)

        if current_qty + 1 > product.stock:
            flash(f"Only {product.stock} units available.", "warning")
            return redirect(request.referrer or url_for("cart.cart"))

        cart[product_id] = cart.get(product_id, 0) + 1


        session["cart"] = cart
        session.modified = True

        flash("Product added to cart.", "success")
    return redirect(request.referrer or url_for("main.home"))




@cart_bp.route('/remove/<int:id>', methods=["POST"])
def remove_from_cart(id):
    form = CartForm()

    if form.validate_on_submit():
        product_id = str(id)

        cart = session.setdefault("cart", {})

        if product_id not in cart:
            flash("Product not found in cart.", "warning")
            return redirect(request.referrer or url_for('cart.cart'))

        cart.pop(product_id, None)
        
        session["cart"] = cart
        session.modified = True

        flash("Product removed from cart.", "success")

    return redirect(request.referrer or url_for('cart.cart'))



@cart_bp.route('/update/<int:id>', methods=["POST"])
def update_qty(id):
    form = CartForm()

    if form.validate_on_submit():
        action = request.form.get("action")
        product = db.session.execute(db.select(Product).filter_by(id=id)).scalar_one_or_none()

        if not product:
            flash("Such a product does not exist.", "danger")
            return redirect(url_for('cart.cart'))

        product_id = str(product.id)
        cart = session.setdefault("cart", {})

        if product_id not in cart:
            flash("Product not found in cart.", "warning")
            return redirect(request.referrer or url_for('cart.cart'))

        current_qty = cart.get(product_id, 0)

        if action == "increase":
            if current_qty +1 > product.stock:
                flash(f"Only {product.stock} units available.", "warning")
                return redirect(request.referrer or url_for("cart.cart"))
            else:
                cart[product_id] = cart.get(product_id, 0) + 1
        
        elif action == "decrease":
            if current_qty <= 1:
                flash("The number of products cannot be reduced any further.", "danger")
                return redirect(request.referrer or url_for("cart.cart"))
            else:
                cart[product_id] = cart.get(product_id, 0) - 1


        session["cart"] = cart
        session.modified = True

    return redirect(request.referrer or url_for('cart.cart'))   



@cart_bp.route('/clear', methods=["POST"])
def clear_cart():
    form = CartForm()

    if form.validate_on_submit():
        session.pop("cart", None)

        flash("Cart Successfully Emptied", "success")
        
    return redirect(request.referrer or url_for('cart.cart'))