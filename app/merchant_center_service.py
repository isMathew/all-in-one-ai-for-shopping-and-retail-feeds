from google.oauth2.credentials import Credentials
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError

def _build_service(creds_dict):
    """A helper function to build the service object."""
    creds = Credentials.from_authorized_user_info(creds_dict)
    return build('content', 'v2.1', credentials=creds)

def _handle_api_error(e):
    """A helper function to parse API errors."""
    error_details_str = str(e.resp.get('content', e))
    
    if 'accessNotConfigured' in error_details_str:
        return {'status': 'error', 'message': 'The Google Content API for Shopping is not enabled for your project. Please enable it in the Google Cloud Console.'}
    if 'insufficientPermissions' in error_details_str:
         return {'status': 'error', 'message': 'Insufficient permissions. You may need to log out and log back in to grant access to Merchant Center.'}
    
    return {'status': 'error', 'message': f'An API error occurred: {e}'}

# --- This is the main function for the /profile page ---
def get_merchant_accounts(creds_dict):
    """
    Fetches ONLY the top-level Merchant Center accounts (MCAs or standalone)
    the user has access to.
    """
    try:
        service = _build_service(creds_dict)
        auth_info = service.accounts().authinfo().execute()
        account_identifiers = auth_info.get('accountIdentifiers', [])
        if not account_identifiers:
            return {'status': 'success', 'accounts': []}

        top_level_account_ids = set()
        for entry in account_identifiers:
            if 'merchantId' in entry:
                top_level_account_ids.add(entry['merchantId'])
            if 'aggregatorId' in entry:
                top_level_account_ids.add(entry['aggregatorId'])

        accounts_list = []
        for acc_id in top_level_account_ids:
            try:
                account = service.accounts().get(merchantId=acc_id, accountId=acc_id).execute()
                accounts_list.append({
                    'id': account.get('id'),
                    'name': account.get('name', 'N/A'),
                })
            except HttpError as e:
                print(f"Skipping account {acc_id}: {e}")
                pass
        
        return {'status': 'success', 'accounts': accounts_list}

    except HttpError as e:
        return _handle_api_error(e)
    except Exception as e:
        return {'status': 'error', 'message': f'An unexpected error occurred: {e}'}

# --- These are now internal helper functions ---
def _get_products(service, account_id):
    """Internal function to fetch products."""
    products_request = service.products().list(merchantId=account_id, maxResults=100)
    response = products_request.execute()
    
    products = []
    for prod in response.get('resources', []):
        products.append({
            'id': prod.get('id'), 
            'title': prod.get('title', 'N/A'),
            'product_id': prod.get('offerId', 'N/A') # 'offerId' is the SKU
        })
    return products

def _get_sub_accounts(service, mca_id):
    """Internal function to fetch sub-accounts."""
    sub_accounts_request = service.accounts().list(merchantId=mca_id, maxResults=250)
    response = sub_accounts_request.execute()
    
    sub_accounts = []
    for sub in response.get('resources', []):
        sub_accounts.append({
            'id': sub.get('id'), 
            'name': sub.get('name', 'N/A')
        })
    return sub_accounts

# --- This is the NEW "smart" function for the account view pages ---
def get_account_view_data(creds_dict, account_id):
    """
    Tries to get products. If it fails with an auth error,
    it assumes the account is an MCA and gets sub-accounts.
    """
    try:
        service = _build_service(creds_dict)
        
        # First, get the account's name for the title
        account = service.accounts().get(merchantId=account_id, accountId=account_id).execute()
        account_name = account.get('name', 'Account')

        # --- This is the key logic ---
        try:
            # 1. Try to get products
            products = _get_products(service, account_id)
            # If successful, return a 'products' view
            return {
                'status': 'success',
                'type': 'products',
                'account_name': account_name,
                'data': products
            }
            
        except HttpError as e:
            # 2. Check if it's the specific "access denied" error
            error_details_str = str(e.resp.get('content', e))
            if 'auth/account_access_denied' in error_details_str:
                # 3. If yes, this is an MCA. Get sub-accounts instead.
                sub_accounts = _get_sub_accounts(service, account_id)
                # Return a 'subaccounts' view
                return {
                    'status': 'success',
                    'type': 'subaccounts',
                    'account_name': account_name,
                    'data': sub_accounts
                }
            else:
                # 4. If it's a *different* API error, raise it
                raise e

    except HttpError as e:
        return _handle_api_error(e)
    except Exception as e:
        return {'status': 'error', 'message': f'An unexpected error occurred: {e}'}

def get_product_details(creds_dict, account_id, product_id):
    """
    Fetches the full details for a single product. (Used by dropdown)
    """
    try:
        service = _build_service(creds_dict)
        
        # Call the products.get() method
        product = service.products().get(merchantId=account_id, productId=product_id).execute()

        # Format the metadata into a user-friendly list of key-value pairs
        metadata = []
        metadata.append({'key': 'Title', 'value': product.get('title', 'N/A')})
        metadata.append({'key': 'Offer ID (SKU)', 'value': product.get('offerId', 'N/A')})
        
        price = product.get('price', {})
        metadata.append({'key': 'Price', 'value': f"{price.get('value')} {price.get('currency')}"})
        
        metadata.append({'key': 'Condition', 'value': product.get('condition', 'N/A')})
        metadata.append({'key': 'Link', 'value': product.get('link', 'N/A')})
        metadata.append({'key': 'Google Category', 'value': product.get('googleProductCategory', 'N/A')})

        return {
            'status': 'success',
            'image_link': product.get('imageLink'),
            'metadata': metadata
        }

    except HttpError as e:
        return _handle_api_error(e)
    except Exception as e:
        return {'status': 'error', 'message': f'An unexpected error occurred: {e}'}

def get_full_product(creds_dict, account_id, product_id):
    """
    Fetches the complete, raw product resource for editing.
    """
    try:
        service = _build_service(creds_dict)
        
        # Call the products.get() method
        product = service.products().get(merchantId=account_id, productId=product_id).execute()
        
        return {'status': 'success', 'product': product}

    except HttpError as e:
        return _handle_api_error(e)
    except Exception as e:
        return {'status': 'error', 'message': f'An unexpected error occurred: {e}'}