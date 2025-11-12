import os
import json
from flask import Flask, request, redirect, session, url_for, render_template_string
from google_auth_oauthlib.flow import Flow
import google.auth.transport.requests
from google.oauth2 import id_token
from datetime import datetime
import re  # Import re for basic sanitization, though we'll use 'sub'

app = Flask(__name__)
# This secret key is used to sign the session cookie.
app.secret_key = 'super-secret-key-for-dev' 

# --- Local User Data Storage ---
# Define the base directory to store user data
USER_DATA_DIR = "user_data"
if not os.path.exists(USER_DATA_DIR):
    os.makedirs(USER_DATA_DIR)
# --- End of Local User Data Storage ---

# --- OAuth 2.0 Setup ---
CLIENT_SECRETS_FILE = "client_secret.json"
if not os.path.exists(CLIENT_SECRETS_FILE):
    raise FileNotFoundError(
        f"'{CLIENT_SECRETS_FILE}' not found. Please create and place it in the project root."
    )

# Define the scopes required for the application.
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
    # *** FIX: Check for 'user_id' as well to match the profile route's logic ***
    if 'user_id' in session and 'credentials' in session:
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

    # --- NEW: Get User ID and create folder ---
    try:
        # Decode the ID token to get user info.
        id_info = id_token.verify_oauth2_token(
            id_token=credentials.id_token,
            request=google.auth.transport.requests.Request(),
            audience=credentials.client_id
        )
        
        # Use 'sub' (subject) as the unique, stable, folder-safe user ID
        user_id = id_info.get('sub')
        if not user_id:
            return "Could not retrieve unique user ID from token.", 400
            
        # Store the unique user ID and name in the session
        session['user_id'] = user_id
        session['user_name'] = id_info.get('name', 'User')

        # Create the user's data directory if it doesn't exist
        user_dir = os.path.join(USER_DATA_DIR, user_id)
        if not os.path.exists(user_dir):
            os.makedirs(user_dir)

    except ValueError as e:
        # The token is invalid.
        return f"Invalid token: {e}", 401
    # --- END NEW ---

    
    # Store the credentials in the session.
    # We store the full credentials dict for potential future use (like refresh)
    session['credentials'] = {
        'token': credentials.token,
        'refresh_token': credentials.refresh_token,
        'token_uri': credentials.token_uri,
        'client_id': credentials.client_id,
        'client_secret': credentials.client_secret,
        'scopes': credentials.scopes,
        'id_token': credentials.id_token
    }
    
    return redirect(url_for('profile'))

@app.route("/profile", methods=['GET', 'POST'])
def profile():
    """A protected route that displays user information and handles file I/O."""
    # Check if user is logged in
    if 'user_id' not in session or 'credentials' not in session:
        return redirect(url_for('index'))

    user_id = session['user_id']
    user_name = session.get('user_name', 'User')
    user_dir = os.path.join(USER_DATA_DIR, user_id)

    # Ensure user's directory still exists (it should, but good to check)
    if not os.path.exists(user_dir):
        os.makedirs(user_dir)

    # --- Handle POST request (saving a new file) ---
    if request.method == 'POST':
        content = request.form.get('content')
        if content:
            try:
                # Create a unique filename based on the current timestamp
                filename = f"{datetime.now().strftime('%Y-%m-%d_%H-%M-%S')}.txt"
                filepath = os.path.join(user_dir, filename)
                
                with open(filepath, 'w', encoding='utf-8') as f:
                    f.write(content)
                    
            except IOError as e:
                return f"Error writing file: {e}", 500
        
        # Redirect back to the profile page (GET request)
        return redirect(url_for('profile'))

    # --- Handle GET request (displaying page) ---
    user_files = []
    try:
        # List files in the user's directory
        filenames = os.listdir(user_dir)
        for filename in sorted(filenames, reverse=True): # Show newest first
            if filename.endswith(".txt"):
                filepath = os.path.join(user_dir, filename)
                try:
                    with open(filepath, 'r', encoding='utf-8') as f:
                        content = f.read()
                    user_files.append({'name': filename, 'content': content})
                except Exception:
                    # Skip files that can't be read
                    pass 
    except Exception as e:
        return f"Error reading user file directory: {e}", 500

    # --- Render Page using a simple HTML string ---
    # In a larger app, this would be a separate .html file
    html_template = """
    <!DOCTYPE html>
    <html lang="en">
    <head>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
        <title>User Profile</title>
        <style>
            body { font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, "Helvetica Neue", Arial, sans-serif; line-height: 1.6; background-color: #f4f7f6; color: #333; margin: 0; padding: 20px; }
            .container { max-width: 800px; margin: 0 auto; background: #fff; border-radius: 8px; box-shadow: 0 4px 12px rgba(0,0,0,0.05); }
            header { padding: 20px 30px; border-bottom: 1px solid #eee; display: flex; justify-content: space-between; align-items: center; }
            header h1 { margin: 0; color: #111; font-size: 24px; }
            header a { text-decoration: none; color: #007aff; font-weight: 500; }
            main { padding: 30px; }
            .form-section { margin-bottom: 30px; }
            textarea { width: 100%; min-height: 100px; padding: 12px; border: 1px solid #ccc; border-radius: 6px; font-size: 16px; box-sizing: border-box; }
            button { background-color: #007aff; color: white; border: none; padding: 12px 20px; border-radius: 6px; font-size: 16px; font-weight: 600; cursor: pointer; transition: background-color 0.2s; }
            button:hover { background-color: #0056b3; }
            .file-list h2 { border-bottom: 2px solid #eee; padding-bottom: 10px; }
            .file-item { background: #fafafa; border: 1px solid #e9e9e9; border-radius: 6px; margin-bottom: 15px; }
            .file-item h3 { font-size: 16px; margin: 0; padding: 12px 15px; border-bottom: 1px solid #e9e9e9; background: #fdfdfd; }
            .file-item pre { padding: 15px; margin: 0; white-space: pre-wrap; word-wrap: break-word; font-size: 14px; }
        </style>
    </head>
    <body>
        <div class="container">
            <header>
                <h1>Hello, {{ user_name }}!</h1>
                <a href="/logout">Logout</a>
            </header>
            <main>
                <div class="form-section">
                    <h2>Save a new note</h2>
                    <form action="/profile" method="POST">
                        <textarea name="content" placeholder="Enter your text here..."></textarea>
                        <br><br>
                        <button type="submit">Save Note</button>
                    </form>
                </div>
                
                <div class="file-list">
                    <h2>Your Saved Notes</h2>
                    {% if files %}
                        {% for file in files %}
                        <div classM="file-item">
                            <h3>{{ file.name }}</h3>
                            <pre>{{ file.content }}</pre>
                        </div>
                        {% endfor %}
                    {% else %}
                        <p>You haven't saved any notes yet.</p>
                    {% endif %}
                </div>
            </main>
        </div>
    </body>
    </html>
    """
    
    return render_template_string(html_template, user_name=user_name, files=user_files)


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
