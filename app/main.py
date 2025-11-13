import os
import json
# Import jsonify
from flask import Flask, request, redirect, session, url_for, render_template_string, jsonify
from google_auth_oauthlib.flow import Flow
import google.auth.transport.requests
from google.oauth2 import id_token
from datetime import datetime
import re

# --- NEW: Import the Gemini service ---
import merchant_center_service
import gemini_service

app = Flask(__name__)
app.secret_key = 'super-secret-key-for-dev' 

# --- Constants for local data storage ---
USER_DATA_DIR = "user_data"
BASKET_FILE = "basket.json" 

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

# --- Helper Functions ---

def is_logged_in():
    """Checks if the user is authenticated."""
    return 'user_id' in session and 'credentials' in session

def get_user_dir():
    """Gets the current user's data directory path."""
    if is_logged_in():
        return os.path.join(USER_DATA_DIR, session['user_id'])
    return None

# --- NEW: Basket Read/Write Functions ---
def read_basket():
    """Reads the user's basket from their basket.json file."""
    user_dir = get_user_dir()
    if not user_dir:
        return {} # Not logged in
        
    basket_path = os.path.join(user_dir, BASKET_FILE)
    if not os.path.exists(basket_path):
        return {} # No basket file yet
    
    try:
        with open(basket_path, 'r', encoding='utf-8') as f:
            return json.load(f)
    except (IOError, json.JSONDecodeError) as e:
        print(f"Error reading basket for user {session['user_id']}: {e}")
        return {} # Corrupted file

def write_basket(basket_data):
    """Writes the user's basket data to their basket.json file."""
    user_dir = get_user_dir()
    if not user_dir:
        return # Not logged in, can't write
        
    basket_path = os.path.join(user_dir, BASKET_FILE)
    try:
        with open(basket_path, 'w', encoding='utf-8') as f:
            json.dump(basket_data, f, indent=4)
    except IOError as e:
        print(f"Error writing basket for user {session['user_id']}: {e}")

# --- Page Templates (as strings) ---
# We define templates here for simplicity. In a larger app, these would be .html files.

# Base styles and layout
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
        /* --- NEW: Basket Link Style --- */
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
        button, .button { 
            background-color: #007aff; color: white; border: none; padding: 12px 20px; 
            border-radius: 6px; font-size: 16px; font-weight: 600; cursor: pointer; 
            transition: background-color 0.2s; text-decoration: none; display: inline-block;
        }
        button:hover, .button:hover { background-color: #0056b3; }
        .button.secondary { background-color: #6c757d; }
        .button.secondary:hover { background-color: #5a6268; }
        /* --- NEW: AI Button Style --- */
        .button.ai { 
            background-color: #34a853; 
            float: right; /* Position it nicely */
        }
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
        
        /* --- NEW: Edit Form Styles --- */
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
        <a href="{{ url_for('view_basket') }}" class="basket-link">Basket ({{ basket_count }})</a>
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


# --- *** NEW UNIFIED TEMPLATE *** ---
# This one template renders EITHER products OR sub-accounts
account_view_template = base_template_header + """
    <header>
        <h1>{{ title }}</h1>
        <a href="{{ url_for('view_basket') }}" class="basket-link">Basket ({{ basket_count }})</a>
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

# --- *** NEW EDIT PAGE TEMPLATE *** ---
edit_product_template = base_template_header + """
    <header>
        <h1>Optimize Product</h1>
        <a href="{{ url_for('view_basket') }}" class="basket-link">Basket ({{ basket_count }})</a>
    </header>
    <main>
        <div class="breadcrumb">
            <a href="{{ url_for('profile') }}">All Accounts</a> &gt; 
            <a href="{{ url_for('view_account', account_id=account_id) }}">{{ original.get('title', 'Products') }}</a> &gt; 
            Optimize
        </div>
        
        <form action="{{ url_for('edit_product', account_id=account_id, product_id=product_id) }}" method="POST">
            <div class="edit-form-grid">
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
            
            // Get original data from the readonly fields
            const originalTitle = document.getElementById('original_title').value;
            const originalDescription = document.getElementById('original_description').value;

            // Disable button and show loading
            aiButton.disabled = true;
            aiButton.innerText = "Optimizing...";
            aiStatus.innerText = "Calling Gemini API, this may take a moment...";

            try {
                // Call our new API endpoint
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
                    // --- SUCCESS: Populate the form fields ---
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
                // Re-enable the button
                aiButton.disabled = false;
                aiButton.innerText = "Optimize with AI";
            }
        }
    </script>
""" + base_template_footer

# --- *** NEW BASKET PAGE TEMPLATE *** ---
basket_template = base_template_header + """
    <header>
        <h1>Your Basket</h1>
        <a href="{{ url_for('view_basket') }}" class="basket-link">Basket ({{ basket_count }})</a>
    </header>
    <main>
        <div class="breadcrumb">
            <a href="{{ url_for('profile') }}">Profile</a> &gt; Basket
        </div>
        
        <div class="section">
            <h2>Products to Optimize</h2>
            {% if basket %}
                <div class="item-list">
                {% for product_id, product in basket.items() %}
                <div class="item">
                    <h3><a href="{{ url_for('edit_product', account_id=product.account_id, product_id=product_id) }}">{{ product.title }}</a></h3>
                    <p>Account ID: <code>{{ product.account_id }}</code> | Product ID: <code>{{ product.product_id }}</code></p>
                    <p><strong>New Title:</strong> {{ product.title }}</p>
                    <p><strong>New Description:</strong> {{ product.description[:100] }}...</p>
                </div>
                {% endfor %}
                </div>
                <br>
                <a href="{{ url_for('clear_basket') }}" class="button secondary">Clear Basket</a>
            {% else %}
                <p>Your basket is empty. Find a product to optimize!</p>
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
    user_dir = get_user_dir() # Use helper

    if not os.path.exists(user_dir):
        os.makedirs(user_dir)

    # Handle POST for file saving (local notes)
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
    
    # --- UPDATED: Get basket from file ---
    basket = read_basket()
    
    return render_template_string(
        profile_template, 
        title="Profile",
        user_name=user_name, 
        files=user_files, 
        mc_data=mc_data,
        basket_count=len(basket) # Pass basket count to template
    )

# --- *** NEW UNIFIED ROUTE *** ---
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
    
    # --- UPDATED: Get basket from file ---
    basket = read_basket()
    
    return render_template_string(
        account_view_template,
        title=title,
        data=view_data,
        account_id=account_id,
        basket_count=len(basket) # Pass basket count
    )

# --- *** NEW/UPDATED: Edit Product Route *** ---
@app.route("/account/<account_id>/product/<product_id>", methods=['GET', 'POST'])
def edit_product(account_id, product_id):
    """
    Shows a side-by-side edit view for a product and handles
    saving the changes to the basket.
    """
    if not is_logged_in():
        return redirect(url_for('index'))

    # --- UPDATED: Get basket from file ---
    basket = read_basket()
    
    # --- Handle POST (Save to Basket) ---
    if request.method == 'POST':
        # Get data from the editable form
        modified_data = {
            'account_id': account_id,
            'product_id': product_id, # This is the REST ID (e.g., online:en:US:12345)
            'title': request.form.get('title'),
            'description': request.form.get('description'),
            # We can add more fields here later
        }
        
        # Add/update this product in the basket
        basket[product_id] = modified_data
        
        # --- UPDATED: Write basket to file ---
        write_basket(basket)
        
        # Redirect to the main account view
        return redirect(url_for('view_account', account_id=account_id))

    # --- Handle GET (Show Edit Page) ---
    
    # 1. Fetch the full, original product data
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
    
    # 2. Check if this product is *already* in our basket
    if product_id in basket:
        # If yes, load the *modified* data to pre-fill the form
        modified_product = basket[product_id]
    else:
        # If no, pre-fill the form with the *original* data
        # We NO LONGER call Gemini on page load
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

# --- *** NEW: Basket Routes *** ---
@app.route("/basket")
def view_basket():
    """Shows the contents of the basket."""
    if not is_logged_in():
        return redirect(url_for('index'))
        
    # --- UPDATED: Get basket from file ---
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
    
    # --- UPDATED: Write an empty basket to the file ---
    write_basket({})
    
    return redirect(url_for('view_basket'))


# --- API Endpoint (Unchanged) ---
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


# --- *** NEW API ROUTE FOR GEMINI *** ---
@app.route("/api/optimize-product/<account_id>/<product_id>", methods=['POST'])
def api_optimize_product(account_id, product_id):
    """
    API endpoint to get AI optimizations for a product.
    """
    if not is_logged_in():
        return jsonify({'status': 'error', 'message': 'Not authenticated'}), 401
    
    try:
        # 1. Get the original data from the POST request
        # We pass this from the client to avoid a second API call
        original_data = request.get_json()
        if not original_data:
            # As a fallback, fetch it (slower, but more robust)
            product_data = merchant_center_service.get_full_product(
                session['credentials'], account_id, product_id
            )
            if product_data['status'] == 'error':
                return jsonify(product_data), 500
            
            original_data = product_data['product']

        # 2. Format the data for the LLM prompt
        product_string = (
            f"Title: {original_data.get('title', '')}\n"
            f"Description: {original_data.get('description', '')}"
        )

        # 3. Call the Gemini service
        optim_response = gemini_service.get_seo_optimization(product_string)
        
        if optim_response['status'] == 'error':
            return jsonify(optim_response), 500

        # 4. The response *text* is a JSON string. Parse it.
        try:
            # Clean the text in case Gemini wraps it in ```json ... ```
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
    session.clear() # This clears the login session, but the basket.json file remains
    return redirect(url_for('index'))

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 8080))
    print(f"Starting Flask server on https://127.0.0.1:{port}")
    app.run(debug=True, host="0.0.0.0", port=port, ssl_context='adhoc')