# pylint: disable=missing-module-docstring, missing-function-docstring, line-too-long, too-many-branches, too-many-return-statements, fixme
# pylint: disable=import-outside-toplevel
# TODO: move all env variable loads to oppvest/core/config.py

from pathlib import Path
import os
from dotenv import load_dotenv
from flask import Flask

if os.getenv("OPPVEST_LOAD_DOTENV", "1") != "0":
    load_dotenv(Path(__file__).resolve().parents[2] / ".env")


def create_app():
    app = Flask(__name__)

    from apps.site.routes import bp as main_bp
    app.register_blueprint(main_bp)

    return app
