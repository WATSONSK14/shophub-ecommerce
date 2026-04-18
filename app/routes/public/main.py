from flask import Blueprint, render_template
from app.extensions import db
from app.models import Category, Product

main_bp = Blueprint("main", __name__)


@main_bp.route('/')
def home():
    categories = db.session.execute(
        db.select(Category).limit(6)
    ).scalars().all()

    products = db.session.execute(
        db.select(Product)
        .where(Product.is_active == True)
        .order_by(Product.id.desc())
        .limit(8)
    ).scalars().all()

    return render_template("public/home.html", categories=categories, products=products)


@main_bp.route('/about')
def about():
    return render_template("public/about.html")


@main_bp.route('/contact')
def contact():
    return render_template("public/contact.html")