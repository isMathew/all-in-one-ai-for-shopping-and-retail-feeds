import os
import json
# --- NEW: Import jsonify ---
from flask import Flask, request, redirect, session, url_for, render_template_string, jsonify
from google_auth_oauthlib.flow import Flow
import google.auth.transport.requests
from google.oauth2 import id_token
from datetime import datetime
import re

import merchant_center_service

app = Flask(__name__)
app.secret_key = 'super-secret-key-for-dev' 

USER_DATA_DIR = "user_data"
if not os.path.exists(USER_DATA_DIR):
    os.makedirs(USER_DATA_DIR)

CLIENT_SECRETS_FILE = "client_secret.json"
if not os.path.exists(CLIENT_SECRETS_FILE):
    raise FileNotFoundError(
        f"'{CLIENT_SECRETS_FILE}' not found. Please create and place it in the project root."
    )

SCOPES = [
    'openid',
    'https.www.googleapis.com/auth/userinfo.profile',
    'https.www.googleapis.com/auth/userinfo.email',
    'https.www.googleapis.com/auth/content'
]

flow = Flow.from_client_secrets_file(
    CLIENT_SECRETS_FILE,
    scopes=SCOPES,
    redirect_uri='https.127.0.0.1:8080/callback'
)

def is_logged_in():
    return 'user_id' in session and 'credentials' in session

# --- Page Templates ---

base_template_header = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{{ title }}</title>
    <style>
        body { font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, "Helvetica Neue", Arial, sans-serif; line-height: 1.6; background-color: #f4f7f6; color: #333; margin: 0; padding: 20px; }
        .container { max-width: 800px; margin: 0 auto; background: #fff; border-radius: 8px; box-shadow: 0 4px 12px rgba(0,0,0,0.05); }
        header { padding: 20px 30px; border-bottom: 1px solid #eee; display: flex; justify-content: space-between; align-items: center; }
        header h1 { margin: 0; color: #111; font-size: 24px; }
        header a { text-decoration: none; color: #007aff; font-weight: 500; }
        main { padding: 30px; }
        h2 { border-bottom: 2px solid #eee; padding-bottom: 10px; }
        .section { margin-bottom: 30px; }
        .item-list { background: #fafafa; border: 1px solid #e9e9e9; border-radius: 6px; }
        .item { padding: 12px 15px; border-bottom: 1px solid #e9e9e9; }
        .item:last-child { border-bottom: none; }
        .item h3 { font-size: 16px; margin: 0; }
        .item a { text-decoration: none; color: #007aff; font-weight: 500; }
        .item a:hover { text-decoration: underline; }
        .item pre, .item p { padding: 0; margin: 5px 0 0 0; white-space: pre-wrap; word-wrap: break-word; font-size: 14px; }
        .item code { font-family: monospace; background: #eee; padding: 2px 4px; border-radius: 4px; }
        .error { color: #d93025; background: #fbe9e7; border: 1px solid #d93025; padding: 15px; border-radius: 6px; }
        textarea { width: 100%; min-height: 100px; padding: 12px; border: 1px solid #ccc; border-radius: 6px; font-size: 16px; box-sizing: border-box; }
        button { background-color: #007aff; color: white; border: none; padding: 12px 20px; border-radius: 6px; font-size: 16px; font-weight: 600; cursor: pointer; transition: background-color 0.2s; }
        button:hover { background-color: #0056b3; }
        .breadcrumb { font-size: 14px; margin-bottom: 20px; }
        .breadcrumb a { color: #007aff; text-decoration: none; }
        .breadcrumb a:hover { text-decoration: underline; }

        /* --- NEW CSS for Product Dropdown --- */
        .product-title { 
            cursor: pointer; 
            color: #007aff; 
            font-weight: 500;
        }
        .product-title:hover { text-decoration: underline; }
        
        .product-details {
            display: none; /* Hidden by default */
            padding: 15px;
            background-color: #fff;
            border-top: 1px dashed #ddd;
            margin-top: 15px;
        }
        .product-details.visible {
            display: block; /* Shown by JavaScript */
        }
        .product-details img {
            max-width: 200px;
            height: auto;
            border-radius: 6px;
            float: left;
            margin-right: 15px;
            border: 1px solid #eee;
        }
        .product-details table {
            float: left;
            max-width: 60%;
            border-collapse: collapse;
            font-size: 14px;
        }
        .product-details th {
            text-align: left;
            padding: 4px 8px;
            font-weight: 600;
            vertical-align: top;
            color: #555;
        }
        .product-details td {
            text-align: left;
            padding: 4px 8px;
            vertical-align: top;
            word-break: break-all;
        }
        .product-details::after { /* Clearfix for the floats */
            content: "";
            display: table;
            clear: both;
        }
    </style>
</head>
<body>
    <div class="container">
"""

base_template_footer = """
        </main>
    </div>
</body>
</html>
"""

profile_template = base_template_header + """
    <header>
        <h1>Hello, {{ user_name }}!</h1>
        <a href="/logout">Logout</a>
    </header>
    <main>
        <div class="section">
            <h2>Your Merchant Center Accounts</h2>
            {% if mc_data.status == 'success' %}
                <div class="item-list">
                {% if mc_data.accounts %}
                    {% for account in mc_data.accounts %}
                    <div class="item">
                        <h3><a href="{{ url_for('view_account', account_id=account.id) }}">{{ account.name }}</a></h3>
                        <p>Click to view details | Account ID: <code>{{ account.id }}</code></p>
                    </div>
                    {% endfor %}
                {% else %}
                    <div class="item"><p>No Merchant Center accounts found.</p></div>
                {% endif %}
                </div>
            {% else %}
                <div class="error">
                    <strong>Error fetching accounts:</strong><br>
                    {{ mc_data.message }}
                </div>
            {% endif %}
        </div>

        <div class="section">
            <h2>Save a new note</h2>
            <form action="/profile" method="POST">
                <textarea name="content" placeholder="Enter your text here..."></textarea>
                <br><br>
                <button type="submit">Save Note</button>
            </form>
        </div>
        
        <div class="section">
            <h2>Your Saved Notes</h2>
            <div class="item-list">
            {% if files %}
                {% for file in files %}
                <div class="item">
                    <h3>{{ file.name }}</h3>
                    <pre>{{ file.content }}</pre>
                </div>
                {% endfor %}
            {% else %}
                <div class="item"><p>You haven't saved any notes yet.</p></div>
            {% endif %}
            </div>
        </div>
""" + base_template_footer


account_view_template = base_template_header + """
    <header>
        <h1>{{ title }}</h1>
        <a href="/logout">Logout</a>
    </header>
    <main>
        <div class="breadcrumb">
            <a href="{{ url_for('profile') }}">All Accounts</a> &gt; {{ title }}
        </div>
        
        {% if data.status == 'success' %}
            
            {% if data.type == 'subaccounts' %}
            <div class="section">
                <h2>Sub-accounts</h2>
                <div class="item-list">
                {% if data.data %}
                    {% for account in data.data %}
                    <div class="item">
                        <h3><a href="{{ url_for('view_account', account_id=account.id) }}">{{ account.name }}</a></h3>
                        <p>Account ID: <code>{{ account.id }}</code></p>
                    </div>
                    {% endfor %}
                {% else %}
                    <div class="item"><p>No sub-accounts found.</p></div>
                {% endif %}
                </div>
            </div>
            
            {% elif data.type == 'products' %}
            <div class="section">
                <h2>Products (First 100)</h2>
                <div class="item-list" id="product-list" data-account-id="{{ account_id }}">
                {% if data.data %}
                    {% for product in data.data %}
                    <div class="item">
                        <h3 class="product-title" 
                            onclick="toggleProductDetails('{{ product.id }}', 'details-{{ product.id }}')">
                            {{ product.title }}
                        </h3>
                        <p>Product ID: <code>{{ product.product_id }}</code> (Rest ID: <code>{{ product.id }}</code>)</p>
                        
                        <div class="product-details" id="details-{{ product.id }}">
                            </div>
                    </div>
                    {% endfor %}
                {% else %}
                    <div class="item"><p>No products found for this account.</p></div>
                {% endif %}
                </div>
            </div>
            {% endif %}

        {% else %}
            <div class="error">
                <strong>Error fetching account data:</strong><br>
                {{ data.message }}
            </div>
        {% endif %}

    <script>
    // Store the account ID in a global JS var from the data attribute
    const currentAccountId = document.getElementById('product-list') ? document.getElementById('product-list').dataset.accountId : null;

    async function toggleProductDetails(productId, targetId) {
        if (!currentAccountId) return; // Safety check
        
        const detailsDiv = document.getElementById(targetId);
        
        // --- 1. Toggle visibility ---
        if (detailsDiv.classList.contains('visible')) {
            detailsDiv.classList.remove('visible');
            detailsDiv.style.display = 'none'; // Use style for immediate effect
            return; // Close if already open
        }

        // --- 2. Show loading spinner ---
        detailsDiv.innerHTML = '<p>Loading details...</p>';
        detailsDiv.style.display = 'block';
        detailsDiv.classList.add('visible');

        try {
            // --- 3. Fetch data from our new API endpoint ---
            const response = await fetch(`/api/account/${currentAccountId}/product/${productId}`);
            if (!response.ok) {
                const errorData = await response.json();
                throw new Error(errorData.message || 'Failed to fetch product details.');
            }
            const data = await response.json();

            // --- 4. Build and render the HTML ---
            if (data.status === 'success') {
                let html = '';
                if (data.image_link) {
                    html += `<img src="${data.image_link}" alt="Product Image">`;
                }
                
                html += '<table>';
                if (data.metadata) {
                    for (const item of data.metadata) {
                        let value = item.value;
                        if (String(value).startsWith('http')) {
                            value = `<a href="${value}" target="_blank" rel="noopener">${value}</a>`;
                        }
                        html += `<tr><th>${item.key}</th><td>${value}</td></tr>`;
                    }
                }
                html += '</table>';
                
                detailsDiv.innerHTML = html;
            } else {
                throw new Error(data.message);
            }

        } catch (error) {
            detailsDiv.innerHTML = `<p style="color: red;">Error: ${error.message}</p>`;
        }
    }
    </script>
""" + base_template_footer


# --- Flask Routes ---

@app.route("/")
def index():
    if is_logged_in():
        return redirect(url_for('profile'))
    return '<a href="/login">Sign in with Google</a>'

# (No changes to /login)
@app.route("/login")
def login():
    authorization_url, state = flow.authorization_url(
        access_type='offline',
        include_granted_scopes='true',
        prompt='consent' 
    )
    session['state'] = state
    return redirect(authorization_url)

# (No changes to /callback)
@app.route("/callback")
def callback():
    if 'state' not in session or session['state'] != request.args.get('state'):
        return "State mismatch. Possible CSRF attack.", 400

    flow.fetch_token(authorization_response=request.url)
    credentials = flow.credentials

    try:
        id_info = id_token.verify_oauth2_token(
            id_token=credentials.id_token,
            request=google.auth.transport.requests.Request(),
            audience=credentials.client_id
        )
        
        user_id = id_info.get('sub')
        if not user_id:
            return "Could not retrieve unique user ID from token.", 400
            
        session['user_id'] = user_id
        session['user_name'] = id_info.get('name', 'User')

        user_dir = os.path.join(USER_DATA_DIR, user_id)
        if not os.path.exists(user_dir):
            os.makedirs(user_dir)

    except ValueError as e:
        return f"Invalid token: {e}", 401
    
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

# (No changes to /profile)
@app.route("/profile", methods=['GET', 'POST'])
def profile():
    """Main profile page: Shows MC accounts and file notes."""
    if not is_logged_in():
        return redirect(url_for('index'))

    user_id = session['user_id']
    user_name = session.get('user_name', 'User')
    user_dir = os.path.join(USER_DATA_DIR, user_id)

    if not os.path.exists(user_dir):
        os.makedirs(user_dir)

    # Handle POST for file saving
    if request.method == 'POST':
        content = request.form.get('content')
        if content:
            try:
                filename = f"{datetime.now().strftime('%Y-%m-%d_%H-%M-%S')}.txt"
                filepath = os.path.join(user_dir, filename)
                with open(filepath, 'w', encoding='utf-8') as f:
                    f.write(content)
            except IOError as e:
                return f"Error writing file: {e}", 500
        return redirect(url_for('profile'))

    # Handle GET
    
    # 1. Get local files
    user_files = []
    try:
        filenames = os.listdir(user_dir)
        for filename in sorted(filenames, reverse=True):
            if filename.endswith(".txt"):
                filepath = os.path.join(user_dir, filename)
                try:
                    with open(filepath, 'r', encoding='utf-8') as f:
                        content = f.read()
                    user_files.append({'name': filename, 'content': content})
                except Exception:
                    pass 
    except Exception as e:
        return f"Error reading user file directory: {e}", 500

    # 2. Get Merchant Center Accounts
    mc_data = merchant_center_service.get_merchant_accounts(session['credentials'])
    
    return render_template_string(
        profile_template, 
        title="Profile",
        user_name=user_name, 
        files=user_files, 
        mc_data=mc_data
    )

# (No changes to /account/<account_id>)
@app.route("/account/<account_id>")
def view_account(account_id):
    """
    "Smart" dispatch route.
    It calls the service to figure out what to display
    (products or sub-accounts) and renders the correct view.
    """
    if not is_logged_in():
        return redirect(url_for('index'))
    
    # Call the new "smart" service function
    view_data = merchant_center_service.get_account_view_data(
        session['credentials'], 
        account_id
    )
    
    title = view_data.get('account_name', 'Account Details')
    
    return render_template_string(
        account_view_template,
        title=title,
        data=view_data,
        account_id=account_id # Pass account_id for the JS
    )

# --- *** NEW API ROUTE *** ---
@app.route("/api/account/<account_id>/product/<product_id>")
def api_get_product_details(account_id, product_id):
    """API endpoint to get details for a single product."""
    if not is_logged_in():
        return jsonify({'status': 'error', 'message': 'Not authenticated'}), 401
    
    details_data = merchant_center_service.get_product_details(
        session['credentials'],
        account_id,
        product_id
    )
    
    if details_data['status'] == 'error':
        return jsonify(details_data), 500
    
    return jsonify(details_data)


# (No changes to /logout or __main__)
@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for('index'))

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 8080))
    print(f"Starting Flask server on https://127.0.0.1:{port}")
    app.run(debug=True, host="0.0.0.0", port=port, ssl_context='adhoc')