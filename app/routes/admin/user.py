from flask import Blueprint, render_template
from app.extensions import db
from app.models import User
from app.utils import admin_required

admin_user_bp = Blueprint("admin_user", __name__, url_prefix='/admin/users')

@admin_user_bp.route("/")
@admin_required
def users():
    users = db.session.execute(db.select(User).order_by(User.id.desc())).scalars().all()
    return render_template("admin/users.html", users=users)