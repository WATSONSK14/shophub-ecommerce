import logging
from logging.handlers import RotatingFileHandler
from flask import Flask, flash, redirect, url_for, request
import os
import stripe
from config import DevelopmentConfig, ProductionConfig
from app.routes import (main_bp, auth_bp, admin_category_bp, admin_product_bp, admin_order_bp,
                        user_category_bp, user_product_bp, cart_bp, checkout_bp, user_profile_bp,
                        admin_dashboard_bp, admin_user_bp, payment_bp, webhook_bp)
from app.extensions import db, login_manager, mail, migrate, limiter

def create_app(config_overrides=None):
    app = Flask(__name__, instance_relative_config=True)
    stripe.api_key= os.getenv("STRIPE_SECRET_KEY")

    # Logging Configuration
    if not os.path.exists('logs'):
        os.mkdir('logs')
    
    file_handler = RotatingFileHandler('logs/app.log', maxBytes=10240, backupCount=10)
    file_handler.setFormatter(logging.Formatter(
        '%(asctime)s %(levelname)s: %(message)s [in %(pathname)s:%(lineno)d]'
    ))
    file_handler.setLevel(logging.INFO)
    app.logger.addHandler(file_handler)
    app.logger.setLevel(logging.INFO)
    app.logger.info('ShopHub Startup')

    os.makedirs(app.instance_path, exist_ok=True)
    env = os.getenv("FLASK_ENV", "development")

    if env == "development":
        app.config.from_object(DevelopmentConfig)
    else:
        app.config.from_object(ProductionConfig)

    if config_overrides:
        app.config.update(config_overrides)

    db.init_app(app)
    login_manager.init_app(app)
    mail.init_app(app)
    migrate.init_app(app, db)
    limiter.init_app(app)

    #Public Blueprint
    app.register_blueprint(main_bp)
    app.register_blueprint(user_category_bp)
    app.register_blueprint(user_product_bp)
    app.register_blueprint(user_profile_bp)

    #Auth Blueprint
    app.register_blueprint(auth_bp)

    #Admin Blueprint
    app.register_blueprint(admin_category_bp)
    app.register_blueprint(admin_product_bp)
    app.register_blueprint(admin_order_bp)
    app.register_blueprint(admin_dashboard_bp)
    app.register_blueprint(admin_user_bp)

    #Cart Blueprint
    app.register_blueprint(cart_bp)

    #Checkout Blueprint
    app.register_blueprint(checkout_bp)

    #Payment Blueprint
    app.register_blueprint(payment_bp)
    app.register_blueprint(webhook_bp)


    @app.errorhandler(429)
    def ratelimit_handler(e):
        flash(
            "⚠️ You have sent too many requests. Please wait a few minutes.",
            "warning"
        )
        return redirect(request.referrer or url_for("auth.login"))
    
    @app.errorhandler(Exception)
    def handle_exception(e):
        app.logger.exception(f"Unhandled Exception: {e}")
        return "Internal Server Error", 500

    return app
