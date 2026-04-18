from flask import Blueprint, render_template, redirect, url_for, flash
from app.extensions import db
from app.models import Product
from app.forms import CartForm

user_product_bp = Blueprint("user_product", __name__, url_prefix="/product")

@user_product_bp.route('/')
def products():
    products = db.session.execute(
        db.select(Product).filter_by(is_active=True)
    ).scalars().all()
    form = CartForm()
    return render_template("public/product/products.html", products=products, form=form)


@user_product_bp.route('/<name>/<slug>')
def product_detail(name, slug):
    product = db.session.execute(
        db.select(Product).filter_by(name=name, is_active=True)
    ).scalar_one_or_none()

    if not product:
        flash("This product is not available.", "danger")
        return redirect(url_for('user_product.products'))
    
    form = CartForm()
    return render_template("public/product/product_detail.html", product=product, form=form)