from flask import Blueprint, render_template, redirect, url_for
from app.extensions import db
from app.utils import admin_required
from app.models import Product, Order, User, Category

admin_dashboard_bp = Blueprint("admin_dashboard", __name__, url_prefix='/admin')


@admin_dashboard_bp.route('/')
@admin_required
def admin_index():
    return redirect(url_for('admin_dashboard.dashboard'))


@admin_dashboard_bp.route('/dashboard')
@admin_required
def dashboard():
    #Product Stats
    total_products   = db.session.execute(db.select(db.func.count(Product.id))).scalar()
    active_products  = db.session.execute(db.select(db.func.count(Product.id)).where(Product.is_active == True)).scalar()
    passive_products = db.session.execute(db.select(db.func.count(Product.id)).where(Product.is_active == False)).scalar()
    low_stocks       = db.session.execute(db.select(db.func.count(Product.id)).where(Product.stock <= 5)).scalar()

    #Order Stats
    total_orders   = db.session.execute(db.select(db.func.count(Order.id))).scalar()
    pending_orders = db.session.execute(db.select(db.func.count(Order.id)).where(Order.order_status == "pending")).scalar()
    total_revenue  = db.session.execute(
        db.select(db.func.sum(Order.total_price)).where(Order.order_status == "delivered")
    ).scalar() or 0
    recent_orders  = db.session.execute(db.select(Order).order_by(Order.created_at.desc()).limit(5)).scalars().all()

    #Overview
    total_users = db.session.execute(db.select(db.func.count(User.id))).scalar()
    total_categories = db.session.execute(db.select(db.func.count(Category.id))).scalar()

    context= {
        "total_products":total_products,
        "active_products":active_products,
        "passive_products":passive_products,
        "low_stocks":low_stocks,
        "total_orders":total_orders,
        "pending_orders":pending_orders,
        "total_revenue":total_revenue,
        "recent_orders":recent_orders,
        "total_users":total_users,
        "total_categories":total_categories,
    }

    return render_template("admin/dashboard.html", **context)