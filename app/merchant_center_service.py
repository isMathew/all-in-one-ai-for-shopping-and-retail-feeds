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

# --- This is for the /accounts page ---
def get_account_hierarchy(creds_dict):
    """
    Fetches all top-level accounts (MCAs and standalone) AND their sub-accounts
    and returns them as a nested list for the /accounts page.
    """
    try:
        service = _build_service(creds_dict)
        
        # 1. Get top-level account identifiers
        auth_info = service.accounts().authinfo().execute()
        account_identifiers = auth_info.get('accountIdentifiers', [])
        if not account_identifiers:
            return {'status': 'success', 'accounts': []}

        # --- *** NEW LOGIC: Separate MCAs from Standalone *** ---
        mca_ids = set()
        standalone_ids = set()
        
        for entry in account_identifiers:
            if 'aggregatorId' in entry:
                mca_ids.add(entry['aggregatorId'])
            if 'merchantId' in entry:
                standalone_ids.add(entry['merchantId'])

        # Remove any sub-accounts that might be listed as standalone
        # if their parent MCA is also present.
        all_sub_account_ids = set()
        mca_accounts_list = []
        
        # 2. Process all MCAs first
        for acc_id in mca_ids:
            try:
                account = service.accounts().get(merchantId=acc_id, accountId=acc_id).execute()
                account_entry = {
                    'id': account.get('id'),
                    'name': account.get('name', 'N/A'),
                    'is_mca': True,
                    'subaccounts': []
                }
                
                # Fetch its sub-accounts
                sub_accounts_request = service.accounts().list(merchantId=acc_id, maxResults=250)
                sub_accounts_response = sub_accounts_request.execute()
                
                for sub in sub_accounts_response.get('resources', []):
                    sub_id = sub.get('id')
                    account_entry['subaccounts'].append({
                        'id': sub_id,
                        'name': sub.get('name', 'N/A')
                    })
                    all_sub_account_ids.add(sub_id) # Add to our set for de-duping
                
                mca_accounts_list.append(account_entry)

            except HttpError as e:
                print(f"Skipping MCA {acc_id}: {e}")
                pass
        
        # 3. Process standalone accounts
        standalone_accounts_list = []
        for acc_id in standalone_ids:
            if acc_id in all_sub_account_ids:
                # This was a sub-account we already processed. Skip it.
                continue
            
            try:
                account = service.accounts().get(merchantId=acc_id, accountId=acc_id).execute()
                standalone_accounts_list.append({
                    'id': account.get('id'),
                    'name': account.get('name', 'N/A'),
                    'is_mca': False,
                    'subaccounts': []
                })
            except HttpError as e:
                print(f"Skipping standalone account {acc_id}: {e}")
                pass
        
        # 4. Combine the lists
        return {'status': 'success', 'accounts': mca_accounts_list + standalone_accounts_list}

    except HttpError as e:
        return _handle_api_error(e)
    except Exception as e:
        return {'status': 'error', 'message': f'An unexpected error occurred: {e}'}

# --- This is for the /products page dropdown ---
def get_product_holding_accounts(creds_dict):
    """
    Fetches a flat list of all accounts that can hold products
    (standalone accounts + all sub-accounts).
    Excludes MCAs.
    """
    try:
        service = _build_service(creds_dict)
        # 1. Get the full hierarchy first
        hierarchy_resp = get_account_hierarchy(creds_dict)
        if hierarchy_resp['status'] == 'error':
            return hierarchy_resp
        
        product_accounts = []
        
        for account in hierarchy_resp.get('accounts', []):
            if account['is_mca']:
                # This is an MCA, so add its sub-accounts
                for sub in account['subaccounts']:
                    product_accounts.append({
                        'id': sub['id'],
                        'name': f"{account['name']} &gt; {sub['name']}" # e.g., "MCA Name > Sub-account Name"
                    })
            else:
                # This is a standalone account
                product_accounts.append({
                    'id': account['id'],
                    'name': account['name']
                })

        return {'status': 'success', 'accounts': product_accounts}

    except HttpError as e:
        return _handle_api_error(e)
    except Exception as e:
        return {'status': 'error', 'message': f'An unexpected error occurred: {e}'}


# --- This is for the /api/get-products-for-account API endpoint ---
def get_products_for_account(creds_dict, account_id):
    """
    Fetches the first 100 products for a specific account.
    Returns an error if the account is an MCA.
    """
    try:
        service = _build_service(creds_dict)
        products_request = service.products().list(merchantId=account_id, maxResults=100)
        response = products_request.execute()
        
        products = []
        for prod in response.get('resources', []):
            products.append({
                'id': prod.get('id'), 
                'title': prod.get('title', 'N/A'),
                'product_id': prod.get('offerId', 'N/A')
            })
        
        return {'status': 'success', 'products': products}

    except HttpError as e:
        # Check if it's the specific "access denied" error for MCAs
        error_details_str = str(e.resp.get('content', e))
        if 'auth/account_access_denied' in error_details_str:
            return {'status': 'error', 'message': 'This is an MCA (Aggregator) account. Please select one of its sub-accounts to view products.'}
        return _handle_api_error(e)
    except Exception as e:
        return {'status': 'error', 'message': f'An unexpected error occurred: {e}'}


# --- This function is used by the product dropdown ---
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

# --- This function is used by the edit page ---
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