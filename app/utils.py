import os
import json
import re
from flask import session

# Import config constants
from . import config # Use relative import

def is_logged_in():
    """Checks if the user is authenticated."""
    return 'user_id' in session and 'credentials' in session

def get_user_dir():
    """Gets the current user's data directory path."""
    if is_logged_in():
        user_dir = os.path.join(config.USER_DATA_DIR, session['user_id'])
        if not os.path.exists(user_dir): # Ensure it exists
             os.makedirs(user_dir)
        return user_dir
    return None

def get_feeds_dir():
    """Gets the user's supplemental feeds directory, creating it if needed."""
    user_dir = get_user_dir()
    if not user_dir:
        return None
    feeds_dir = os.path.join(user_dir, config.SUPPLEMENTAL_FEEDS_DIR)
    if not os.path.exists(feeds_dir):
        os.makedirs(feeds_dir)
    return feeds_dir

def read_basket():
    """Reads the user's basket from their basket.json file."""
    user_dir = get_user_dir()
    if not user_dir:
        return {}
    basket_path = os.path.join(user_dir, config.BASKET_FILE)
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
    basket_path = os.path.join(user_dir, config.BASKET_FILE)
    try:
        with open(basket_path, 'w', encoding='utf-8') as f:
            json.dump(basket_data, f, indent=4)
    except IOError as e:
        print(f"Error writing basket for user {session['user_id']}: {e}")

def sanitize_filename(name):
    """Removes dangerous characters from a filename."""
    # Remove directory traversal
    name = name.replace('..', '')
    # Remove slashes
    name = name.replace('/', '').replace('\\', '')
    # Basic sanitization
    name = re.sub(r'[^a-zA-Z0-9_-]', '_', name)
    return name