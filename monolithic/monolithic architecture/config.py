import os
from datetime import timedelta


class Config:
    """Base configuration"""

    SECRET_KEY = os.environ.get("SECRET_KEY", "dev-secret-key-change-in-production")
    WTF_CSRF_ENABLED = True
    TEMPLATES_AUTO_RELOAD = True
    PERMANENT_SESSION_LIFETIME = timedelta(days=30)
    DATABASE = os.environ.get("DATABASE", "food_ordering.db")


class DevelopmentConfig(Config):
    """Development configuration"""

    DEBUG = True
    FLASK_DEBUG = 1


class ProductionConfig(Config):
    """Production configuration"""

    DEBUG = False
    FLASK_DEBUG = 0


class TestingConfig(Config):
    """Testing configuration"""

    TESTING = True
    DEBUG = True
    WTF_CSRF_ENABLED = False
    DATABASE = ":memory:"


config = {
    "development": DevelopmentConfig,
    "production": ProductionConfig,
    "testing": TestingConfig,
    "default": DevelopmentConfig,
}
