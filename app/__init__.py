import os
from flask import Flask
from google_auth_oauthlib.flow import Flow
from . import config # Import our new config file

# Initialize the OAuth flow object here
flow = Flow.from_client_secrets_file(
    config.client_secrets_path,
    scopes=config.SCOPES,
    redirect_uri='https://127.0.0.1:8080/callback'
)

def create_app():
    """Create and configure an instance of the Flask application."""
    app = Flask(__name__)
    app.secret_key = 'super-secret-key-for-dev'
    
    # Ensure the base user data directory exists
    if not os.path.exists(config.USER_DATA_DIR):
        os.makedirs(config.USER_DATA_DIR)

    # Register the routes from routes.py
    with app.app_context():
        from . import routes
        app.register_blueprint(routes.bp)

    return app