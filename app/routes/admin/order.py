from flask import Blueprint, redirect, render_template, url_for, flash, request
from app.utils import admin_required
from app.extensions import db
from app.models import Order, User
from app.forms import CartForm

admin_order_bp = Blueprint("admin_order", __name__, url_prefix='/admin/order')



@admin_order_bp.route('/')
@admin_required
def orders():
    orders = db.session.execute(db.select(Order).order_by(Order.created_at.desc())).scalars().all()
    return render_template("admin/order/orders.html", orders=orders)


@admin_order_bp.route('/<int:order_id>')
@admin_required
def order_detail(order_id):
    form= CartForm()
    order = db.session.execute(db.select(Order).filter_by(id=order_id)).scalar_one_or_none()

    if not order:
        flash("Order not found.", "danger")
        return redirect(url_for('admin_order.orders'))
    
    user = db.session.execute(db.select(User).filter_by(id=order.user_id)).scalar_one_or_none()

    return render_template("admin/order/order_detail.html", order=order, user=user, form=form)

@admin_order_bp.route('/order-status/<int:order_id>', methods=['POST'])
@admin_required
def order_update(order_id):
    form = CartForm()
    order = db.session.execute(db.select(Order).filter_by(id=order_id)).scalar_one_or_none()
    action = request.form.get('action')
    valid_statuses = {"pending", "paid", "shipped", "delivered", "cancelled"}

    if not order:
        flash("Order not found.", "danger")
        return redirect(url_for('admin_order.orders'))

    if form.validate_on_submit():
        if action and action in valid_statuses:
            order.order_status = action
            db.session.commit()
            flash("Order status updated.", "success")
        else:
            flash("Invalid status value.", "danger")

    return redirect(url_for('admin_order.order_detail', order_id=order_id))