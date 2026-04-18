from flask_sqlalchemy import SQLAlchemy
from sqlalchemy.orm import DeclarativeBase
from flask_login import LoginManager
from flask_mail import Mail
from flask_migrate import Migrate
from flask_limiter import Limiter
from flask_limiter.util import get_remote_address


# Database
class Base(DeclarativeBase):
    pass

db = SQLAlchemy(model_class=Base)

# LoginManager
login_manager = LoginManager()

login_manager.login_view = "auth.login"
login_manager.login_message = "You must log in!"
login_manager.login_message_category = "info"
login_manager.session_protection = "strong"

@login_manager.user_loader
def load_user(user_id):
    from app.models import User
    return db.session.get(User, int(user_id))

# Mail
mail = Mail()

# Migrate
migrate = Migrate()

# Limiter
limiter = Limiter(
    key_func=get_remote_address,
    default_limits=[],
    storage_uri="memory://",
)