import os
from flask import Flask
from dotenv import load_dotenv
from config import get_config

load_dotenv()

def create_app():
    app = Flask(__name__)
    
    app_env = os.getenv("APP_ENV") or os.getenv("FLASK_ENV")
    app.config.from_object(get_config(app_env))

    from .routes import bp
    app.register_blueprint(bp)

    return app
