from pathlib import Path
from flask import Flask
from psytests_app.routes.chart_routes import chart_bp


def create_app() -> Flask:
    """Create and configure the Flask app."""
    base_dir = Path(__file__).resolve().parent.parent
    app = Flask(
        __name__,
        template_folder=str(base_dir / 'templates'),
        static_folder=str(base_dir / 'static'),
    )

    app.config['MAX_CONTENT_LENGTH'] = 2 * 1024 * 1024
    app.register_blueprint(chart_bp)
    return app

