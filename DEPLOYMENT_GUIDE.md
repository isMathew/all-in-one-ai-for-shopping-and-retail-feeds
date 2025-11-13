# Application Deployment Guide

This document provides instructions for setting up and deploying the All-in-One AI for Shopping Platform.

## 1. Prerequisites (For Local Development)

Before you can run the application, you must have the following tools and credentials configured.

### 1.1. Required Tools

* **Google Cloud SDK (`gcloud`):** [Installation Guide](https://cloud.google.com/sdk/docs/install)
* **Git:** [Installation Guide](https://git-scm.com/book/en/v2/Getting-Started-Installing-Git)
* **Python 3.9+** and `pip`
* A Python virtual environment tool (e.g., `venv`)

Ensure you have authenticated with your Google Cloud account by running `gcloud auth login`.

### 1.2. User OAuth 2.0 Client Credentials (CRITICAL)

This file allows the application to authenticate users ("Sign in with Google") and access their Merchant Center data on their behalf.

1.  **Go to the Google Cloud Console:** Navigate to the [APIs & Credentials page](https://console.cloud.google.com/apis/credentials).
2.  **Select your Project:** Ensure you are in the correct Google Cloud project.
3.  **Enable the API:** Go to the [API Library](https://console.cloud.google.com/apis/library) and enable the **"Content API for Shopping"**.
4.  **Create OAuth Client ID:**
    * Click **"+ CREATE CREDENTIALS"** at the top and select **"OAuth 2.0 Client ID"**.
    * For **"Application type"**, choose **"Web application"**.
    * Give it a name (e.g., "ATF Local Dev").
5.  **Configure Redirect URI:**
    * Under the **"Authorized redirect URIs"** section, click **"+ ADD URI"**.
    * Enter the exact URI for local development: `https://127.0.0.1:8080/callback`
6.  **Create and Download:**
    * Click **"CREATE"**.
    * A dialog will appear. Click **"DOWNLOAD JSON"**.
    * Rename the downloaded file to `client_secret.json`.
    * Place this `client_secret.json` file in the **root** of your project (the same folder as `run.py`).

### 1.3. Google AI (Gemini) API Key (CRITICAL)

This key allows the application's *server* to call the Gemini API for AI optimizations. This is separate from the user's account.

1.  **Go to Google AI Studio:** Navigate to <https://aistudio.google.com/app/apikey>.
2.  **Create API Key:**
    * Sign in and agree to the terms.
    * Click **"Create API key in new project"** (or use an existing one).
    * A new API key (a long string of characters) will be generated. **Copy this key.**
3.  **Create the Key File:**
    * In the **root** of your project, create a new file named `gemini_api_key.json`.
    * Paste the following JSON content into it, replacing `"YOUR_API_KEY_HERE"` with the key you just copied:
        ```json
        {
          "api_key": "YOUR_API_KEY_HERE"
        }
        ```
    * This file is listed in `.gitignore` and will not be committed to your repository.

## 2. Local Development Setup

1.  **Clone the Repository:**
    ```sh
    git clone <your-repo-url>
    cd all-in-one-ai-for-shopping-and-retail-feeds
    ```
2.  **Create & Activate Virtual Environment:**
    ```sh
    python -m venv .venv
    # On Windows
    .\.venv\Scripts\activate
    # On Mac/Linux
    source .venv/bin/activate
    ```
3.  **Install Dependencies:**
    ```sh
    pip install -r requirements.txt
    ```
4.  **Run the Application:**
    ```sh
    python run.py
    ```
5.  **Access the App:**
    * Open your browser and go to **`https://127.0.0.1:8080`**.
    * Your browser will show a security warning for the self-signed (`adhoc`) certificate. You must accept this warning to proceed.

## 3. Infrastructure Overview (Production)

The application is designed to be deployed on a serverless architecture using the following core GCP services.

| **Service** | **Role** |
| :------------------ | :---------------------------------------------------------------- |
| **Cloud Run** | Hosts the central UI & Master Orchestrator (Flask web application). |
| **Cloud Functions** | Runs stateless, event-driven microservices (e.g., data ingestion). |
| **Identity Platform** | Manages the "Sign in with Google" (OAuth 2.0) user flow.          |
| **BigQuery** | Core multi-tenant data warehouse with Row-Level Security.         |
| **Cloud Storage** | Hosts user-generated files (e.g., optimized feeds, `basket.json`). |
| **Secret Manager** | Securely stores `client_secret.json` and `gemini_api_key.json` contents for production. |
| **Artifact Registry** | Stores the container images for the Cloud Run application.        |
| **Cloud Build** | Manages the CI/CD pipeline for automated builds and deployments.   |

## 4. Production Deployment Steps (Simplified)

1.  **Set Up Infrastructure:**
    * The infrastructure for this project can be managed by Terraform (see `/infra/main.tf`).
    * This will create the production Cloud Run service, Cloud Storage buckets, etc.
2.  **Store Secrets:**
    * Store the *contents* of `client_secret.json` and `gemini_api_key.json` in **Google Secret Manager**.
    * Grant your production Cloud Run service's identity the **Secret Manager Secret Accessor** role so it can read them at runtime.
3.  **Build & Deploy:**
    * Use Cloud Build to build the container image and deploy it to Cloud Run.
        ```sh
        gcloud builds submit --tag gcr.io/$(gcloud config get-value project)/shopping-ai-app
        
        gcloud run deploy shopping-ai-service \
          --image gcr.io/$(gcloud config get-value project)/shopping-ai-app \
          --platform managed \
          --region <your-gcp-region> \
          --allow-unauthenticated \
          --set-secrets="CLIENT_SECRET_JSON=your-secret-name:latest" \
          --set-secrets="GEMINI_API_KEY_JSON=your-other-secret:latest"
        ```