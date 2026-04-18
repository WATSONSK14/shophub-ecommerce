from flask import Blueprint, redirect, render_template, url_for, flash
from app.extensions import db
from flask_login import login_required, current_user
from app.models import Order

user_profile_bp = Blueprint("user_profile", __name__, url_prefix='/profile')



@user_profile_bp.route('/')
@login_required
def profile():
    return render_template("public/user_profile/profile.html", user=current_user)



@user_profile_bp.route('/orders')
@login_required
def orders():
    orders = db.session.execute(
        db.select(Order)
        .where(Order.user_id == current_user.id)
        .where(Order.order_status != "pending")
        .order_by(Order.created_at.desc())
    ).scalars().all()

    return render_template("public/user_profile/orders.html", orders=orders)


@user_profile_bp.route('/orders/<int:order_id>')
@login_required
def order_detail(order_id):
    order = db.session.execute(
        db.select(Order).filter_by(id=order_id, user_id=current_user.id)
    ).scalar_one_or_none()

    if not order:
        flash("Order not found.", "danger")
        return redirect(url_for('user_profile.orders'))

    return render_template("public/user_profile/order_detail.html", order=order)