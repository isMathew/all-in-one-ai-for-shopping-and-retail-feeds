import os
from app import create_app # Import the app factory from the 'app' package

app = create_app()

def get_ssl_context():
    """Generates or finds the ad-hoc SSL certs."""
    # app.root_path is the 'app/' folder. We need the project root.
    PROJECT_ROOT = os.path.abspath(app.root_path)
    
    cert_path = os.path.join(PROJECT_ROOT, '..', 'adhoc.pem') # Go one level up
    key_path = os.path.join(PROJECT_ROOT, '..', 'adhoc.key')
    ssl_context = (cert_path, key_path)

    # Check if adhoc certs exist, if not, create them
    if not os.path.exists(cert_path) or not os.path.exists(key_path):
        print("Generating ad-hoc SSL certificate...")
        try:
            # Try to generate certs (requires 'cryptography' package)
            from OpenSSL import crypto
            k = crypto.PKey()
            k.generate_key(crypto.TYPE_RSA, 4096)
            cert = crypto.X509()
            cert.get_subject().C = "US"
            cert.get_subject().ST = "California"
            cert.get_subject().L = "Mountain View"
            cert.get_subject().O = "Google"
            cert.get_subject().OU = "Dev"
            cert.get_subject().CN = "127.0.0.1"
            cert.set_serial_number(1000)
            cert.gmtime_adj_notBefore(0)
            cert.gmtime_adj_notAfter(10*365*24*60*60)
            cert.set_issuer(cert.get_subject())
            cert.set_pubkey(k)
            cert.sign(k, 'sha256')
            with open(cert_path, 'wb') as f:
                f.write(crypto.dump_certificate(crypto.FILETYPE_PEM, cert))
            with open(key_path, 'wb') as f:
                f.write(crypto.dump_privatekey(crypto.FILETYPE_PEM, k))
            print(f"Generated {cert_path} and {key_path}")
        except ImportError:
            print("\n--- WARNING ---")
            print("Could not generate SSL certificate. 'pyOpenSSL' is required.")
            print("Please run: pip install pyOpenSSL")
            print("Running without SSL. OAuth may fail.")
            ssl_context = None
        except Exception as e:
            print(f"Error generating certs: {e}")
            ssl_context = None
    return ssl_context

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 8080))
    ssl_context = get_ssl_context() # Call the helper
    print(f"Starting Flask server on https://127.0.0.1:{port}")
    app.run(debug=True, host="0.0.0.0", port=port, ssl_context=ssl_context)