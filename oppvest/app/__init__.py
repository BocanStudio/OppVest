# pylint: disable=missing-module-docstring, missing-function-docstring, line-too-long, too-many-branches, too-many-return-statements, fixme

import os
import logging
from flask import Flask
from dotenv import load_dotenv
from config import get_config

from .routes import bp

load_dotenv()


def create_app():
    app = Flask(__name__)
    app_env = os.getenv("APP_ENV") or os.getenv("FLASK_ENV")
    app.config.from_object(get_config(app_env))

    app.register_blueprint(bp)

    logging.basicConfig(
        level=logging.DEBUG,
        format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    )

    return app
