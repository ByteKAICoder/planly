import os
from flask import Flask

from app.database import init_db


def create_app(test_config=None):
    app = Flask(__name__)

    app.config.from_mapping(
        SECRET_KEY=os.environ.get("SECRET_KEY", "dev-key-change-me"),
        DATABASE=os.path.join(
            app.instance_path,
            "planly.sqlite"
        )
    )

    if test_config:
        app.config.update(test_config)

    os.makedirs(app.instance_path, exist_ok=True)

    init_db(app.config["DATABASE"])

    from app.routes import main
    app.register_blueprint(main)

    return app
