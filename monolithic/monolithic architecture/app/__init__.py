"""Flask application factory"""
from flask import Flask
from flask_wtf.csrf import CSRFProtect
from dotenv import load_dotenv
import os

# Load environment variables
load_dotenv()

csrf = CSRFProtect()


def create_app(config_name=None):
    """Application factory pattern"""
    if config_name is None:
        config_name = os.environ.get("FLASK_ENV", "development")

    from config import config

    app = Flask(__name__)
    app.config.from_object(config[config_name])

    # Initialize extensions
    csrf.init_app(app)

    # Database teardown
    @app.teardown_appcontext
    def close_db(error):
        from flask import g

        db = g.pop("db", None)
        if db is not None:
            db.close()

    # Register blueprints
    from app.routes import auth, main, cart, orders, admin

    app.register_blueprint(auth.auth_bp)
    app.register_blueprint(main.main_bp)
    app.register_blueprint(cart.cart_bp)
    app.register_blueprint(orders.orders_bp)
    app.register_blueprint(admin.admin_bp)

    # Initialize database
    with app.app_context():
        from app.models import init_db

        init_db(app.config["DATABASE"])

    return app
