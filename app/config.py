import os

# --- Define the absolute project root ---
# os.path.dirname(__file__) is the 'app' folder
# os.path.join(..., '..') goes one level up to the project root
PROJECT_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))

# --- Constants for local data storage ---
USER_DATA_DIR = os.path.join(PROJECT_ROOT, "user_data")
# --- UPDATED: Renamed "basket" to "feed_optimiser" ---
OPTIMISER_FILE = "feed_optimiser.json" 
SUPPLEMENTAL_FEEDS_DIR = "supplemental_feeds" 

# --- OAuth 2.0 Setup ---
CLIENT_SECRETS_FILE = "client_secret.json"
client_secrets_path = os.path.join(PROJECT_ROOT, CLIENT_SECRETS_FILE)

# --- *** FIX: Corrected https. to https:// *** ---
SCOPES = [
    'openid',
    'https://www.googleapis.com/auth/userinfo.profile',
    'https://www.googleapis.com/auth/userinfo.email',
    'https://www.googleapis.com/auth/content'
]

# --- Gemini API Setup ---
GEMINI_API_KEY_FILE = "gemini_api_key.json"
gemini_key_path = os.path.join(PROJECT_ROOT, GEMINI_API_KEY_FILE)