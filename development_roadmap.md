# Development Roadmap: All-in-One AI for Shopping Platform

This roadmap prioritizes a "vertical slice" approach, where we build and test end-to-end functionality for one feature at a time, starting with the most critical path: user authentication and data ingestion.

## Guiding Principles
*   **Test-Driven:** Each new piece of functionality begins with writing tests (unit, integration, or functional) that define what "working" means.
*   **CI/CD Early:** The continuous integration/deployment pipeline is established in Phase 0 to automate testing and deployment from day one.
*   **Infrastructure as Code (IaC):** GCP resources should be defined in code (e.g., using Terraform or Pulumi) and committed to the repository for repeatability and tracking.
*   **Separate Environments:** We will maintain distinct `dev` and `prod` GCP projects to ensure isolation and safety.

---

## Phase 0: Foundation & Environment Setup
The goal of this initial phase is to prepare the entire development environment.

*   **R&D:**
    *   Finalize choice of backend language (Python/Node.js) and frontend framework (React is suggested in the design).
    *   Confirm Python/Node versions, package managers (`pip`, `npm`/`yarn`).
*   **Development (Dev Workload):**
    *   Initialize `dev` and `prod` GCP Projects.
    *   Set up the Git repository in GitLab.
    *   Configure basic IAM roles for developers and service accounts.
    *   Enable required GCP APIs (Cloud Run, Functions, BigQuery, KMS, etc.).
    *   Create initial project structure: `/app`, `/tests`, `/infra`.
    *   Set up a basic CI/CD pipeline in GitLab CI or Cloud Build that runs on commit (e.g., runs a linter).
*   **Testing:**
    *   Set up the testing framework (`pytest` for Python, `Jest`/`Vitest` for Node/React).
    *   The CI pipeline should run the initial (empty) test suite.

---

## Phase 1: Core Authentication & Data Ingestion
This phase focuses on the absolute core of the application: getting a user securely authenticated and pulling in their data.

*   **Objective: User Authentication Flow**
    *   **R&D:** Research Google Identity Platform and the best libraries for handling the OAuth 2.0 "Sign in with Google" flow.
    *   **Dev:**
        *   Build a minimal Cloud Run service that initiates the OAuth flow.
        *   Create a basic frontend page with just a "Sign in with Google" button.
    *   **Testing:**
        *   **Functional Test:** Write a test script (e.g., using Playwright) that clicks the sign-in button and verifies that it redirects to the Google consent screen.
        *   **Integration Test:** Write a test that mocks the Google token response and verifies your backend can correctly validate a JWT.

*   **Objective: Secure Credential & State Management**
    *   **R&D:** Study the GCP KMS API for encryption/decryption and best practices for modeling user data in Firestore.
    *   **Dev:**
        *   Create the `users` collection in Firestore.
        *   Write a service (e.g., a Cloud Function) that takes a user's refresh token, encrypts it with KMS, and stores it in their Firestore document.
        *   Implement the reverse: a service that retrieves and decrypts the token.
    *   **Testing:**
        *   **Unit Tests:** Test the encryption and decryption logic in isolation.
        *   **Integration Test:** Write a test that calls the service to store a mock token and then calls the retrieval service to ensure the decrypted token matches the original. This validates IAM permissions between services.

*   **Objective: Merchant Center Data Ingestion**
    *   **R&D:** Explore the Google Content API for Shopping to understand how to list accounts and products.
    *   **Dev:**
        *   Create the `Merchant_Center_Fetch` Cloud Function.
        *   This function is triggered, retrieves a user's decrypted token from Firestore, calls the GMC API, and writes the product data to a `products_raw` table in BigQuery, ensuring every row is tagged with the `user_id`.
    *   **Testing:**
        *   **Integration Test:** This is the most critical test of the phase. Create a test that:
            1.  Sets up a test user with a mock (but validly formatted) GMC token in Firestore.
            2.  Triggers the function.
            3.  Mocks the GMC API response to return a predictable set of products.
            4.  Polls BigQuery to verify that the exact products were written to the table with the correct `user_id`.

---

## Phase 2: Core Application & UI
Now that data is flowing, we build the user-facing application and enforce security.

*   **Objective: Master Orchestrator API**
    *   **Dev:** Build out the core Master Orchestrator API on Cloud Run.
        *   Create endpoints like `/api/products` that require a valid user JWT.
        *   The endpoint should read the `user_id` from the token and use it to query BigQuery.
    *   **Testing:**
        *   **API Integration Tests:** Test the `/api/products` endpoint. One test with a valid token for `user_A` should return `user_A`'s products. A second test with a token for `user_B` should return `user_B`'s products. A third test with an invalid token must fail with a 401/403 error.

*   **Objective: Basic UI & Data Display**
    *   **Dev:** Develop the frontend React application.
        *   Create a dashboard page that is shown after login.
        *   This page calls the `/api/products` endpoint and displays the results in a simple, sortable table.
    *   **Testing:**
        *   **End-to-End (E2E) Functional Test:** Expand the Playwright script from the previous phase. The script should now:
            1.  Log in as a test user.
            2.  Navigate to the dashboard.
            3.  Verify that the product table on the page contains the mock data associated with that test user.

*   **Objective: Database-Layer Security (Defense-in-Depth)**
    *   **Dev:**
        *   Implement the **Row-Level Security** policies on all BigQuery tables. The policy should restrict access to rows where `user_id = SESSION_USER()`.
    *   **Testing:**
        *   **Security Test:** This is a critical negative test. Write an integration test where the test runner authenticates directly to BigQuery as `user_A`. Attempt to run `SELECT * FROM products_raw WHERE user_id = 'user_B'`. The query MUST fail or return zero rows, proving the RLS policy is working.

---

## Phase 3 & Beyond: Expanding Functionality
With the core platform stable, you can now develop the other services in parallel sprints.

*   **Feature Sprint: Feed Audit Service**
    *   **Dev:** Create the Cloud Function, implement business logic rules.
    *   **Testing:** Integration test: Write known "good" and "bad" data to BigQuery for a test user, trigger the function, and verify the results in the `product_audits` table are correct.

*   **Feature Sprint: Product Studio Integration**
    *   **Dev:** Create a service that calls the external Product Studio API. Handle API key management via Secret Manager.
    *   **Testing:** Integration test: Mock the Product Studio API. Call your service and verify it correctly writes the "AI proposed changes" back to the correct BigQuery table, tagged with the `user_id`.

*   **Feature Sprint: Deployment Workflow**
    *   **Dev:** Implement the "Deploy Changes" logic that generates a supplemental feed file and saves it to a user-specific GCS path.
    *   **Testing:** Functional test: Log in as a test user, make some changes, click "Deploy," and verify the correct CSV file appears in the correct GCS bucket folder.

---

## Dev vs. Prod Workloads

*   **Development Workload:**
    *   **Environment:** `dev` GCP Project.
    *   **Data:** Uses mock data and test user accounts. No access to real user data.
    *   **CI/CD:** Fully automated. Every commit to the `main` or `develop` branch is automatically tested and deployed to the dev environment.
    *   **Cost:** Optimized for low cost (e.g., using low-tier or scalable-to-zero services).

*   **Production Workload:**
    *   **Environment:** `prod` GCP Project, completely isolated from `dev`.
    *   **Data:** Live, real user data. Access is highly restricted.
    *   **CI/CD:** "Promote-to-prod" is a **manual approval** step in the pipeline after all tests have passed on a release candidate/tag. This prevents accidental deployments.
    *   **Hardening:** Full monitoring, logging, and alerting are configured. Services are configured for high availability and scalability. Security perimeters (VPC-SC, Cloud Armor) are active.
    *   **Release:** Follows a phased rollout strategy (e.g., canary release or feature flags) to minimize the impact of any potential issues.
