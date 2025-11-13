import os
import json
import csv
import io
import re
# --- UPDATED Imports ---
from flask import (
    Flask, request, redirect, session, url_for, 
    render_template_string, jsonify, send_from_directory
)
from google_auth_oauthlib.flow import Flow
import google.auth.transport.requests
from google.oauth2 import id_token
from datetime import datetime

# Import our microservices
import merchant_center_service
import gemini_service

app = Flask(__name__)
app.secret_key = 'super-secret-key-for-dev' 

# --- *** FIX 1: Define the absolute project root *** ---
# app.root_path is the 'app' folder. Go one level up to the project root.
PROJECT_ROOT = os.path.abspath(os.path.join(app.root_path, '..'))

# --- Constants for local data storage ---
# --- *** FIX 2: Use the absolute path for all file storage *** ---
USER_DATA_DIR = os.path.join(PROJECT_ROOT, "user_data")
BASKET_FILE = "basket.json" 
SUPPLEMENTAL_FEEDS_DIR = "supplemental_feeds" 

if not os.path.exists(USER_DATA_DIR):
    os.makedirs(USER_DATA_DIR)

# --- OAuth 2.0 Setup ---
CLIENT_SECRETS_FILE = "client_secret.json"
# --- *** FIX: Use PROJECT_ROOT to find config files *** ---
client_secrets_path = os.path.join(PROJECT_ROOT, CLIENT_SECRETS_FILE)
if not os.path.exists(client_secrets_path):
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
    client_secrets_path, # Use the absolute path
    scopes=SCOPES,
    redirect_uri='https.127.0.0.1:8080/callback'
)

# --- Helper Functions ---

def is_logged_in():
    """Checks if the user is authenticated."""
    return 'user_id' in session and 'credentials' in session

def get_user_dir():
    """Gets the current user's data directory path."""
    if is_logged_in():
        user_dir = os.path.join(USER_DATA_DIR, session['user_id'])
        if not os.path.exists(user_dir): # Ensure it exists
             os.makedirs(user_dir)
        return user_dir
    return None

def get_feeds_dir():
    """Gets the user's supplemental feeds directory, creating it if needed."""
    user_dir = get_user_dir()
    if not user_dir:
        return None
    feeds_dir = os.path.join(user_dir, SUPPLEMENTAL_FEEDS_DIR)
    if not os.path.exists(feeds_dir):
        os.makedirs(feeds_dir)
    return feeds_dir

def read_basket():
    """Reads the user's basket from their basket.json file."""
    user_dir = get_user_dir()
    if not user_dir:
        return {}
    basket_path = os.path.join(user_dir, BASKET_FILE)
    if not os.path.exists(basket_path):
        return {}
    try:
        with open(basket_path, 'r', encoding='utf-8') as f:
            return json.load(f)
    except (IOError, json.JSONDecodeError) as e:
        print(f"Error reading basket for user {session['user_id']}: {e}")
        return {}

def write_basket(basket_data):
    """Writes the user's basket data to their basket.json file."""
    user_dir = get_user_dir()
    if not user_dir:
        return
    basket_path = os.path.join(user_dir, BASKET_FILE)
    try:
        with open(basket_path, 'w', encoding='utf-8') as f:
            json.dump(basket_data, f, indent=4)
    except IOError as e:
        print(f"Error writing basket for user {session['user_id']}: {e}")

# --- Page Templates (as strings) ---

base_template_header = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{{ title }}</title>
    <style>
        body { font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, "Helvetica Neue", Arial, sans-serif; line-height: 1.6; background-color: #f4f7f6; color: #333; margin: 0; padding: 20px; }
        .container { max-width: 900px; margin: 0 auto; background: #fff; border-radius: 8px; box-shadow: 0 4px 12px rgba(0,0,0,0.05); }
        header { padding: 20px 30px; border-bottom: 1px solid #eee; display: flex; justify-content: space-between; align-items: center; }
        header h1 { margin: 0; color: #111; font-size: 24px; }
        header a { text-decoration: none; color: #007aff; font-weight: 500; }
        header .nav-links { display: flex; gap: 15px; align-items: center; }
        header .basket-link { 
            background: #007aff; color: white; padding: 8px 12px; border-radius: 6px; 
            text-decoration: none; font-weight: 500;
        }
        header .basket-link:hover { background: #0056b3; }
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
        input[type="text"] {
             width: 100%; padding: 10px; font-size: 14px; border: 1px solid #ccc;
             border-radius: 6px; box-sizing: border-box;
        }
        button, .button { 
            background-color: #007aff; color: white; border: none; padding: 12px 20px; 
            border-radius: 6px; font-size: 16px; font-weight: 600; cursor: pointer; 
            transition: background-color 0.2s; text-decoration: none; display: inline-block;
        }
        button:hover, .button:hover { background-color: #0056b3; }
        .button.secondary { background-color: #6c757d; }
        .button.secondary:hover { background-color: #5a6268; }
        .button.ai { background-color: #34a853; float: right; }
        .button.ai:hover { background-color: #2c8c45; }
        .button[disabled] { background-color: #ccc; cursor: not-allowed; }
        
        .breadcrumb { font-size: 14px; margin-bottom: 20px; }
        .breadcrumb a { color: #007aff; text-decoration: none; }
        .breadcrumb a:hover { text-decoration: underline; }
        .product-title { cursor: pointer; color: #007aff; font-weight: 500;}
        .product-title:hover { text-decoration: underline; }
        .product-details { display: none; padding: 15px; background-color: #fff; border-top: 1px dashed #ddd; margin-top: 15px; }
        .product-details.visible { display: block; }
        .product-details img { max-width: 200px; height: auto; border-radius: 6px; float: left; margin-right: 15px; border: 1px solid #eee; }
        .product-details table { float: left; max-width: 60%; border-collapse: collapse; font-size: 14px; }
        .product-details th { text-align: left; padding: 4px 8px; font-weight: 600; vertical-align: top; color: #555; }
        .product-details td { text-align: left; padding: 4px 8px; vertical-align: top; word-break: break-all; }
        .product-details::after { content: ""; display: table; clear: both; }
        
        .edit-form-grid { display: grid; grid-template-columns: 1fr 1fr; grid-gap: 20px; }
        .form-group { margin-bottom: 15px; }
        .form-group label { display: block; font-weight: 600; margin-bottom: 5px; }
        .form-group input, .form-group textarea {
            width: 100%; padding: 10px; font-size: 14px; border: 1px solid #ccc;
            border-radius: 6px; box-sizing: border-box;
        }
        .form-group textarea { min-height: 150px; }
        .col-original { background: #f8f9fa; border: 1px solid #e9ecef; padding: 20px; border-radius: 6px; }
        .col-modified { background: #fff; border: 1px solid #e9ecef; padding: 20px; border-radius: 6px; }
        .col-original input, .col-original textarea { background: #e9ecef; cursor: not-allowed; }
        
        .select-all-bar {
            background: #f1f1f1;
            padding: 12px 15px;
            display: flex;
            align-items: center;
            gap: 10px;
        }
        .select-all-bar label {
            font-weight: 600; 
            font-size: 16px;
            flex-grow: 1; /* Pushes links to the right */
        }
        .select-all-bar a {
            font-size: 14px;
            cursor: pointer;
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
        <div class="nav-links">
            <a href="{{ url_for('view_feeds') }}">Supplemental Feeds</a>
            <a href="{{ url_for('view_basket') }}" class="basket-link">Basket ({{ basket_count }})</a>
        </div>
    </header>
    <main>
        <!-- Merchant Center Section -->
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
        <!-- File Note Section -->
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
        <div class="nav-links">
            <a href="{{ url_for('view_feeds') }}">Supplemental Feeds</a>
            <a href="{{ url_for('view_basket') }}" class="basket-link">Basket ({{ basket_count }})</a>
        </div>
    </header>
    <main>
        <div class="breadcrumb">
            <a href="{{ url_for('profile') }}">All Accounts</a> &gt; {{ title }}
        </div>
        {% if data.status == 'success' %}
            <!-- Show Sub-accounts -->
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
            <!-- Show Products -->
            {% elif data.type == 'products' %}
            <div class="section">
                <h2>Products (First 100)</h2>
                <div class="item-list" id="product-list" data-account-id="{{ account_id }}">
                {% if data.data %}
                    {% for product in data.data %}
                    <div class="item">
                        <div style="display: flex; justify-content: space-between; align-items: center;">
                            <div>
                                <h3 class="product-title" 
                                    onclick="toggleProductDetails('{{ product.id }}', 'details-{{ product.id }}')">
                                    {{ product.title }}
                                </h3>
                                <p>Product ID: <code>{{ product.product_id }}</code> (Rest ID: <code>{{ product.id }}</code>)</p>
                            </div>
                            <a href="{{ url_for('edit_product', account_id=account_id, product_id=product.id) }}" class="button secondary">Optimize</a>
                        </div>
                        <div class="product-details" id="details-{{ product.id }}">
                            <!-- Details will be loaded here by JavaScript -->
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
            <!-- Show Error -->
            <div class="error">
                <strong>Error fetching account data:</strong><br>
                {{ data.message }}
            </div>
        {% endif %}
    <script>
    const currentAccountId = document.getElementById('product-list') ? document.getElementById('product-list').dataset.accountId : null;
    async function toggleProductDetails(productId, targetId) {
        if (!currentAccountId) return;
        const detailsDiv = document.getElementById(targetId);
        if (detailsDiv.classList.contains('visible')) {
            detailsDiv.classList.remove('visible');
            detailsDiv.style.display = 'none';
            return;
        }
        detailsDiv.innerHTML = '<p>Loading details...</p>';
        detailsDiv.style.display = 'block';
        detailsDiv.classList.add('visible');
        try {
            const response = await fetch(`/api/account/${currentAccountId}/product/${productId}`);
            if (!response.ok) {
                const errorData = await response.json();
                throw new Error(errorData.message || 'Failed to fetch product details.');
            }
            const data = await response.json();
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

edit_product_template = base_template_header + """
    <header>
        <h1>Optimize Product</h1>
        <div class="nav-links">
            <a href="{{ url_for('view_feeds') }}">Supplemental Feeds</a>
            <a href="{{ url_for('view_basket') }}" class="basket-link">Basket ({{ basket_count }})</a>
        </div>
    </header>
    <main>
        <div class="breadcrumb">
            <a href="{{ url_for('profile') }}">All Accounts</a> &gt; 
            <a href="{{ url_for('view_account', account_id=account_id) }}">{{ original.get('title', 'Products') }}</a> &gt; 
            Optimize
        </div>
        <form action="{{ url_for('edit_product', account_id=account_id, product_id=product_id) }}" method="POST">
            <div class="edit-form-grid">
                <!-- Original Version -->
                <div class="col-original">
                    <h2>Original</h2>
                    <div class="form-group">
                        <label>Title</label>
                        <input type="text" id="original_title" value="{{ original.get('title', '') }}" readonly>
                    </div>
                    <div class="form-group">
                        <label>Description</label>
                        <textarea id="original_description" readonly>{{ original.get('description', '') }}</textarea>
                    </div>
                </div>
                <!-- Modified Version -->
                <div class="col-modified">
                    <div style="display: flex; justify-content: space-between; align-items: center;">
                        <h2>Optimized (Editable)</h2>
                        <button type="button" class="button ai" id="ai-button" onclick="runGeminiOptimization()">Optimize with AI</button>
                    </div>
                    <div id="ai-status" style="font-size: 14px; margin-bottom: 15px;"></div>
                    <div class="form-group">
                        <label for="title">Title</label>
                        <input type="text" id="modified_title" name="title" value="{{ modified.get('title', '') }}">
                    </div>
                    <div class="form-group">
                        <label for="description">Description</label>
                        <textarea id="modified_description" name="description">{{ modified.get('description', '') }}</textarea>
                    </div>
                </div>
            </div>
            <br>
            <button type="submit">Save to Basket</button>
            <a href="{{ url_for('view_account', account_id=account_id) }}" class="button secondary">Cancel</a>
        </form>
    <script>
        async function runGeminiOptimization() {
            const aiButton = document.getElementById('ai-button');
            const aiStatus = document.getElementById('ai-status');
            const originalTitle = document.getElementById('original_title').value;
            const originalDescription = document.getElementById('original_description').value;
            aiButton.disabled = true;
            aiButton.innerText = "Optimizing...";
            aiStatus.innerText = "Calling Gemini API, this may take a moment...";
            try {
                const response = await fetch("{{ url_for('api_optimize_product', account_id=account_id, product_id=product_id) }}", {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify({
                        title: originalTitle,
                        description: originalDescription
                    })
                });
                if (!response.ok) {
                    const errorData = await response.json();
                    throw new Error(errorData.message || 'API call failed');
                }
                const data = await response.json();
                if (data.status === 'success') {
                    document.getElementById('modified_title').value = data.title;
                    document.getElementById('modified_description').value = data.description;
                    aiStatus.innerText = "Optimization complete!";
                    aiStatus.style.color = "#34a853";
                } else {
                    throw new Error(data.message);
                }
            } catch (error) {
                console.error("Gemini optimization error:", error);
                aiStatus.innerText = `Error: ${error.message}`;
                aiStatus.style.color = "#d93025";
            } finally {
                aiButton.disabled = false;
                aiButton.innerText = "Optimize with AI";
            }
        }
    </script>
""" + base_template_footer

# --- *** UPDATED BASKET PAGE TEMPLATE *** ---
basket_template = base_template_header + """
    <header>
        <h1>Your Basket</h1>
        <div class="nav-links">
            <a href="{{ url_for('view_feeds') }}">Supplemental Feeds</a>
            <a href="{{ url_for('view_basket') }}" class="basket-link">Basket ({{ basket_count }})</a>
        </div>
    </header>
    <main>
        <div class="breadcrumb">
            <a href="{{ url_for('profile') }}">Profile</a> &gt; Basket
        </div>
        
        <div class="section">
            <h2>Products to Optimize</h2>
            {% if basket %}
                <form action="{{ url_for('generate_feed') }}" method="POST">
                    <div style="margin-bottom: 20px;">
                        <label for="feed_name" style="font-weight: 600; margin-right: 10px;">Feed Name:</label>
                        <input type="text" id="feed_name" name="feed_name" placeholder="e.g., 'spring_sale_optimizations'" required 
                               style="width: 300px; display: inline-block; padding: 10px; font-size: 14px; border: 1px solid #ccc; border-radius: 6px;">
                    </div>
                    
                    <div class="item-list">
                        <!-- *** UPDATED: Select All / Select None Bar *** -->
                        <div class="item select-all-bar">
                            <input type="checkbox" id="select-all" style="margin-right: 5px;">
                            <label for="select-all">Select All</label>
                            <!-- *** NEW: Select None Link *** -->
                            <a href="#" onclick="toggleCheckboxes(false); return false;">Select None</a>
                        </div>
                        
                        {% for product_id, product in basket.items() %}
                        <div class="item">
                            <input type="checkbox" name="selected_products" value="{{ product_id }}" id="prod-{{ product_id }}" style="margin-right: 10px;">
                            <label for="prod-{{ product_id }}">
                                <h3><a href="{{ url_for('edit_product', account_id=product.account_id, product_id=product_id) }}">{{ product.title }}</a></h3>
                                <p>Account ID: <code>{{ product.account_id }}</code> | Product ID: <code>{{ product.product_id }}</code></p>
                            </label>
                        </div>
                        {% endfor %}
                    </div>
                    <br>
                    <button type="submit">Generate Supplemental Feed</button>
                    <a href="{{ url_for('clear_basket') }}" class="button secondary">Clear Basket</a>
                </form>
                
                <!-- *** UPDATED: JavaScript for "Select All" / "Select None" *** -->
                <script>
                function toggleCheckboxes(checked) {
                    var checkboxes = document.querySelectorAll('input[name="selected_products"]');
                    for (var checkbox of checkboxes) {
                        checkbox.checked = checked;
                    }
                    // Also update the 'select-all' checkbox itself
                    document.getElementById('select-all').checked = checked;
                }
                
                document.getElementById('select-all').onclick = function() {
                    toggleCheckboxes(this.checked);
                }
                
                document.querySelectorAll('input[name="selected_products"]').forEach(function(checkbox) {
                    checkbox.onclick = function() {
                        if (!this.checked) {
                            document.getElementById('select-all').checked = false;
                        }
                    };
                });
                </script>
                
            {% else %}
                <p>Your basket is empty. Find a product to optimize!</p>
            {% endif %}
        </div>
""" + base_template_footer

# --- *** NEW FEEDS PAGE TEMPLATE *** ---
feeds_template = base_template_header + """
    <header>
        <h1>Supplemental Feeds</h1>
        <div class="nav-links">
            <a href="{{ url_for('view_feeds') }}">Supplemental Feeds</a>
            <a href="{{ url_for('view_basket') }}" class="basket-link">Basket ({{ basket_count }})</a>
        </div>
    </header>
    <main>
        <div class="breadcrumb">
            <a href="{{ url_for('profile') }}">Profile</a> &gt; Supplemental Feeds
        </div>
        
        <div class="section">
            <h2>Your Generated Feeds</h2>
            {% if feeds %}
                <div class="item-list">
                {% for feed in feeds %}
                <div class="item">
                    <div style="display: flex; justify-content: space-between; align-items: center;">
                        <div>
                            <h3>{{ feed.name }}</h3>
                            <p>Created: {{ feed.created }}</p>
                        </div>
                        <a href="{{ url_for('download_feed', filename=feed.name) }}" class="button secondary">Download</a>
                    </div>
                </div>
                {% endfor %}
                </div>
            {% else %}
                <p>You haven't generated any supplemental feeds yet. Go to your <a href="{{ url_for('view_basket') }}">basket</a> to create one.</p>
            {% endif %}
        </div>
""" + base_template_footer


# --- Flask Routes ---

@app.route("/")
def index():
    if is_logged_in():
        return redirect(url_for('profile'))
    return '<a href="/login">Sign in with Google</a>'

@app.route("/login")
def login():
    authorization_url, state = flow.authorization_url(
        access_type='offline',
        include_granted_scopes='true',
        prompt='consent' 
    )
    session['state'] = state
    return redirect(authorization_url)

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

@app.route("/profile", methods=['GET', 'POST'])
def profile():
    """Main profile page: Shows MC accounts and file notes."""
    if not is_logged_in():
        return redirect(url_for('index'))

    user_id = session['user_id']
    user_name = session.get('user_name', 'User')
    user_dir = get_user_dir()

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

    mc_data = merchant_center_service.get_merchant_accounts(session['credentials'])
    basket = read_basket()
    
    return render_template_string(
        profile_template, 
        title="Profile",
        user_name=user_name, 
        files=user_files, 
        mc_data=mc_data,
        basket_count=len(basket)
    )

@app.route("/account/<account_id>")
def view_account(account_id):
    """
    "Smart" dispatch route.
    """
    if not is_logged_in():
        return redirect(url_for('index'))
    
    view_data = merchant_center_service.get_account_view_data(
        session['credentials'], 
        account_id
    )
    title = view_data.get('account_name', 'Account Details')
    basket = read_basket()
    
    return render_template_string(
        account_view_template,
        title=title,
        data=view_data,
        account_id=account_id,
        basket_count=len(basket)
    )

@app.route("/account/<account_id>/product/<product_id>", methods=['GET', 'POST'])
def edit_product(account_id, product_id):
    """
    Shows a side-by-side edit view for a product and handles
    saving the changes to the basket.
    """
    if not is_logged_in():
        return redirect(url_for('index'))

    basket = read_basket()
    
    if request.method == 'POST':
        modified_data = {
            'account_id': account_id,
            'product_id': product_id,
            'title': request.form.get('title'),
            'description': request.form.get('description'),
        }
        basket[product_id] = modified_data
        write_basket(basket)
        return redirect(url_for('view_account', account_id=account_id))

    # Handle GET
    product_data = merchant_center_service.get_full_product(
        session['credentials'],
        account_id,
        product_id
    )
    
    if product_data['status'] == 'error':
        return render_template_string(
            base_template_header + 
            "<main><div class='error'><strong>Error:</strong> {{ data.message }}</div></main>" + 
            base_template_footer,
            title="Error",
            data=product_data,
            basket_count=len(basket)
        )
        
    original_product = product_data.get('product', {})
    
    if product_id in basket:
        modified_product = basket[product_id]
    else:
        modified_product = {
            'title': original_product.get('title', ''),
            'description': original_product.get('description', '')
        }

    return render_template_string(
        edit_product_template,
        title="Optimize Product",
        account_id=account_id,
        product_id=product_id,
        original=original_product,
        modified=modified_product,
        basket_count=len(basket)
    )

@app.route("/basket")
def view_basket():
    """Shows the contents of the basket."""
    if not is_logged_in():
        return redirect(url_for('index'))
        
    basket = read_basket()
    
    return render_template_string(
        basket_template,
        title="Basket",
        basket=basket,
        basket_count=len(basket)
    )

@app.route("/basket/clear")
def clear_basket():
    """Clears all items from the basket."""
    if not is_logged_in():
        return redirect(url_for('index'))
    write_basket({})
    return redirect(url_for('view_basket'))

# --- *** UPDATED: Supplemental Feed Routes *** ---

@app.route("/basket/generate", methods=['POST'])
def generate_feed():
    """Generates a supplemental feed CSV from selected basket items."""
    if not is_logged_in():
        return redirect(url_for('index'))
        
    selected_product_ids = request.form.getlist('selected_products')
    feed_name = request.form.get('feed_name', 'supplemental-feed')
    
    if not selected_product_ids:
        # Handle no products selected
        return redirect(url_for('view_basket'))
        
    basket = read_basket()
    feeds_dir = get_feeds_dir()
    
    # --- *** UPDATED: More comprehensive headers *** ---
    headers = [
        'id', 'offerId', 'title', 'description', 'link', 'imageLink', 
        'price', 'sale_price', 'availability', 'condition', 
        'googleProductCategory', 'brand', 'gtin', 'mpn'
    ]
    products_for_csv = []
    
    for product_id in selected_product_ids:
        if product_id in basket:
            modified_data = basket[product_id]
            account_id = modified_data['account_id']
            
            # We must re-fetch the original product to get all its data
            product_data = merchant_center_service.get_full_product(
                session['credentials'], account_id, product_id
            )
            
            if product_data['status'] == 'success':
                original_product = product_data.get('product', {})
                
                # Helper function to safely extract nested price
                def get_price(price_obj):
                    if price_obj:
                        return f"{price_obj.get('value')} {price_obj.get('currency')}"
                    return None

                # --- *** UPDATED: Build a full product row *** ---
                product_row = {
                    'id': original_product.get('id'), # The crucial REST ID
                    'offerId': original_product.get('offerId'),
                    'title': original_product.get('title'),
                    'description': original_product.get('description'),
                    'link': original_product.get('link'),
                    'imageLink': original_product.get('imageLink'),
                    'price': get_price(original_product.get('price')),
                    'sale_price': get_price(original_product.get('salePrice')),
                    'availability': original_product.get('availability'),
                    'condition': original_product.get('condition'),
                    'googleProductCategory': original_product.get('googleProductCategory'),
                    'brand': original_product.get('brand'),
                    'gtin': original_product.get('gtin'),
                    'mpn': original_product.get('mpn')
                }
                
                # --- *** UPDATED: Override with modified data *** ---
                # Only override if the data exists in the basket
                product_row['title'] = modified_data.get('title', product_row['title'])
                product_row['description'] = modified_data.get('description', product_row['description'])
                
                products_for_csv.append(product_row)
            else:
                # Handle error (e.g., product deleted)
                print(f"Could not fetch original data for product {product_id}")
    
    if not products_for_csv:
        # Handle case where all fetches failed
        return redirect(url_for('view_basket'))

    # --- Create the CSV in memory ---
    try:
        # Sanitize filename
        safe_name = re.sub(r'[^a-zA-Z0-9_-]', '_', feed_name)
        filename = f"{safe_name}_{datetime.now().strftime('%Y%m%d%H%M%S')}.csv"
        filepath = os.path.join(feeds_dir, filename)
        
        output = io.StringIO()
        writer = csv.DictWriter(output, fieldnames=headers, extrasaction='ignore') # Ignore extra fields
        writer.writeheader()
        writer.writerows(products_for_csv)
        
        # Save the CSV file
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(output.getvalue())
            
        # Clear the items from the basket that were just processed
        for product_id in selected_product_ids:
            if product_id in basket:
                del basket[product_id]
        write_basket(basket)
            
    except Exception as e:
        print(f"Error generating CSV: {e}")
        return redirect(url_for('view_basket'))

    # Redirect to the new feeds page
    return redirect(url_for('view_feeds'))

@app.route("/feeds")
def view_feeds():
    """Shows a list of generated supplemental feeds."""
    if not is_logged_in():
        return redirect(url_for('index'))
    
    feeds_dir = get_feeds_dir()
    feed_files = []
    
    try:
        filenames = os.listdir(feeds_dir)
        for filename in sorted(filenames, reverse=True):
            if filename.endswith(".csv"):
                filepath = os.path.join(feeds_dir, filename)
                # Get creation time
                created_time = datetime.fromtimestamp(os.path.getctime(filepath))
                feed_files.append({
                    'name': filename,
                    'created': created_time.strftime('%Y-%m-%d %H:%M')
                })
    except Exception as e:
        print(f"Error reading feeds directory: {e}")
        # Show an empty list
        
    basket = read_basket()
    
    return render_template_string(
        feeds_template,
        title="Supplemental Feeds",
        feeds=feed_files,
        basket_count=len(basket)
    )
    
@app.route("/feeds/download/<path:filename>")
def download_feed(filename):
    """Securely downloads a specific feed file."""
    if not is_logged_in():
        return redirect(url_for('index'))
        
    feeds_dir = get_feeds_dir()
    
    # Use send_from_directory for security (prevents path traversal)
    try:
        return send_from_directory(
            feeds_dir,
            filename,
            as_attachment=True
        )
    except FileNotFoundError:
        return "File not found.", 404


# --- API Endpoints (Unchanged) ---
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

@app.route("/api/optimize-product/<account_id>/<product_id>", methods=['POST'])
def api_optimize_product(account_id, product_id):
    """
    API endpoint to get AI optimizations for a product.
    """
    if not is_logged_in():
        return jsonify({'status': 'error', 'message': 'Not authenticated'}), 401
    
    try:
        original_data = request.get_json()
        if not original_data:
            product_data = merchant_center_service.get_full_product(
                session['credentials'], account_id, product_id
            )
            if product_data['status'] == 'error':
                return jsonify(product_data), 500
            original_data = product_data['product']

        product_string = (
            f"Title: {original_data.get('title', '')}\n"
            f"Description: {original_data.get('description', '')}"
        )

        optim_response = gemini_service.get_seo_optimization(product_string)
        
        if optim_response['status'] == 'error':
            return jsonify(optim_response), 500

        try:
            clean_json_text = optim_response['text'].strip().replace("```json", "").replace("```", "")
            parsed_data = json.loads(clean_json_text)
            return jsonify({
                'status': 'success',
                'title': parsed_data.get('title', ''),
                'description': parsed_data.get('description', '')
            })
        except json.JSONDecodeError as e:
            return jsonify({
                'status': 'error', 
                'message': f"Failed to parse AI response: {e}. Response was: {optim_response['text']}"
            }), 500
    except Exception as e:
        return jsonify({'status': 'error', 'message': f"An unexpected error occurred: {e}"}), 500

# --- Logout & Main (Unchanged) ---
@app.route("/logout")
def logout():
    session.clear() 
    return redirect(url_for('index'))

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 8080))
    # --- *** FIX 3: Also find the adhoc certs using PROJECT_ROOT *** ---
    # This ensures it runs regardless of where you start python from
    cert_path = os.path.join(PROJECT_ROOT, 'adhoc.pem')
    key_path = os.path.join(PROJECT_ROOT, 'adhoc.key')
    ssl_context = (cert_path, key_path)

    # Check if adhoc certs exist, if not, create them
    if not os.path.exists(cert_path) or not os.path.exists(key_path):
        print("Generating ad-hoc SSL certificate...")
        try:
            # Try to generate certs (requires 'cryptography' package)
            from OpenSSL import crypto
            k = crypto.PKey()
            k.generate_key(crypto.TYPE_RSA, 4096)
            cert = crypto.X509()
            cert.get_subject().C = "US"
            cert.get_subject().ST = "California"
            cert.get_subject().L = "Mountain View"
            cert.get_subject().O = "Google"
            cert.get_subject().OU = "Dev"
            cert.get_subject().CN = "127.0.0.1"
            cert.set_serial_number(1000)
            cert.gmtime_adj_notBefore(0)
            cert.gmtime_adj_notAfter(10*365*24*60*60)
            cert.set_issuer(cert.get_subject())
            cert.set_pubkey(k)
            cert.sign(k, 'sha256')
            with open(cert_path, 'wb') as f:
                f.write(crypto.dump_certificate(crypto.FILETYPE_PEM, cert))
            with open(key_path, 'wb') as f:
                f.write(crypto.dump_privatekey(crypto.FILETYPE_PEM, k))
            print(f"Generated {cert_path} and {key_path}")
        except ImportError:
            print("\n--- WARNING ---")
            print("Could not generate SSL certificate. 'pyOpenSSL' is required.")
            print("Please run: pip install pyOpenSSL")
            print("Running without SSL. OAuth may fail.")
            ssl_context = None
        except Exception as e:
            print(f"Error generating certs: {e}")
            ssl_context = None
    
    print(f"Starting Flask server on https://127.0.0.1:{port}")
    app.run(debug=True, host="0.0.0.0", port=port, ssl_context=ssl_context)