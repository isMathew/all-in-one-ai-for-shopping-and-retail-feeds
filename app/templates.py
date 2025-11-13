# This file contains all the HTML templates for the application.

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
            <a href="{{ url_for('main.view_feeds') }}">Supplemental Feeds</a>
            <a href="{{ url_for('main.view_basket') }}" class="basket-link">Basket ({{ basket_count }})</a>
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
                        <h3><a href="{{ url_for('main.view_account', account_id=account.id) }}">{{ account.name }}</a></h3>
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
            <form action="{{ url_for('main.profile') }}" method="POST">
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
            <a href="{{ url_for('main.view_feeds') }}">Supplemental Feeds</a>
            <a href="{{ url_for('main.view_basket') }}" class="basket-link">Basket ({{ basket_count }})</a>
        </div>
    </header>
    <main>
        <div class="breadcrumb">
            <a href="{{ url_for('main.profile') }}">All Accounts</a> &gt; {{ title }}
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
                        <h3><a href="{{ url_for('main.view_account', account_id=account.id) }}">{{ account.name }}</a></h3>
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
            <a href="{{ url_for('main.view_feeds') }}">Supplemental Feeds</a>
            <a href="{{ url_for('main.view_basket') }}" class="basket-link">Basket ({{ basket_count }})</a>
        </div>
    </header>
    <main>
        <div class="breadcrumb">
            <a href="{{ url_for('main.profile') }}">All Accounts</a> &gt; 
            <a href="{{ url_for('main.view_account', account_id=account_id) }}">{{ original.get('title', 'Products') }}</a> &gt; 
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
            <button type="submit">Save to Basket</button>
            <a href="{{ url_for('main.view_account', account_id=account_id) }}" class="button secondary">Cancel</a>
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

basket_template = base_template_header + """
    <header>
        <h1>Your Basket</h1>
        <div class="nav-links">
            <a href="{{ url_for('main.view_feeds') }}">Supplemental Feeds</a>
            <a href="{{ url_for('main.view_basket') }}" class="basket-link">Basket ({{ basket_count }})</a>
        </div>
    </header>
    <main>
        <div class="breadcrumb">
            <a href="{{ url_for('main.profile') }}">Profile</a> &gt; Basket
        </div>
        
        <div class="section">
            <h2>Products to Optimize</h2>
            {% if basket %}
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
                        
                        {% for product_id, product in basket.items() %}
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
                    <a href="{{ url_for('main.clear_basket') }}" class="button secondary">Clear Basket</a>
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
                <p>Your basket is empty. Find a product to optimize!</p>
            {% endif %}
        </div>
""" + base_template_footer

feeds_template = base_template_header + """
    <header>
        <h1>Supplemental Feeds</h1>
        <div class="nav-links">
            <a href="{{ url_for('main.view_feeds') }}">Supplemental Feeds</a>
            <a href="{{ url_for('main.view_basket') }}" class="basket-link">Basket ({{ basket_count }})</a>
        </div>
    </header>
    <main>
        <div class="breadcrumb">
            <a href="{{ url_for('main.profile') }}">Profile</a> &gt; Supplemental Feeds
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
                <p>You haven't generated any supplemental feeds yet. Go to your <a href="{{ url_for('main.view_basket') }}">basket</a> to create one.</p>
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