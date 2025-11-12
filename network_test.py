import requests

print("Attempting to connect to Google's token endpoint...")
try:
    # We are trying to reach the server that exchanges the code for a token.
    token_url = "https://oauth2.googleapis.com/token"
    print(f"Making a POST request to: {token_url}")

    # We expect a 400 or 401 error because we're not sending valid data.
    # A successful connection is one that gets ANY valid HTTP response back.
    # A failure will raise a ConnectionError, SSLError, or ProxyError.
    response = requests.post(token_url, timeout=15)

    print("\nConnection attempt finished.")
    print(f"HTTP Status Code received: {response.status_code}")

    if 400 <= response.status_code < 500:
        print("\nSUCCESS: Successfully connected to the server.")
        print("This indicates the network path is likely open and the problem may lie elsewhere.")
    else:
        print("\nUNEXPECTED RESPONSE: Connected, but received an unexpected status code.")
        print(f"Response content: {response.text}")

except requests.exceptions.SSLError as e:
    print("\n--- SSL ERROR ---")
    print("An SSL error occurred. This is common in corporate networks with SSL/TLS inspection.")
    print("You may need to configure your system or Python environment to trust your company's root certificate.")
    print(f"\nDetails: {e}")

except requests.exceptions.ProxyError as e:
    print("\n--- PROXY ERROR ---")
    print("A proxy error occurred. Please check your 'HTTP_PROXY' and 'HTTPS_PROXY' environment variables.")
    print(f"\nDetails: {e}")

except requests.exceptions.ConnectionError as e:
    print("\n--- CONNECTION ERROR ---")
    print("A generic connection error occurred. This could be a firewall blocking the connection, a DNS issue, or a problem with the local network.")
    print("The 'ECONNRESET' error you saw is a common symptom of this.")
    print(f"\nDetails: {e}")

except Exception as e:
    print(f"\n--- UNEXPECTED ERROR ---")
    print(f"An unexpected error occurred: {e}")
