import os
import json
import csv
import io
import re
from flask import (
    Blueprint, request, redirect, session, url_for, 
    render_template_string, jsonify, send_from_directory
)
from google.oauth2 import id_token
import google.auth.transport.requests
from datetime import datetime

# Get the app factory's flow object
from . import flow 

# Import helpers and templates
from . import utils
from . import templates

# Import services
from . import merchant_center_service
from . import gemini_service

# All routes will be registered on this Blueprint
bp = Blueprint('main', __name__)

# --- Flask Routes ---

@bp.route("/")
def index():
    if utils.is_logged_in():
        return redirect(url_for('main.profile'))
    return '<a href="/login">Sign in with Google</a>'

@bp.route("/login")
def login():
    authorization_url, state = flow.authorization_url(
        access_type='offline',
        include_granted_scopes='true',
        prompt='consent' 
    )
    session['state'] = state
    return redirect(authorization_url)

@bp.route("/callback")
def callback():
    if 'state' not in session or session['state'] != request.args.get('state'):
        return "State mismatch. Possible CSRF attack.", 400

    flow.fetch_token(authorization_response=request.url)
    credentials = flow.credentials

    try:
        id_info = id_token.verify_oauth2_token(
            id_token=credentials.id_token,
            request=google.auth.transport.requests.Request(),
            audience=flow.client_id # Use client_id from flow
        )
        
        user_id = id_info.get('sub')
        if not user_id:
            return "Could not retrieve unique user ID from token.", 400
            
        session['user_id'] = user_id
        session['user_name'] = id_info.get('name', 'User')

        # This will create the user's dir on first login
        utils.get_user_dir()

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
    
    return redirect(url_for('main.profile'))

@bp.route("/profile", methods=['GET', 'POST'])
def profile():
    """Main profile page: Shows MC accounts and file notes."""
    if not utils.is_logged_in():
        return redirect(url_for('main.index'))

    user_id = session['user_id']
    user_name = session.get('user_name', 'User')
    user_dir = utils.get_user_dir()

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
        return redirect(url_for('main.profile'))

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
    basket = utils.read_basket()
    
    return render_template_string(
        templates.profile_template, 
        title="Profile",
        user_name=user_name, 
        files=user_files, 
        mc_data=mc_data,
        basket_count=len(basket)
    )

@bp.route("/account/<account_id>")
def view_account(account_id):
    """
    "Smart" dispatch route.
    """
    if not utils.is_logged_in():
        return redirect(url_for('main.index'))
    
    view_data = merchant_center_service.get_account_view_data(
        session['credentials'], 
        account_id
    )
    title = view_data.get('account_name', 'Account Details')
    basket = utils.read_basket()
    
    return render_template_string(
        templates.account_view_template,
        title=title,
        data=view_data,
        account_id=account_id,
        basket_count=len(basket)
    )

@bp.route("/account/<account_id>/product/<product_id>", methods=['GET', 'POST'])
def edit_product(account_id, product_id):
    """
    Shows a side-by-side edit view for a product and handles
    saving the changes to the basket.
    """
    if not utils.is_logged_in():
        return redirect(url_for('main.index'))

    basket = utils.read_basket()
    
    if request.method == 'POST':
        modified_data = {
            'account_id': account_id,
            'product_id': product_id,
            'title': request.form.get('title'),
            'description': request.form.get('description'),
        }
        basket[product_id] = modified_data
        utils.write_basket(basket)
        return redirect(url_for('main.view_account', account_id=account_id))

    # Handle GET
    product_data = merchant_center_service.get_full_product(
        session['credentials'],
        account_id,
        product_id
    )
    
    if product_data['status'] == 'error':
        return render_template_string(
            templates.base_template_header + 
            "<main><div class='error'><strong>Error:</strong> {{ data.message }}</div></main>" + 
            templates.base_template_footer,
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
        templates.edit_product_template,
        title="Optimize Product",
        account_id=account_id,
        product_id=product_id,
        original=original_product,
        modified=modified_product,
        basket_count=len(basket)
    )

@bp.route("/basket")
def view_basket():
    """Shows the contents of the basket."""
    if not utils.is_logged_in():
        return redirect(url_for('main.index'))
        
    basket = utils.read_basket()
    
    return render_template_string(
        templates.basket_template,
        title="Basket",
        basket=basket,
        basket_count=len(basket)
    )

@bp.route("/basket/clear")
def clear_basket():
    """Clears all items from the basket."""
    if not utils.is_logged_in():
        return redirect(url_for('main.index'))
    utils.write_basket({})
    return redirect(url_for('main.view_basket'))

@bp.route("/basket/generate", methods=['POST'])
def generate_feed():
    """Generates a supplemental feed CSV from selected basket items."""
    if not utils.is_logged_in():
        return redirect(url_for('main.index'))
        
    selected_product_ids = request.form.getlist('selected_products')
    feed_name = request.form.get('feed_name', 'supplemental-feed')
    
    if not selected_product_ids:
        return redirect(url_for('main.view_basket'))
        
    basket = utils.read_basket()
    feeds_dir = utils.get_feeds_dir()
    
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
            
            product_data = merchant_center_service.get_full_product(
                session['credentials'], account_id, product_id
            )
            
            if product_data['status'] == 'success':
                original_product = product_data.get('product', {})
                
                def get_price(price_obj):
                    if price_obj:
                        return f"{price_obj.get('value')} {price_obj.get('currency')}"
                    return None

                product_row = {
                    'id': original_product.get('id'), 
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
                
                product_row['title'] = modified_data.get('title', product_row['title'])
                product_row['description'] = modified_data.get('description', product_row['description'])
                
                products_for_csv.append(product_row)
            else:
                print(f"Could not fetch original data for product {product_id}")
    
    if not products_for_csv:
        return redirect(url_for('main.view_basket'))

    try:
        safe_name = utils.sanitize_filename(feed_name)
        filename = f"{safe_name}_{datetime.now().strftime('%Y%m%d%H%M%S')}.csv"
        filepath = os.path.join(feeds_dir, filename)
        
        output = io.StringIO()
        writer = csv.DictWriter(output, fieldnames=headers, extrasaction='ignore')
        writer.writeheader()
        writer.writerows(products_for_csv)
        
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(output.getvalue())
            
        for product_id in selected_product_ids:
            if product_id in basket:
                del basket[product_id]
        utils.write_basket(basket)
            
    except Exception as e:
        print(f"Error generating CSV: {e}")
        return redirect(url_for('main.view_basket'))

    return redirect(url_for('main.view_feeds'))

@bp.route("/feeds")
def view_feeds():
    """Shows a list of generated supplemental feeds."""
    if not utils.is_logged_in():
        return redirect(url_for('main.index'))
    
    feeds_dir = utils.get_feeds_dir()
    feed_files = []
    
    try:
        filenames = os.listdir(feeds_dir)
        for filename in sorted(filenames, reverse=True):
            if filename.endswith(".csv"):
                filepath = os.path.join(feeds_dir, filename)
                created_time = datetime.fromtimestamp(os.path.getctime(filepath))
                feed_files.append({
                    'name': filename,
                    'created': created_time.strftime('%Y-%m-%d %H:%M')
                })
    except Exception as e:
        print(f"Error reading feeds directory: {e}")
        
    basket = utils.read_basket()
    
    return render_template_string(
        templates.feeds_template,
        title="Supplemental Feeds",
        feeds=feed_files,
        basket_count=len(basket)
    )
    
@bp.route("/feeds/download/<path:filename>")
def download_feed(filename):
    """Securely downloads a specific feed file."""
    if not utils.is_logged_in():
        return redirect(url_for('main.index'))
        
    feeds_dir = utils.get_feeds_dir()
    
    try:
        return send_from_directory(
            feeds_dir,
            filename,
            as_attachment=True
        )
    except FileNotFoundError:
        return "File not found.", 404

@bp.route("/feeds/rename", methods=['POST'])
def rename_feed():
    """Renames a supplemental feed file."""
    if not utils.is_logged_in():
        return jsonify({'status': 'error', 'message': 'Not authenticated'}), 401
        
    data = request.get_json()
    old_filename = data.get('old_filename')
    new_filename_base = data.get('new_filename_base')
    
    if not old_filename or not new_filename_base:
        return jsonify({'status': 'error', 'message': 'Missing data.'}), 400
        
    feeds_dir = utils.get_feeds_dir()
    
    safe_old_filename = utils.sanitize_filename(os.path.basename(old_filename))
    if safe_old_filename != old_filename:
        return jsonify({'status': 'error', 'message': 'Invalid old filename.'}), 400
        
    safe_new_base = utils.sanitize_filename(new_filename_base)
    timestamp_match = re.search(r'_(\d{14})\.csv$', old_filename)
    timestamp = timestamp_match.group(1) if timestamp_match else datetime.now().strftime('%Y%m%d%H%M%S')
    safe_new_filename = f"{safe_new_base}_{timestamp}.csv"

    old_path = os.path.join(feeds_dir, safe_old_filename)
    new_path = os.path.join(feeds_dir, safe_new_filename)
    
    if not os.path.exists(old_path):
        return jsonify({'status': 'error', 'message': 'Original file not found.'}), 404
        
    if os.path.exists(new_path):
        return jsonify({'status': 'error', 'message': 'A file with that name already exists.'}), 409

    try:
        os.rename(old_path, new_path)
        return jsonify({'status': 'success'})
    except Exception as e:
        return jsonify({'status': 'error', 'message': f'Could not rename file: {e}'}), 500

@bp.route("/feeds/delete", methods=['POST'])
def delete_feed():
    """Deletes a supplemental feed file."""
    if not utils.is_logged_in():
        return redirect(url_for('main.index'))
        
    filename = request.form.get('filename')
    if not filename:
        return redirect(url_for('main.view_feeds'))
        
    feeds_dir = utils.get_feeds_dir()
    
    safe_filename = utils.sanitize_filename(os.path.basename(filename))
    if safe_filename != filename:
        return "Invalid filename.", 400
        
    file_path = os.path.join(feeds_dir, safe_filename)
    
    if not os.path.exists(file_path):
        return "File not found.", 404
        
    try:
        os.remove(file_path)
    except Exception as e:
        print(f"Error deleting file: {e}")
        
    return redirect(url_for('main.view_feeds'))

# --- API Endpoints ---
@bp.route("/api/account/<account_id>/product/<product_id>")
def api_get_product_details(account_id, product_id):
    """API endpoint to get details for a single product."""
    if not utils.is_logged_in():
        return jsonify({'status': 'error', 'message': 'Not authenticated'}), 401
    
    details_data = merchant_center_service.get_product_details(
        session['credentials'],
        account_id,
        product_id
    )
    
    if details_data['status'] == 'error':
        return jsonify(details_data), 500
    
    return jsonify(details_data)

@bp.route("/api/optimize-product/<account_id>/<product_id>", methods=['POST'])
def api_optimize_product(account_id, product_id):
    """
    API endpoint to get AI optimizations for a product.
    """
    if not utils.is_logged_in():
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

@bp.route("/logout")
def logout():
    session.clear() 
    return redirect(url_for('main.index'))