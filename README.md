# All-in-One AI for Shopping Platform

## Project Summary

Based on the document, here is a summary of the "All-in-One AI for Shopping Platform" project:

**Purpose and Scope:**
The project is a technical solution design for a multi-tenant SaaS platform that allows retailers to audit, enrich, and optimize their Google Shopping product feeds. The platform is designed to be user-centric, with all data, state, and access partitioned and secured by the authenticated user's Google identity. The main goals are to improve advertising ROAS, reduce manual feed management, and provide data-driven insights.

**High-Level Architecture:**
The platform is built on a serverless-first, service-oriented architecture on Google Cloud Platform (GCP). Key architectural principles include:
*   **User-Centric Data Isolation:** All data is segregated per user, and no user can access another user's data.
*   **User-Centric Orchestration:** A central "Master Orchestrator" acts as the brain of the platform, enforcing data isolation and orchestrating backend services.
*   **Defense-in-Depth Security:** Data isolation is enforced at both the application and database layers.

**Core Components and Workflow:**
*   **Central Application:** A Cloud Run application serves as the front-end UI and the "Master Orchestrator" backend. It handles user authentication ("Sign in with Google"), user state management, and service orchestration.
*   **Backend Services:** A layer of custom and deployed GTech microservices (running on Cloud Functions) for tasks like fetching data from Google Merchant Center and Google Ads, auditing feeds, and running experiments.
*   **GTech Solutions:** Integration with external GTech APIs like Product Studio for AI-powered content and image creation.
*   **Data Platform:** The core data platform consists of:
    *   **BigQuery:** A multi-tenant data warehouse with row-level security to enforce data isolation.
    *   **Firestore:** A NoSQL database for storing per-user application state and encrypted credentials.
    *   **Cloud Storage:** For storing user-generated files in isolated, user-specific folders.

**Security and Identity Management:**
The platform uses a robust security model:
*   **Authentication:** "Sign in with Google" (OAuth 2.0) is the sole authentication method.
*   **Credential Storage:** User credentials (like refresh tokens) are encrypted using Cloud KMS and stored in Firestore.
*   **Data Isolation:** Multi-tenancy is enforced through a combination of application-layer logic and database-layer security (BigQuery Row-Level Security).
*   **Network Security:** The platform is protected by Cloud Armor (WAF/DDoS protection) and VPC Service Controls (data exfiltration prevention).

**Operational Management:**
The platform is designed for high availability and low operational overhead, with features like:
*   **Monitoring and Logging:** Centralized logging, monitoring, and alerting using Cloud Logging and Cloud Monitoring.
*   **Backup and Disaster Recovery:** Automated backups and disaster recovery for all data services.
*   **CI/CD:** A fully automated CI/CD pipeline using Cloud Build for deployments.

In essence, the project is a comprehensive, secure, and scalable AI-powered platform for Google Shopping feed management, built entirely on GCP's serverless and managed services.

## Technical Solution Design

For more detailed information, please see the [GCP Technical Solution Design](GCP%20Technical%20Solution%20Design%20_%20All-in-One%20AI%20for%20Shopping%20Platform%20_%20Nov%202025.md).

## Development Roadmap

For a detailed development plan, please see the [Development Roadmap](development_roadmap.md).

## Deployment

For instructions on how to deploy the application and its infrastructure, please see the [Deployment Guide](DEPLOYMENT_GUIDE.md).
