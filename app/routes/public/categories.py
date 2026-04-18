from flask import Blueprint, render_template, redirect, url_for, flash
from app.extensions import db
from app.models import Category

user_category_bp = Blueprint("user_category", __name__, url_prefix="/category")


@user_category_bp.route('/')
def categories():
    categories =  db.session.execute(db.select(Category)).scalars().all()

    return render_template("public/category/categories.html", categories=categories)

@user_category_bp.route('/<name>/<slug>')
def category_detail(name, slug):
    category = db.session.execute(db.select(Category).filter_by(name=name)).scalar_one_or_none()

    if not category:
        flash("Such a category does not exist.", "danger")
        return redirect(url_for('user_category.categories'))

    return render_template("public/category/category_detail.html", category=category)