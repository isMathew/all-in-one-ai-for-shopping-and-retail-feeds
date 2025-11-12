import os
import json
from flask import Flask, request, redirect, session, url_for
from google_auth_oauthlib.flow import Flow
import google.auth.transport.requests
from google.oauth2 import id_token

app = Flask(__name__)
# This secret key is used to sign the session cookie.
# In a production app, this should be a real, secret key.
app.secret_key = 'super-secret-key-for-dev' 

# --- OAuth 2.0 Setup ---
# Note: This is a simplified, non-production-ready setup.
# You must create your own client_secret.json from the Google Cloud Console.
# 1. Go to https://console.cloud.google.com/apis/credentials
# 2. Create an "OAuth 2.0 Client ID" for a "Web application".
# 3. Add a "Authorized redirect URI": https://127.0.0.1:8080/callback
# 4. Download the JSON and save it as 'client_secret.json' in the root of this project.

# Ensure the client_secret.json file is present.
CLIENT_SECRETS_FILE = "client_secret.json"
if not os.path.exists(CLIENT_SECRETS_FILE):
    raise FileNotFoundError(
        f"'{CLIENT_SECRETS_FILE}' not found. Please create and place it in the project root."
    )

# Define the scopes required for the application.
# The 'openid' and 'profile' scopes are required for "Sign in with Google".
SCOPES = [
    'openid',
    'https://www.googleapis.com/auth/userinfo.profile',
    'https://www.googleapis.com/auth/userinfo.email'
]

# Create the OAuth 2.0 flow from the client secrets file.
flow = Flow.from_client_secrets_file(
    CLIENT_SECRETS_FILE,
    scopes=SCOPES,
    redirect_uri='https://127.0.0.1:8080/callback'
)
# --- End of OAuth 2.0 Setup ---


@app.route("/")
def index():
    # If the user is already logged in, show their profile.
    if 'credentials' in session:
        return redirect(url_for('profile'))
    # Otherwise, show a login link.
    return '<a href="/login">Sign in with Google</a>'

@app.route("/login")
def login():
    """Redirects the user to Google's OAuth 2.0 server."""
    authorization_url, state = flow.authorization_url(
        access_type='offline',
        include_granted_scopes='true'
    )
    # Store the state so we can verify it in the callback.
    session['state'] = state
    return redirect(authorization_url)

@app.route("/callback")
def callback():
    """Handles the OAuth 2.0 callback from Google."""
    # Verify the state to protect against CSRF attacks.
    if 'state' not in session or session['state'] != request.args.get('state'):
        return "State mismatch. Possible CSRF attack.", 400

    # Exchange the authorization code for credentials.
    # Note: Using request.url is fine, but it's often cleaner to pass the full
    # authorization_response URL explicitly.
    flow.fetch_token(authorization_response=request.url)
    
    credentials = flow.credentials
    
    # Store the credentials in the session.
    # In a real app, you would store the refresh_token securely in a database.
    session['credentials'] = {
        'token': credentials.token,
        'refresh_token': credentials.refresh_token,
        'token_uri': credentials.token_uri,
        'client_id': credentials.client_id,
        'client_secret': credentials.client_secret,
        'scopes': credentials.scopes,
        'id_token': credentials.id_token  # *** FIX 1: Store the ID token ***
    }
    
    return redirect(url_for('profile'))

@app.route("/profile")
def profile():
    """A protected route that displays user information."""
    if 'credentials' not in session:
        return redirect(url_for('index'))

    # Get the credentials from the session.
    credentials = session['credentials']
    
    try:
        # Decode the ID token to get user info.
        id_info = id_token.verify_oauth2_token(
            # *** FIX 2: Use the 'id_token' from the session, not the 'token' (access token) ***
            id_token=credentials['id_token'],
            request=google.auth.transport.requests.Request(),
            audience=credentials['client_id']
        )
        
        user_name = id_info.get('name')
        user_email = id_info.get('email')

        return f'<h1>Hello, {user_name}!</h1><p>Email: {user_email}</p><a href="/logout">Logout</a>'

    except ValueError as e:
        # The token is invalid (e.g., expired).
        # You might want to clear the session and redirect to login.
        return f"Invalid or expired token: {e}. <a href='/logout'>Please log in again.</a>", 401
    except KeyError:
        # This could happen if 'id_token' isn't in the session for some reason.
        return "Error: ID token not found in session. <a href='/logout'>Please log in again.</a>", 400


@app.route("/logout")
def logout():
    """Clears the session and logs the user out."""
    session.clear()
    return redirect(url_for('index'))


if __name__ == "__main__":
    # Using os.environ.get to be friendly to containerized environments
    port = int(os.environ.get("PORT", 8080))
    
    # Note: SSL context is required for OAuth testing locally.
    # For production, you'd use a real WSGI server like Gunicorn behind a proxy (e.g., Nginx) handling HTTPS.
    print(f"Starting Flask server on https://127.0.0.1:{port}")
    app.run(debug=True, host="0.0.0.0", port=port, ssl_context='adhoc')