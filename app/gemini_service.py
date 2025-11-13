import os
import json
import requests # We only need the requests library now

# --- Constants ---
API_MODEL = "gemini-2.5-flash-preview-09-2025"
# --- The API key will be added as a query parameter in the URL ---
API_ENDPOINT_BASE = f"https://generativelanguage.googleapis.com/v1beta/models/{API_MODEL}:generateContent"
API_KEY_FILE = "gemini_api_key.json"

# --- NEW: Helper function to load the API key ---
def get_api_key():
    """Loads the Gemini API key from the JSON file."""
    if not os.path.exists(API_KEY_FILE):
        raise FileNotFoundError(f'API key file not found. Please create "{API_KEY_FILE}" in the root directory.')
    
    with open(API_KEY_FILE, 'r') as f:
        key_data = json.load(f)
        return key_data['api_key']

# --- Main Reusable Function (Now much simpler) ---
def generate_text(system_prompt, user_query):
    """
    A generic function to call the Gemini API with a system prompt and user query
    using an API Key.
    """
    try:
        # 1. Load the API key
        api_key = get_api_key()
        
        # 2. Construct the full URL with the key
        full_api_url = f"{API_ENDPOINT_BASE}?key={api_key}"
        
        # 3. Construct the payload
        payload = {
            "contents": [{
                "parts": [{"text": user_query}]
            }],
            "systemInstruction": {
                "parts": [{"text": system_prompt}]
            }
        }
        
        # 4. Make the POST request
        response = requests.post(full_api_url, json=payload, timeout=45)
        
        # 5. Handle errors
        if response.status_code != 200:
            return {'status': 'error', 'message': f'API Error: {response.status_code} - {response.text}'}
        
        # 6. Parse the response and extract the text
        result = response.json()
        
        if not result.get('candidates') or not result['candidates'][0].get('content'):
            return {'status': 'error', 'message': 'Invalid API response structure or content was blocked.'}
            
        text = result['candidates'][0]['content']['parts'][0]['text']
        
        return {'status': 'success', 'text': text}

    except FileNotFoundError as e:
        return {'status': 'error', 'message': str(e)}
    except Exception as e:
        return {'status': 'error', 'message': f'An unexpected error occurred: {e}'}

# --- Specific Use-Case Function (Unchanged) ---
def get_seo_optimization(product_data_string):
    """
    Calls the generic generator with a specific prompt for SEO optimization.
    
    Crucially, it asks the model to return a JSON object for easy parsing.
    """
    
    system_prompt = """
    You are an expert Google Shopping SEO and e-commerce copywriter.
    Your task is to optimize the given product title and description for maximum
    click-through rate and SEO performance on Google.
    
    - The title must be clear, compelling, and include key search terms.
    - The description must be engaging, informative, and persuasive.
    
    Respond with *only* a JSON object in the following format:
    {"title": "Your Optimized Title", "description": "Your optimized, multi-paragraph description."}
    """
    
    user_query = f"""
    Please optimize the following product data:
    ---
    {product_data_string}
    ---
    """
    
    return generate_text(system_prompt, user_query)