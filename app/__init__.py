from flask import Flask
from .db import init_db

def create_app():
    app = Flask(__name__)
    app.config['DATABASE'] = 'sportwallonia.db'
    app.config['SECRET_KEY'] = 'sportwallonia-secret-2026'

    # Initialize database
    with app.app_context():
        init_db(app)

    # Register routes
    from .routes import main
    app.register_blueprint(main)

    return app
