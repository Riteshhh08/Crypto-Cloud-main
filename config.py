import os

from dotenv import load_dotenv


def env_flag(name, default=False):
    value = os.getenv(name)
    if value is None:
        return default

    return value.lower() in {"1", "true", "yes", "on"}


def env_int(name, default):
    value = os.getenv(name)
    if value is None:
        return default

    return int(value)


class Config:
    def __init__(self):
        load_dotenv()
        self.SECRET_KEY = os.getenv("SECRET_KEY", "change-me-in-production")
        self.APP_USERNAME = os.getenv("APP_USERNAME", "admin")
        self.APP_PASSWORD = os.getenv("APP_PASSWORD", "password123")
        self.EXTERNAL_SERVICE_BASE_URL = os.getenv(
            "EXTERNAL_SERVICE_BASE_URL",
            "http://kodekloud-login-2136256690.us-east-1.elb.amazonaws.com",
        )
        self.LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO")
        self.DEBUG = env_flag("FLASK_DEBUG", default=False)
        self.PORT = env_int("PORT", 5000)
        self.TESTING = False
        self.PRODUCT_IDS = tuple(str(product_id) for product_id in range(1, 7))
