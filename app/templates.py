# This file contains all the HTML templates for the application.

base_template_header = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{{ title }} - ATF AI Platform</title>
    <style>
        body { 
            font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, "Helvetica Neue", Arial, sans-serif; 
            line-height: 1.6; background-color: #f8f9fa; color: #333; margin: 0; padding: 0;
        }
        /* --- NEW: Main Navigation Bar --- */
        nav {
            background-color: #ffffff;
            border-bottom: 1px solid #dee2e6;
            padding: 0 30px;
            box-shadow: 0 2px 4px rgba(0,0,0,0.05);
            display: flex;
            justify-content: space-between;
            align-items: center;
            height: 60px;
        }
        nav .nav-left { display: flex; align-items: center; }
        nav .nav-logo {
            font-weight: 700;
            font-size: 20px;
            color: #111;
            text-decoration: none;
            margin-right: 20px;
        }
        nav .nav-links { display: flex; gap: 20px; }
        nav .nav-links a {
            text-decoration: none;
            color: #555;
            font-weight: 500;
            font-size: 15px;
            padding: 20px 0;
            border-bottom: 3px solid transparent;
        }
        nav .nav-links a.active, nav .nav-links a:hover {
            color: #007aff;
            border-bottom-color: #007aff;
        }
        nav .nav-right { display: flex; gap: 15px; align-items: center; }
        nav .optimiser-link { 
            background: #007aff; color: white; padding: 8px 14px; border-radius: 6px; 
            text-decoration: none; font-weight: 500; font-size: 14px;
        }
        nav .optimiser-link:hover { background: #0056b3; }
        nav .logout-link { font-size: 14px; color: #6c757d; }
        
        .container { max-width: 900px; margin: 30px auto; background: #fff; border-radius: 8px; box-shadow: 0 4px 12px rgba(0,0,0,0.05); }
        header { padding: 20px 30px; border-bottom: 1px solid #eee; display: flex; justify-content: space-between; align-items: center; }
        header h1 { margin: 0; color: #111; font-size: 24px; }
        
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
        
        /* --- NEW: Sub-account list styling --- */
        .sub-account-list {
            list-style: none;
            padding-left: 20px;
            margin: 10px 0 0 0;
        }
        .sub-account-list li {
            border-top: 1px dashed #ddd;
            padding: 10px 0 10px 10px;
        }
        .sub-account-list li:first-child { border-top: 1px solid #ccc; }
        .sub-account-list a { font-size: 15px; }
        
        .error { color: #d93025; background: #fbe9e7; border: 1px solid #d93025; padding: 15px; border-radius: 6px; }
        textarea { width: 100%; min-height: 100px; padding: 12px; border: 1px solid #ccc; border-radius: 6px; font-size: 16px; box-sizing: border-box; }
        input[type="text"] {
             width: 100%; padding: 10px; font-size: 14px; border: 1px solid #ccc;
             border-radius: 6px; box-sizing: border-box;
        }
        .form-controls {
            display: flex;
            gap: 10px;
            align-items: center;
            margin-bottom: 20px;
        }
        .form-controls label { font-weight: 600; }
        .form-controls select {
            font-size: 16px;
            padding: 10px;
            border-radius: 6px;
            border: 1px solid #ccc;
        }
        
        button, .button { 
            background-color: #007aff; color: white; border: none; padding: 12px 20px; 
            border-radius: 6px; font-size: 16px; font-weight: 600; cursor: pointer; 
            transition: background-color 0.2s; text-decoration: none; display: inline-block;
        }
        button:hover, .button:hover { background-color: #0056b3; }
        .button.secondary { background-color: #6c757d; }
        .button.secondary:hover { background-color: #5a6268; }
        .button.danger { background-color: #d93025; }
        .button.danger:hover { background-color: #b0271e; }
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
            flex-grow: 1;
        }
        .select-all-bar a {
            font-size: 14px;
            cursor: pointer;
        }
    </style>
</head>
<body>
    <!-- *** NEW: Main Navigation Bar *** -->
    <nav>
        <div class="nav-left">
            <a href="{{ url_for('main.home') }}" class="nav-logo">ATF AI Platform</a>
            <div class="nav-links">
                <a href="{{ url_for('main.home') }}" class="{{ 'active' if active_nav == 'home' else '' }}">Home</a>
                <a href="{{ url_for('main.view_accounts') }}" class="{{ 'active' if active_nav == 'accounts' else '' }}">MC Accounts</a>
                <a href="{{ url_for('main.view_products') }}" class="{{ 'active' if active_nav == 'products' else '' }}">Products</a>
                <a href="{{ url_for('main.view_feeds') }}" class="{{ 'active' if active_nav == 'feeds' else '' }}">Supplemental Feeds</a>
            </div>
        </div>
        <div class="nav-right">
            <a href="{{ url_for('main.view_feed_optimiser') }}" class="optimiser-link">Feed Optimiser ({{ optimiser_count }})</a>
            <a href="{{ url_for('main.logout') }}" class="logout-link">Logout</a>
        </div>
    </nav>
    
    <div class="container">
"""

base_template_footer = """
        </main>
    </div>
</body>
</html>
"""

# --- UPDATED: Was profile_template, now home_template ---
home_template = base_template_header + """
    <header>
        <h1>Hello, {{ user_name }}!</h1>
    </header>
    <main>
        <!-- File Note Section -->
        <div class="section">
            <h2>Save a new note</h2>
            <form action="{{ url_for('main.home') }}" method="POST">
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

# --- *** UPDATED: Accounts Page Template *** ---
accounts_template = base_template_header + """
    <header>
        <h1>Merchant Center Accounts</h1>
    </header>
    <main>
        <div class="section">
            <h2>Your Account Hierarchy</h2>
            {% if mc_data.status == 'success' %}
                <div class="item-list">
                {% if mc_data.accounts %}
                    {% for account in mc_data.accounts %}
                    <div class="item">
                        <!-- Top-level account -->
                        <h3>{{ account.name }} {% if account.is_mca %}(MCA){% endif %}</h3>
                        <p>Account ID: <code>{{ account.id }}</code></p>
                        
                        <!-- If it's not an MCA, link it to the products page -->
                        {% if not account.is_mca %}
                            <p><a href="{{ url_for('main.view_products', account_id=account.id) }}">View products for this account &raquo;</a></p>
                        {% endif %}
                        
                        <!-- If it IS an MCA, list its sub-accounts -->
                        {% if account.subaccounts %}
                            <ul class="sub-account-list">
                            {% for sub in account.subaccounts %}
                                <li>
                                    <!-- Link sub-accounts to the products page -->
                                    <a href="{{ url_for('main.view_products', account_id=sub.id) }}">{{ sub.name }}</a>
                                    <p style="margin:0; font-size: 12px;">Account ID: <code>{{ sub.id }}</code></p>
                                </li>
                            {% endfor %}
                            </ul>
                        {% endif %}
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
""" + base_template_footer

# --- *** UPDATED: Products Page Template *** ---
products_template = base_template_header + """
    <header>
        <h1>Products</h1>
    </header>
    <main>
        <div class="section">
            <h2>Select an Account</h2>
            <div class="form-controls">
                <label for="account-select">Select Account:</label>
                <select id="account-select" onchange="loadProducts()">
                    <option value="">-- Please select an account --</option>
                    {% if accounts_resp.status == 'success' %}
                        {% for account in accounts_resp.accounts %}
                            <!-- *** NEW: Pre-select logic *** -->
                            <option value="{{ account.id }}" 
                                {% if account.id == pre_selected_account_id %}selected{% endif %}>
                                {{ account.name | safe }}
                            </option>
                        {% endfor %}
                    {% else %}
                        <option value="" disabled>Error loading accounts</option>
                    {% endif %}
                </select>
            </div>
            
            <!-- This div will be filled by our API call -->
            <div id="product-list-container">
                <p>Please select an account from the dropdown to view products.</p>
            </div>
        </div>
    </main>
    
    <script>
    // --- *** NEW: Auto-load function *** ---
    document.addEventListener("DOMContentLoaded", function() {
        // Check if an account is pre-selected
        const selectedAccountId = document.getElementById('account-select').value;
        if (selectedAccountId) {
            console.log("Pre-selected account found: " + selectedAccountId + ". Loading products...");
            loadProducts();
        }
    });
    
    async function loadProducts() {
        const accountId = document.getElementById('account-select').value;
        const container = document.getElementById('product-list-container');
        
        if (!accountId) {
            container.innerHTML = "<p>Please select an account from the dropdown to view products.</p>";
            return;
        }
        
        container.innerHTML = "<p>Loading products...</p>";
        
        try {
            // Call our new API endpoint that returns rendered HTML
            const response = await fetch(`/api/get-products-for-account/${accountId}`);
            
            if (!response.ok) {
                // If the response is not OK, try to parse error as text
                const errorText = await response.text();
                container.innerHTML = `<div class="error">${errorText}</div>`;
                return;
            }
            
            const html = await response.text();
            container.innerHTML = html;
        } catch (error) {
            container.innerHTML = `<div class="error">${error.message}</div>`;
        }
    }
    
    // This script is for the product *dropdown* inside the product list
    async function toggleProductDetails(productId, targetId) {
        const accountId = document.getElementById('account-select').value;
        if (!accountId) return;
        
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
            const response = await fetch(`/api/account/${accountId}/product/${productId}`);
            if (!response.ok) throw new Error('Failed to fetch details');
            
            const data = await response.json();
            if (data.status === 'success') {
                let html = '';
                if (data.image_link) html += `<img src="${data.image_link}" alt="Product Image">`;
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

# --- *** NEW: Partial Template for Product List (for API) *** ---
_product_list_partial = """
    {% if data.status == 'success' %}
        <div class="item-list" id="product-list" data-account-id="{{ account_id }}">
        {% if data.products %}
            {% for product in data.products %}
            <div class="item">
                <div style="display: flex; justify-content: space-between; align-items: center;">
                    <div>
                        <h3 class="product-title" 
                            onclick="toggleProductDetails('{{ product.id }}', 'details-{{ product.id }}')">
                            {{ product.title }}
                        </h3>
                        <p>Product ID: <code>{{ product.product_id }}</code> (Rest ID: <code>{{ product.id }}</code>)</p>
                    </div>
                    <a href="{{ url_for('main.edit_product', account_id=account_id, product_id=product.id) }}" class="button secondary">Optimize</a>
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
    {% else %}
        <!-- *** UPDATED: Show the error message from the service *** -->
        <div class="error">
            <strong>Error fetching products:</strong><br>
            {{ data.message }}
        </div>
    {% endif %}
"""

# --- *** UPDATED: Edit Template (Breadcrumb link fix) *** ---
edit_product_template = base_template_header + """
    <header>
        <h1>Optimize Product</h1>
        <div class="nav-links">
            <a href="{{ url_for('main.view_feeds') }}" class="{{ 'active' if active_nav == 'feeds' else '' }}">Supplemental Feeds</a>
            <a href="{{ url_for('main.view_feed_optimiser') }}" class="optimiser-link">Feed Optimiser ({{ optimiser_count }})</a>
        </div>
    </header>
    <main>
        <div class="breadcrumb">
            <a href="{{ url_for('main.home') }}">Home</a> &gt; 
            <a href="{{ url_for('main.view_products') }}">Products</a> &gt; 
            Optimize
        </div>
        <form action="{{ url_for('main.edit_product', account_id=account_id, product_id=product_id) }}" method="POST">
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
            <button type="submit">Save to Optimiser</button>
            <a href="{{ url_for('main.view_products') }}" class="button secondary">Cancel</a>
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
                const response = await fetch("{{ url_for('main.api_optimize_product', account_id=account_id, product_id=product_id) }}", {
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

# --- *** UPDATED: Renamed to "Feed Optimiser" *** ---
feed_optimiser_template = base_template_header + """
    <header>
        <h1>Your Feed Optimiser</h1>
        <div class="nav-links">
            <a href="{{ url_for('main.view_feeds') }}" class="{{ 'active' if active_nav == 'feeds' else '' }}">Supplemental Feeds</a>
        </div>
    </header>
    <main>
        <div class="breadcrumb">
            <a href="{{ url_for('main.home') }}">Home</a> &gt; Feed Optimiser
        </div>
        
        <div class="section">
            <h2>Products to Optimize</h2>
            {% if optimiser %}
                <form action="{{ url_for('main.generate_feed') }}" method="POST">
                    <div style="margin-bottom: 20px;">
                        <label for="feed_name" style="font-weight: 600; margin-right: 10px;">Feed Name:</label>
                        <input type="text" id="feed_name" name="feed_name" placeholder="e.g., 'spring_sale_optimizations'" required 
                               style="width: 300px; display: inline-block; padding: 10px; font-size: 14px; border: 1px solid #ccc; border-radius: 6px;">
                    </div>
                    
                    <div class="item-list">
                        <div class="item select-all-bar">
                            <input type="checkbox" id="select-all" style="margin-right: 5px;">
                            <label for="select-all">Select All</label>
                            <a href="#" onclick="toggleCheckboxes(false); return false;">Select None</a>
                        </div>
                        
                        {% for product_id, product in optimiser.items() %}
                        <div class="item">
                            <input type="checkbox" name="selected_products" value="{{ product_id }}" id="prod-{{ product_id }}" style="margin-right: 10px;">
                            <label for="prod-{{ product_id }}">
                                <h3><a href="{{ url_for('main.edit_product', account_id=product.account_id, product_id=product_id) }}">{{ product.title }}</a></h3>
                                <p>Account ID: <code>{{ product.account_id }}</code> | Product ID: <code>{{ product.product_id }}</code></p>
                            </label>
                        </div>
                        {% endfor %}
                    </div>
                    <br>
                    <button type="submit">Generate Supplemental Feed</button>
                    <a href="{{ url_for('main.clear_feed_optimiser') }}" class="button secondary">Clear Optimiser</a>
                </form>
                
                <script>
                function toggleCheckboxes(checked) {
                    var checkboxes = document.querySelectorAll('input[name="selected_products"]');
                    for (var checkbox of checkboxes) {
                        checkbox.checked = checked;
                    }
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
                <p>Your optimiser is empty. Go to the <a href="{{ url_for('main.view_products') }}">Products</a> page to get started!</p>
            {% endif %}
        </div>
""" + base_template_footer

feeds_template = base_template_header + """
    <header>
        <h1>Supplemental Feeds</h1>
        <div class="nav-links">
             <a href="{{ url_for('main.view_feed_optimiser') }}" class="optimiser-link">Feed Optimiser ({{ optimiser_count }})</a>
        </div>
    </header>
    <main>
        <div class="breadcrumb">
            <a href="{{ url_for('main.home') }}">Home</a> &gt; Supplemental Feeds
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
                        <div style="display: flex; gap: 10px;">
                            <button type="button" class="button secondary" onclick="renameFeed('{{ feed.name }}')">Rename</button>
                            <a href="{{ url_for('main.download_feed', filename=feed.name) }}" class="button secondary">Download</a>
                            <form action="{{ url_for('main.delete_feed') }}" method="POST" style="margin: 0;" onsubmit="return confirm('Are you sure you want to delete this feed?');">
                                <input type="hidden" name="filename" value="{{ feed.name }}">
                                <button type="submit" class="button danger">Delete</button>
                            </form>
                        </div>
                    </div>
                </div>
                {% endfor %}
                </div>
            {% else %}
                <p>You haven't generated any supplemental feeds yet. Go to your <a href="{{ url_for('main.view_feed_optimiser') }}">optimiser</a> to create one.</p>
            {% endif %}
        </div>
        
        <script>
        async function renameFeed(oldFilename) {
            const baseName = oldFilename.replace(/_\\d{14}\\.csv$/, '');
            const newFilenameBase = prompt("Enter a new name for the feed (without .csv):", baseName);
            
            if (!newFilenameBase || newFilenameBase === baseName) {
                return; 
            }
            
            try {
                const response = await fetch("{{ url_for('main.rename_feed') }}", {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify({
                        old_filename: oldFilename,
                        new_filename_base: newFilenameBase
                    })
                });
                
                const data = await response.json();
                
                if (data.status === 'success') {
                    window.location.reload(); 
                } else {
                    alert('Error: ' + data.message);
                }
            } catch (error) {
                alert('An error occurred: ' + error);
            }
        }
        </script>
""" + base_template_footer