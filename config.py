import os

class BaseConfig:
    SECRET_KEY = os.getenv("SECRET_KEY", "dev-change-me")

    DEBUG = False
    TESTING = False

class DevelopmentConfig(BaseConfig):
    DEBUG = True

class TestingConfig(BaseConfig):
    TESTING = True

class ProductionConfig(BaseConfig):
    pass

def get_config(env: str | None):
    env = (env or "").lower()
    if env in ("prod", "production"):
        return ProductionConfig
    if env in ("test", "testing"):
        return TestingConfig
    return DevelopmentConfig
