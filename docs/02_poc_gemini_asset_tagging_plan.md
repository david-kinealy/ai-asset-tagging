# POC Plan: Automated Asset Tagging with Gemini and Data Catalog

## Overview
This document outlines a Proof of Concept (POC) designed to demonstrate a modern, Human-in-the-Loop approach to Data Governance on Google Cloud. The solution leverages Generative AI (Vertex AI/Gemini) to automate the discovery and recommendation of sensitive information (PII) tags within a data platform.

Instead of relying solely on rigid regex rules or manual metadata entry, this proposed workflow extracts a BigQuery table schema and feeds it to a large language model (LLM) for semantic analysis. The AI recommends governance tags, which are then formatted as Infrastructure as Code (Terraform) and proposed via a GitHub Pull Request (PR) for human review. Once approved by a Data Steward, a CI/CD pipeline deploys the tags to the GCP Data Catalog (Dataplex).

## Architecture & Services Used
1.  **BigQuery**: The source data warehouse. We extract table schemas (column names, types, descriptions) without moving the underlying data.
2.  **Vertex AI (Gemini 1.5 Pro)**: The LLM that acts as an "Expert Data Governance Assistant" to semantically analyze the schema and identify potential PII or specific business domains.
3.  **Python Orchestrator**: The script that extracts schemas, queries Gemini, and translates AI recommendations into Terraform configuration.
4.  **GitHub & CI/CD**: Used for version control, human approval (Pull Requests), and automated deployment pipelines.
5.  **Terraform**: The Infrastructure as Code (IaC) tool used to deploy foundational GCP resources (datasets, tag templates) and reliably apply the AI-recommended tags to the Data Catalog.
6.  **Data Catalog (Dataplex)**: The metadata repository where the tagging templates are stored and applied to BigQuery assets.

## Step-by-Step Workflow

### Phase 0: Foundational Infrastructure (Terraform)
Before running the AI workflow, we use Terraform to provision the required GCP resources.
*   **BigQuery Dataset & Table**: Deploy a dummy dataset and a sample table containing mock PII (e.g., `email`, `phone_number`) and non-PII columns.
*   **Data Catalog Tag Template**: Define and deploy the `pii_governance_template` containing the required fields (`pii_type`, `risk_level`, `ai_recommended`).
*   **Service Accounts**: Provision necessary service accounts for the Python orchestrator (to read schemas and call Vertex AI) and the CI/CD pipeline (to apply Terraform).

### Phase 1: AI Discovery and Recommendation
#### Step 1: Connect to GCP & Extract Schema
*   The Python script queries the BigQuery API to fetch the schema of the target tables.
*   Format the schema into a JSON structure (column name, data type, description).

#### Step 2: Prompt Gemini for Semantic Analysis
*   Pass the JSON schema to Vertex AI / Gemini.
*   Instruct the LLM to identify columns likely to contain PII and output structured JSON detailing the PII Type and Risk Level.

#### Step 3: Generate Terraform Configuration
*   The Python script parses the AI response.
*   Instead of directly applying the tags, the script generates a Terraform file (e.g., `ai_recommended_tags.tf` or updates a `.tfvars` file) containing the definitions for the `google_data_catalog_tag` resources corresponding to the AI's findings.

### Phase 2: Human-in-the-Loop Approval and Deployment
#### Step 4: Automate Pull Request Creation
*   The script uses the GitHub API to create a new branch, commit the generated Terraform configuration, and open a Pull Request.
*   The PR description automatically includes a summary of the AI's recommendations (e.g., "Gemini identified 3 High-Risk PII columns in table `customer_data`").

#### Step 5: Data Steward Review
*   A human Data Steward reviews the PR. They can inspect the proposed Terraform code to ensure the AI accurately classified the data.
*   If incorrect, the steward can manually edit the Terraform file within the PR.
*   Once satisfied, the steward approves and merges the PR into the main branch.

#### Step 6: Terraform Apply via CI/CD
*   The merge event triggers a CI/CD pipeline (e.g., GitHub Actions).
*   The pipeline runs `terraform plan` and `terraform apply` using the deployment service account.
*   Terraform provisions the Data Catalog tags and attaches them to the corresponding BigQuery columns, completing the governance loop.

## How it Meets Data Governance Use Cases
For the interview, this POC directly addresses several core themes in modern Data Governance:

1.  **Scalable yet Safe Metadata Management**: Scales the initial classification pass using AI, while keeping humans in control through standard GitOps workflows to prevent AI hallucinations from affecting production metadata.
2.  **Infrastructure as Code (IaC)**: Demonstrates best practices by treating metadata and governance tags as version-controlled code, enabling auditability and rollback capabilities.
3.  **Semantic Understanding**: Gemini infers context (e.g., a column named `contact_primary` of type `STRING` is likely a phone number), reducing false negatives compared to rigid regex.
4.  **Cross-Functional Architecture**: Integrates Data Engineering (BigQuery), AI (Vertex), Platform Engineering (Terraform/CI/CD), and Data Governance (Dataplex) into a cohesive solution.

## Future Production Enhancements (Talking Points)
*   **Event-Driven Execution**: Trigger the Python discovery script via Eventarc whenever a new table is created in BigQuery.
*   **Confidence Scores**: Configure Gemini to output a confidence score for each recommendation. Automatically apply high-confidence tags (>95%) while only creating PRs for lower-confidence ones.
*   **Policy Enforcement**: Once tags are applied by Terraform, use them to automatically drive Row/Column Level Security or dynamic data masking in BigQuery.