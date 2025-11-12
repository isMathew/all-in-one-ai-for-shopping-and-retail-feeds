# Application Deployment Guide

This document provides instructions for deploying the All-in-One AI for Shopping Platform to Google Cloud Platform (GCP).

## 1. Prerequisites

Before you can deploy the application, you must have the following tools and credentials configured.

### 1.1. Required Tools
- **Google Cloud SDK (`gcloud`):** [Installation Guide](https://cloud.google.com/sdk/docs/install)
- **Terraform:** [Installation Guide](https://learn.hashicorp.com/tutorials/terraform/install-cli)
- **Git:** [Installation Guide](https://git-scm.com/book/en/v2/Getting-Started-Installing-Git)

Ensure you have authenticated with your Google Cloud account by running `gcloud auth login` and `gcloud auth application-default login`.

### 1.2. OAuth 2.0 Client Credentials (CRITICAL)

The application uses "Sign in with Google" for user authentication. You **must** create your own OAuth 2.0 client credentials for this to work.

1.  **Go to the Google Cloud Console:** Navigate to the [APIs & Credentials page](https://console.cloud.com/apis/credentials).
2.  **Select your Project:** Ensure you are in the correct Google Cloud project where you intend to deploy the application.
3.  **Create OAuth Client ID:**
    *   Click **"+ CREATE CREDENTIALS"** at the top and select **"OAuth 2.0 Client ID"**.
    *   For **"Application type"**, choose **"Web application"**.
    *   Give it a name (e.g., "Shopping Platform App").
4.  **Configure Redirect URI:**
    *   Under the **"Authorized redirect URIs"** section, click **"+ ADD URI"**.
    *   For local development, enter `http://127.0.0.1:8080/callback`.
    *   **For production**, you will need to add the final URL of your deployed Cloud Run service (e.g., `https://<your-app-url>.a.run.app/callback`).
5.  **Create and Download:**
    *   Click the **"CREATE"** button.
    *   A dialog will appear. Click the **"DOWNLOAD JSON"** button.
    *   Rename the downloaded file to `client_secret.json`.
    *   **For local development:** Place this file in the root of the repository.
    *   **For production:** Do NOT commit this file. You will provide its contents to the production environment securely (e.g., via Secret Manager).

## 2. Infrastructure Overview

The application is built on a serverless architecture using the following core GCP services. The infrastructure is defined as code in the `/infra` directory.

| Service                 | Role                                                              |
| ----------------------- | ----------------------------------------------------------------- |
| **Cloud Run**           | Hosts the central UI & Master Orchestrator (Flask web application). |
| **Cloud Functions**     | Runs stateless, event-driven microservices (e.g., data ingestion). |
| **Identity Platform**   | Manages the "Sign in with Google" (OAuth 2.0) user flow.          |
| **BigQuery**            | Core multi-tenant data warehouse with Row-Level Security.         |
| **Firestore**           | Stores per-user application state and encrypted credentials.      |
| **Cloud KMS**           | Encrypts and decrypts user-specific secrets (like refresh tokens).  |
| **Secret Manager**      | Securely stores service-level secrets (e.g., API keys, `client_secret.json`). |
| **Cloud Storage**       | Hosts user-generated output files (e.g., optimized feeds).        |
| **Artifact Registry**   | Stores the container images for the Cloud Run application.        |
| **Cloud Build**         | Manages the CI/CD pipeline for automated builds and deployments.   |
| **VPC Service Controls**| Creates a data perimeter to prevent data exfiltration.            |
| **Cloud Armor**         | Provides WAF/DDoS protection for the public-facing application.   |

## 3. Deployment Steps

This guide assumes a manual deployment. In a mature setup, the CI/CD pipeline defined in `.gitlab-ci.yml` would automate steps 2 and 3.

### Step 1: Set Up Infrastructure
The infrastructure for this project is managed by Terraform.

1.  **Configure Terraform Backend:**
    *   (Optional, but recommended) Create a GCS bucket to store the Terraform state file remotely. Update the `backend "gcs"` configuration in `infra/main.tf`.
2.  **Apply Terraform Configuration:**
    *   Navigate to the `/infra` directory.
    *   Initialize Terraform: `terraform init`
    *   Review the planned changes: `terraform plan`
    *   Apply the configuration to create the GCP resources: `terraform apply`

### Step 2: Deploy the Application
Once the infrastructure is in place, you can deploy the application code.

1.  **Build the Container Image:**
    *   Use Cloud Build to build the container image and push it to Artifact Registry. From the root of the repository, run:
        ```sh
        gcloud builds submit --tag gcr.io/$(gcloud config get-value project)/shopping-ai-app
        ```
2.  **Deploy to Cloud Run:**
    *   Deploy the container image to the Cloud Run service created by Terraform.
        ```sh
        gcloud run deploy shopping-ai-service \
          --image gcr.io/$(gcloud config get-value project)/shopping-ai-app \
          --platform managed \
          --region <your-gcp-region> \
          --allow-unauthenticated
        ```
    *   You will also need to set any necessary environment variables (e.g., database connections) during deployment.

## 4. Post-Deployment Verification

1.  **Access the Service URL:**
    *   Find the URL for your deployed Cloud Run service in the Google Cloud Console.
2.  **Test Authentication:**
    *   Open the URL in your browser. You should see the "Sign in with Google" link.
    *   Click the link and complete the authentication flow.
    *   If successful, you should be redirected to the `/profile` page and see your name and email address.
3.  **Check Logs:**
    *   Review the logs for the Cloud Run service in the Google Cloud Console to ensure there are no startup errors.
